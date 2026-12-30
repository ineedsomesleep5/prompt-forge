"""where and how large is the word Hollis (and JEWELERS) in the film, native pixels, and is it hidden by SHELL or SHOPS?"""
import sys; sys.path[:0]=[r"{{FOLDER}}/common"]
import bpy, ct
from bpy_extras.object_utils import world_to_camera_view as W
s=ct.reset(); ct.append(ct.ROOT+"/seats/SHOPS/out/shops.blend","SHOPS"); ct.append(ct.ROOT+"/seats/SHELL/out/shell.blend","SHELL"); cam=ct.film_camera(s); s.render.resolution_x,s.render.resolution_y=1920,1080; bpy.context.view_layer.update(); dg=bpy.context.evaluated_depsgraph_get()
O=[o for o in bpy.data.objects if o.name.startswith("SHOPS_JEWEL_script") and o.type=="MESH"]; print("OBJ",[o.name for o in O][:8],"lamps",[o.get("ct_fate") for o in O][:8]); P=[o.matrix_world@v.co for o in O for v in list(o.data.vertices)[::max(1,len(o.data.vertices)//40)]]
print("POS",[round(sum(p[i] for p in P)/len(P),2) for i in range(3)])
def run(f):
    s.frame_set(f); q=[(W(s,cam,p),p) for p in P]; k=[(c,p) for c,p in q if 0<c.x<1 and 0<c.y<1 and c.z>0]
    if len(k)<len(P)*.5: return
    o=cam.matrix_world.translation.copy(); see=0; t=k[::max(1,len(k)//30)]
    for c,p in t:
        d=p-o; L=d.length; h,loc,_,_,_,_=s.ray_cast(dg,o,d.normalized()); see+=(not h) or (loc-o).length>L-.06
    X=[c.x*1920 for c,_ in k]; Y=[(1-c.y)*1080 for c,_ in k]; return "%3.0f x %3.0f px at %4.0f,%4.0f seen %d%%"%(max(X)-min(X),max(Y)-min(Y),min(X),min(Y),100*see/len(t))
for f in list(range(200,900,12)):
    r=run(f)
    if r: print("H",f,r)
