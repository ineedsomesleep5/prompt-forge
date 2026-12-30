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
