"""cases_swap.py inside a finished section, nothing is saved: what differs before and after?"""
import bpy, hashlib, numpy as np
def tree(nt): return [(n.name,n.bl_idname,getattr(getattr(n,"image",None),"name",""),getattr(getattr(n,"node_tree",None),"name","")) for n in nt.nodes]
def snap():
    R={}
    for o in bpy.data.objects:
        a=[len(o.data.vertices),len(o.data.polygons),[m.name if m else "" for m in o.data.materials]] if o.type=="MESH" else [o.type]
        R[o.name]=str([a,np.array(o.matrix_world).round(5).tolist(),sorted((k,str(o[k])[:60]) for k in o.keys()),o.hide_render,bool(o.animation_data)])
    return R,{m.name:str(tree(m.node_tree)) if m.node_tree else "" for m in bpy.data.materials},{i.name:tuple(i.size) for i in bpy.data.images},{g.name for g in bpy.data.node_groups},len(bpy.data.collections)
A=snap(); exec(open(r"{{FOLDER}}/seats/SHOPS/out/cases_swap.py",encoding="utf8").read()); B=snap()
for n,a,b in zip(("objects","materials","images"),A,B): print("DIFF",n,len(a),len(b),"changed",[k for k in a if k in b and a[k]!=b[k]],"gone",[k for k in a if k not in b],"new",[k for k in b if k not in a])
print("DIFF groups new",B[3]-A[3],"gone",A[3]-B[3],"collections",A[4],B[4])
for k in ("SHOPS_CASE_0","SHOPS_CASE_1","SHOPS_CASE_2"):
    o=bpy.data.objects.get(k); print("CASE",k,A[0].get(k,"absent")[:90],"->",B[0].get(k,"absent")[:120]) if o else print("CASE",k,"absent")
for m in ("SHOPS_postbox","SHOPS_postback"):
    x=bpy.data.materials.get(m); print("MAT",m,tree(x.node_tree) if x else None)
exec(open(r"{{FOLDER}}/seats/SHOPS/out/cases_swap.py",encoding="utf8").read()); C=snap(); print("SECOND RUN same",C==B)
