"""are all Halloran's letters there, and how large is each in the wide shot f0793 (native pixels)?"""
import sys; sys.path[:0]=[r"{{FOLDER}}/common"]
import bpy, ct
from bpy_extras.object_utils import world_to_camera_view as W
s=ct.reset(); ct.append(ct.ROOT+"/seats/SHOPS/out/shops.blend","SHOPS"); cam=ct.film_camera(s); s.render.resolution_x,s.render.resolution_y=1920,1080; s.frame_set(793); bpy.context.view_layer.update()
for o in sorted(bpy.data.objects,key=lambda o:o.name):
    if "HALLORAN" in o.name and o.type=="MESH":
        q=[W(s,cam,o.matrix_world@v.co) for v in o.data.vertices]; X=[c.x*1920 for c in q]; Y=[(1-c.y)*1080 for c in q]; w=[o.matrix_world@v.co for v in o.data.vertices]
        print("L",o.name,"px x %.1f-%.1f y %.1f-%.1f"%(min(X),max(X),min(Y),max(Y)),"size m %.2f x %.2f"%(max(p.y for p in w)-min(p.y for p in w),max(p.z for p in w)-min(p.z for p in w)))
