"""Audit saved CRT schedules and atlas packing."""
import bpy,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[2]/'common'))
import ct
crt=[o for o in bpy.context.scene.objects if o.get('ct_kind')=='crt']
assert len(crt)==34,len(crt)
assert len({o['ct_ev'] for o in crt})==34
events={e['id']:e for e in ct.events()}
observations=0
for o in crt:
    cue=o['ct_ev'];ev=events[cue]
    nt=o.data.materials[0].node_tree
    assert any(n.type=='ATTRIBUTE' and n.attribute_name=='lit' for n in nt.nodes)
    nodes={q.label:q.outputs[0] for q in nt.nodes if q.type=='VALUE'}
    for d in (7,1,3):
        bpy.context.scene.frame_set(ev['frame']+d)
        width=nodes['Horizontal sweep'].default_value;height=nodes['Vertical sweep'].default_value
        assert (d==1 and width<.052 and height<.042) or (d==3 and width>.9 and height<.03) or (d==7 and width>.91 and height>.9),(cue,d,width,height)
        assert abs(nodes['Film frame'].default_value-ev['frame']-d)<.01,(cue,d,ev['frame'],nodes['Film frame'].default_value)
    for d in range(24):
        bpy.context.scene.frame_set(ev['frame']+d)
        observations+=1
        assert abs(nodes['Film frame'].default_value-ev['frame']-d)<.001
        if d>=8:
            assert nodes['Sync lock'].default_value>=.94999
            assert nodes['Horizontal sweep'].default_value>1.
            assert nodes['Vertical sweep'].default_value>1.
        if cue in ('TV_02','TV_13'):
            j=nodes['Burnt deflection coil'].default_value
            if d<=10:assert j<.001
            if d>=21:assert j>.999
        else:assert 'Burnt deflection coil' not in nodes
    bpy.context.scene.frame_set(ev['end']+2)
    assert max(nodes[k].default_value for k in ('Horizontal sweep','Vertical sweep'))<.001
print('Checked',observations,'tube states and all power-down frames')
print('PASS',len(crt),'screens, independently timed dot/line/deflection states, tags and lit attributes')
for i in bpy.data.images:
    if i.source=='FILE' and i.type=='IMAGE':
        print(i.name,tuple(i.size))
        assert i.packed_file
