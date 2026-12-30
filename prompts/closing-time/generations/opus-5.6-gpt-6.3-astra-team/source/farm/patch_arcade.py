"""D only. Resume the shop dressing after the first pass by the arcade.
475/476 both outside the camera, floor image and opposite glazing.
"""
import bpy
obj=bpy.data.objects['SHOPS_ARCADE_dressing']
for frame,hidden in [(1,True),(475,True),(476,False),(1440,False)]:
    obj.hide_render=hidden
    if not obj.keyframe_insert(data_path='hide_render',frame=frame):raise RuntimeError('arcade key failure')
@bpy.app.handlers.persistent
def _check_arcade(scene,*_):
    if 421<=scene.frame_current<=576:
        assert obj.hide_render==(scene.frame_current<476),'arcade visibility changed'
        print('ARCADE FRAME',scene.frame_current,'hidden',int(obj.hide_render),flush=True)
bpy.app.handlers.render_pre.append(_check_arcade)
print('ARCADE VISIBILITY',obj.name,'visible from f0476',flush=True)
