"""in which frames are the poster cases in the picture (corner points inside the frame, in front of the camera)?"""
import sys; sys.path[:0]=[r"{{FOLDER}}/common"]
import bpy, ct
from bpy_extras.object_utils import world_to_camera_view as W
from mathutils import Vector
s=ct.reset(); ct.append(ct.ROOT+"/seats/SHOPS/out/shops.blend","SHOPS"); ct.append(ct.ROOT+"/seats/SHELL/out/shell.blend","SHELL"); cam=ct.film_camera(s); bpy.context.view_layer.update(); dg=bpy.context.evaluated_depsgraph_get()
B={i:[bpy.data.objects[f"SHOPS_CASE_{i}"].matrix_world@Vector((x,-.05,z)) for x in (-.4,0,.4) for z in (-.6,0,.6)] for i in range(3)}; V=[]
for f in range(560,1441):
    s.frame_set(f); o=cam.matrix_world.translation.copy()
    for i,P in B.items():
        for p in P:
            c=W(s,cam,p)
            if 0<c.x<1 and 0<c.y<1 and c.z>0:
                d=p-o; h,loc,_,_,ob,_=s.ray_cast(dg,o,d.normalized())
                if not h or (loc-o).length>d.length-.12 or "glass" in ob.name.lower(): V.append(f); break
        if V and V[-1]==f: break
R=[]
for f in V: R[-1].__setitem__(1,f) if R and f==R[-1][1]+1 else R.append([f,f])
print("CASES VISIBLE",R)
