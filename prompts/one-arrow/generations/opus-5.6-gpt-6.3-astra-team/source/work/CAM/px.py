import sys, time, subprocess; sys.path[:0]=['core']; import film; from common import *
import numpy as np
a=args(); fs=[355,361,364]; film.FILE['B4']=P(a[0]); S=film.build(fs,None,{},["B4","WORLD","FIRE","ARROW","LOOK","POSE"],[]); s=S.scene; film.settings(S,32,1.,True,True,False); film.fmt(s,"exr")
r=s.render; r.use_border=r.use_crop_to_border=True; r.border_min_x,r.border_max_x,r.border_min_y,r.border_max_y=.54,.94,0.,.42; r.use_persistent_data=True
x=bpy.data.objects["CAM_POWDER_X"]; print("PX", tuple(x.dimensions), x.location, x.data.materials[0].name, [m for m in film.WARNINGS][:6])
os.makedirs(P("stills/CAM/px"),exist_ok=True)
for f in fs:
    s.frame_set(f); r.motion_blur_shutter=S.cam_at(f).shutter
    for t in ("new","none"):
        if x.animation_data and t=="none": x.animation_data_clear()
        x.hide_render=(t=="none"); r.filepath=P("stills/CAM/px",f"{t}_{f:04d}.exr"); q=time.time(); bpy.ops.render.render(write_still=True); print("PX",t,f,round(time.time()-q,1),flush=True)
    x.hide_render=False
