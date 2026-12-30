"""paints the three poster cases from the film camera at f0855 with PIL (no render): paper, back and diffuser with their own glow only"""
import sys, os; sys.path[:0]=[r"{{FOLDER}}/common"]
import bpy, ct, numpy as np
from bpy_extras.object_utils import world_to_camera_view as W
fn=sys.argv[-1]; s=ct.reset(); ct.append(ct.ROOT+"/seats/SHOPS/out/"+fn,"SHOPS"); cam=ct.film_camera(s); s.render.resolution_x,s.render.resolution_y=1920,1080; s.frame_set(855); bpy.context.view_layer.update()
im=bpy.data.images["posters.png"]; w,h=im.size; px=np.empty(w*h*4,np.float32); im.pixels.foreach_get(px); px=px.reshape(h,w,4); C=cam.matrix_world.translation; out=[]
G={"postlit":None,"postbox":(.86*.30,.74*.30,.51*.30),"postback":(.72*.14,.62*.14,.46*.14),"paperback":(.012,.011,.010)}
for i in range(3):
    o=bpy.data.objects[f"SHOPS_CASE_{i}"]; d=o.data; uv=d.uv_layers.active.data; q=[W(s,cam,o.matrix_world@v.co) for v in d.vertices]; k=(1,1,.06)[i]
    for p in d.polygons:
        n=(o.matrix_world.to_3x3()@p.normal); c=o.matrix_world@p.center
        if n.dot(C-c)<=0: continue
        m=d.materials[p.material_index].name.replace("SHOPS_","").split(".")[0]
        if m=="postlit": u=np.mean([uv[l].uv[:] for l in p.loop_indices],0); a=px[min(h-1,int(u[1]*h)),min(w-1,int(u[0]*w)),:3]; a=np.where(a<=.04045,a/12.92,((a+.055)/1.055)**2.4) if a.max()>0 else a; col=a*.45
        else: col=np.array(G.get(m,(.02,.02,.02)))
        out.append((-(C-c).length+(9 if False else 0),[(q[v].x*1920,(1-q[v].y)*1080) for v in p.vertices],[float(x*k) for x in col],m))
import json; json.dump(sorted(out,key=lambda x:x[0]),open(ct.ROOT+"/seats/SHOPS/test/sketch_%s.json"%fn.split(".")[0],"w")); print("FACES",len(out),{m:sum(x[3]==m for x in out) for m in {x[3] for x in out}})
