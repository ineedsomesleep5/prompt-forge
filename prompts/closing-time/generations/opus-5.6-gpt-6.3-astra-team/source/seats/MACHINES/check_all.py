"""Validate the current saved seat files without saving, rendering, or touching the master.
Run via tools/bl.py build MACHINES seats/MACHINES/check_all.py .
"""
import bpy,sys,runpy,json,traceback
from pathlib import Path
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
sys.path.insert(0,str(HERE.parents[1]/'common'))
import ct,power
def uses_lit(socket,seen=None):
    seen=seen or set()
    for link in socket.links:
        node=link.from_node
        if node in seen:continue
        seen.add(node)
        if node.type=='ATTRIBUTE' and node.attribute_name=='lit' and node.attribute_type=='OBJECT':return True
        for port in node.inputs:
            if port.is_linked and uses_lit(port,seen):return True
    return False
def check_lights(sc):
    lit=set()
    for m in bpy.data.materials:
        if not m.node_tree:continue
        for n in m.node_tree.nodes:
            if n.type=='BSDF_PRINCIPLED':port=n.inputs['Emission Strength']
            elif n.type=='EMISSION':port=n.inputs['Strength']
            else:continue
            if port.is_linked or port.default_value>.001:
                assert uses_lit(port),(m.name,n.name)
                lit.add(m)
    issues=[]
    for o in sc.objects:
        emits=any(slot.material in lit for slot in o.material_slots)
        if emits!=('ct_ev' in o):issues.append(o.name)
        if 'ct_ev' in o:
            a=power.curve_of(o)
            assert len(a.lit)==ct.F_END and min(a.lit)>=0 and max(a.lit)<50
    if issues:print('Inconsistent tags',issues[:30])
    assert not issues,len(issues)
errors=[];perf={}
total_textures=0;total_tris=0
for name in ('small','ride','screens','esc','clock'):
    blend=HERE/'out'/(name+'.blend')
    bpy.ops.wm.open_mainfile(filepath=str(blend))
    sc=bpy.context.scene
    try:
        assert set(sc.collection.children.keys())=={name.upper()}
        top=bpy.data.collections[name.upper()]
        assert all(child.name.startswith(top.name+'.') for child in top.children)
        assert not any(o.type in ('LIGHT','CAMERA') for o in sc.objects)
        assert not any(o.library or (o.data and o.data.library) for o in sc.objects)
        assert not any(o.modifiers for o in sc.objects)
        assert not any(not o.name.startswith('MACHINES_') for o in sc.objects)
        assert not any(len(o.animation_data.drivers)>0 for o in sc.objects if o.animation_data)
        assert not any(o.name.startswith('GREY_') for o in bpy.data.objects)
        frames={e['id'] for e in ct.events()}
        for o in sc.objects:
            if 'ct_kind' in o:
                assert o['ct_ev'] in frames or o['ct_ev'] in ct.BANKS or o['ct_ev']=='ALWAYS',(o.name,o['ct_ev'])
        check_lights(sc)
        textures=0
        for i in bpy.data.images:
            if i.source!='FILE' or i.type!='IMAGE':continue
            assert i.packed_file and min(i.size)>0,(name,i.name,tuple(i.size))
            textures+=i.size[0]*i.size[1]*4*(4 if i.is_float else 1)
        tris=sum(sum(len(p.vertices)-2 for p in m.polygons) for m in bpy.data.meshes)
        total_textures+=textures;total_tris+=tris
        perf[name]={'objects':len(sc.objects),'unique mesh tri':tris,'decoded RGBA estimate (MiB)':round(textures/1048576,1),'tags':sum('ct_ev' in o for o in sc.objects),'blend MiB':round(blend.stat().st_size/1048576,1)}
        runpy.run_path(str(HERE/('check_'+name+'.py')),run_name='__main__')
        print('PASS',name,perf[name],flush=True)
    except Exception as exc:
        traceback.print_exc()
        errors.append((name,str(exc)))
print('Seat total',total_tris,'unique mesh triangles before curves, estimated',round(total_textures/1048576,1),'MiB of RGBA')
assert not errors,errors
assert total_tris<2_500_000 and total_textures<350_000_000
(HERE/'tests'/'metrics.json').write_text(json.dumps(perf,indent=2))
print('PASS - all 5 files')
