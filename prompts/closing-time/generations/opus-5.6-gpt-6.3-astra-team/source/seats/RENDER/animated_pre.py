"""Optional pre script for the transport fixture, to model animated light changes during a shot."""
import sys,os,math
sys.path.insert(0,os.path.join(os.path.dirname(bpy.data.filepath),'../../../farm'))
from quality import configure
s=bpy.context.scene
configure(s,ARGS)
s.view_settings.exposure=-.75
g=ARGS.get('haze','')
for key in ['fog','shaft']:bpy.data.collections['TEST.'+key].hide_render=g!=key
for i,l in enumerate(bpy.data.collections['TEST.lights'].objects):
    en=l.data.energy
    for f in range(1,s.frame_end+2,47):
        l.data.energy=en*(.96+.04*math.cos(.3*f+i));l.data.keyframe_insert(data_path='energy',frame=f)
for i,m in enumerate(bpy.data.materials):
    if m.name.startswith('TEST_bulb'):
        sock=m.node_tree.nodes['Principled BSDF'].inputs['Emission Strength']
        for f in range(1,s.frame_end+2,47):
            sock.default_value=9+math.cos(.11*f+i);sock.keyframe_insert(data_path='default_value',frame=f)
for obj in bpy.data.collections['TEST.dust'].objects:
    obj.location=(0,0,0);obj.keyframe_insert('location',frame=1)
    obj.location=(0,0,.002);obj.keyframe_insert('location',frame=s.frame_end)
