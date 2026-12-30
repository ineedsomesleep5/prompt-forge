import bpy, numpy as np, re, time
def pts(o):
    d=o.data; V=np.empty(len(d.vertices)*3,np.float32); d.vertices.foreach_get("co",V); V=V.reshape(-1,3); L=np.empty(len(d.loops),"i"); d.loops.foreach_get("vertex_index",L); mi=np.empty(len(d.polygons),"i"); d.polygons.foreach_get("material_index",mi); lt=np.empty(len(d.polygons),"i"); d.polygons.foreach_get("loop_total",lt); lm=np.repeat(mi,lt); return {re.sub(r"\.\d{3}$","",m.name):{tuple(v) for v in V[np.unique(L[lm==i])].round(4).tolist()} for i,m in enumerate(d.materials) if m and (lm==i).any()}
def snap():
    R={}
    for o in bpy.data.objects:
        a=[len(o.data.vertices),len(o.data.polygons),o.data.name,[m.name if m else "" for m in o.data.materials]] if o.type=="MESH" else [o.type]
        R[o.name]=str([a,np.array(o.matrix_world).round(5).tolist(),o.parent.name if o.parent else "",sorted((k,str(o[k])[:60]) for k in o.keys()),o.hide_render,o.visible_camera,bool(o.animation_data)])
    return R,{m.name for m in bpy.data.materials},{i.name:tuple(i.size) for i in bpy.data.images},{g.name for g in bpy.data.node_groups},len(bpy.data.collections)
M=[o for o in bpy.data.objects if re.fullmatch(r"SHOPS_FASHION_mann_[ABCEFG]",o.name)]; A=snap(); PA={o.name:pts(o) for o in M}; t=time.time()
exec(compile(open(r"{{FOLDER}}/seats/SHOPS/headless.py",encoding="utf8").read(),"headless.py","exec")); print("TIME %.1f s"%(time.time()-t)); B=snap()
print("OBJ",len(A[0]),len(B[0]),"changed",[k for k in A[0] if A[0][k]!=B[0].get(k)],"new/gone",set(A[0])^set(B[0])); print("MATERIALS new",B[1]-A[1],"gone",A[1]-B[1],"IMAGES new",set(B[2])-set(A[2]),"changed",[k for k in A[2] if k in B[2] and A[2][k]!=B[2][k]],"GROUPS",B[3]^A[3],"COLL",A[4],B[4])
for o in M:
    a,b=PA[o.name],pts(o); bad=[k for k in b if "hair" in k or "face_" in k]; cl=[k for k in a if k in b and not any(x in k for x in ("skin","chrome","hair","face_"))]
    print("BODY",o.name,"clothes same",all(a[k]==b[k] for k in cl),len(cl),[k for k in cl if a[k]!=b[k]],"| skin points not in the old body:",len(b.get("SHOPS_skin",set())-a.get("SHOPS_skin",set())),"| face/hair left",bad,"| lost",[k for k in a if k not in b and "hair" not in k and "face_" not in k],"| top %.3f -> %.3f"%(max(v[2] for s in a.values() for v in s),max(v[2] for s in b.values() for v in s)))
H=HEADLESS_LOG; exec(compile(open(r"{{FOLDER}}/seats/SHOPS/headless.py",encoding="utf8").read(),"headless.py","exec")); print("SECOND RUN same",snap()==B)
