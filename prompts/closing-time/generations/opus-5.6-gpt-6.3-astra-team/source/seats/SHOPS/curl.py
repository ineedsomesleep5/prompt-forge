"""do print and white back of the curled sheets cut through each other? arg: blend file under seats/SHOPS"""
import sys; sys.path[:0]=[r"{{FOLDER}}/common"]
import bpy, ct, numpy as np
from mathutils.bvhtree import BVHTree
fn=sys.argv[-1]; s=ct.reset(); ct.append(ct.ROOT+"/seats/SHOPS/"+fn,"SHOPS"); bpy.context.view_layer.update()
def base(m): return m.name.split(".")[0] if m else ""
for o in sorted(bpy.data.collections["SHOPS"].all_objects,key=lambda o:o.name):
    if o.type!="MESH" or not (o.name.startswith("SHOPS_CASE_") or "BOOTH" in o.name): continue
    d=o.data; V=[v.co[:] for v in d.vertices]; by={}
    for p in d.polygons: by.setdefault(base(d.materials[p.material_index]) if d.materials else "",[]).append(tuple(p.vertices))
    # a print and its back are neighbours in the mesh: only smooth sheets with an image material count as a print
    names=list(by); img=[n for n in names if any(x.type=="TEX_IMAGE" and x.image and x.image.name.split(".")[0] in ("posters","booth","small") for m in d.materials if base(m)==n and m.node_tree for x in m.node_tree.nodes)]
    for a in img:
        ta=BVHTree.FromPolygons(V,by[a])
        for b in names:
            if b in img: continue
            ov=ta.overlap(BVHTree.FromPolygons(V,by[b]))
            if ov: print("CROSS",o.name,a,"x",b,len(ov),"of",len(by[a]))
    print("OBJ",o.name,"prints",img,"others",[n for n in names if n not in img][:9])
