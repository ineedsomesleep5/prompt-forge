# Preview only. Preserve real lighting, depth of field, exact samples and all motion keys.
import bpy
s=bpy.context.scene
s.cycles.use_adaptive_sampling=False
s.render.use_motion_blur=False
s.render.image_settings.compression=10
s.cycles.max_bounces=3
s.cycles.glossy_bounces=2
s.cycles.diffuse_bounces=1
print("PREVIEW",s.cycles.samples,s.render.resolution_percentage,"motion blur",s.render.use_motion_blur,flush=True)
# Bound decoded GPU images for this 576x324 review. Preserve high-resolution source packs.
if hasattr(s.cycles,'texture_limit'):
    modes=[v.identifier for v in s.cycles.bl_rna.properties['texture_limit'].enum_items]
    if '2048' in modes:
        s.render.use_simplify=True
        s.cycles.texture_limit='2048'
        print('PREVIEW max texture dimension',s.cycles.texture_limit,flush=True)

# Frozen RENDER tree script for exact hash identity across all previews.
"""Incorporate into CAMERA's preview pre script. Match the staged production light tree switch."""
import bpy,json
from pathlib import Path
scene=bpy.context.scene
event_path=Path(bpy.data.filepath).parent/'events.json'
if not event_path.is_file():event_path=Path(r'{{FOLDER}}/common/events.json')
event=next(r for r in json.loads(event_path.read_text('utf-8-sig'))['events'] if r['id']=='OFF_F1')
switch=int(event['frame'])
track=scene.animation_data.action.fcurve_ensure_for_datablock(scene,'cycles.use_light_tree')
track.mute=False
track.keyframe_points.clear()
for t,on in [(1,1),(switch,0)]:
    track.keyframe_points.insert(t,on).interpolation='CONSTANT'
track.update()
scene.cycles.use_light_tree=scene.frame_current<switch
print('PRE Light tree switch on OFF_F1',switch,flush=True)
