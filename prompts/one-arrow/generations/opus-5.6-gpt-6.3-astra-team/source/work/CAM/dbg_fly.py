import sys; sys.path.insert(0,'core'); import film
from film import *
S=build([340,376],None,{},["B4"],[]); s=S.scene
for f in (340,376):
    s.frame_set(f); dg=bpy.context.evaluated_depsgraph_get()
    cnt={}; ex={}
    for i in dg.object_instances:
        if i.is_instance and i.parent and i.parent.name.startswith("CAM_FLY"):
            n=i.parent.name; cnt[n]=cnt.get(n,0)+1
            if cnt[n]%200==1: ex.setdefault(n,[]).append([round(v,3) for v in i.matrix_world.translation]+[round(i.matrix_world.to_scale()[0],4), i.object.name])
    print("DBG",f,cnt)
    for n in ex: print("DBG  ",n,ex[n][:4])
    print("DBG objs",[(o.name,o.hide_render,len(o.data.vertices) if o.type=='MESH' else 0) for o in s.objects if o.name.startswith("CAM_FLY")])
