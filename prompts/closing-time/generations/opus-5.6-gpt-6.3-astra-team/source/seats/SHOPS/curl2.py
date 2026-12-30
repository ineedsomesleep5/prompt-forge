import sys; sys.path[:0]=[r"{{FOLDER}}/common"]
import bpy, ct, numpy as np
from mathutils.bvhtree import BVHTree
from bpy_extras.object_utils import world_to_camera_view as W
s=ct.reset(); ct.append(ct.ROOT+"/seats/SHOPS/out/shops.blend","SHOPS"); cam=ct.film_camera(s); s.render.resolution_x,s.render.resolution_y=1920,1080; bpy.context.view_layer.update()
o=bpy.data.objects["SHOPS_BOOTH_body"]; d=o.data; V=[v.co[:] for v in d.vertices]; by={}
for p in d.polygons: by.setdefault(d.materials[p.material_index].name.split(".")[0],[]).append(tuple(p.vertices))
A=by["SHOPS_small"]
for b in ("SHOPS_paperback","SHOPS_chrome","SHOPS_booth_brown","SHOPS_blackplastic"):
    for a_,F in (("small",A),("boothprint",by["SHOPS_boothprint"])):
        ov=BVHTree.FromPolygons(V,F).overlap(BVHTree.FromPolygons(V,by[b])); G={}
        for i,j in ov: c=o.matrix_world@__import__("mathutils").Vector(np.mean([V[k] for k in F[i]],0)); G.setdefault(tuple(round(x,1) for x in c),[]).append((c,i))
        for k,l in G.items():
            pts=[o.matrix_world@d.vertices[v].co for _,i in l for v in F[i]]; r=[]
            for f in (640,655,668,676,690,700,710,716,730):
                s.frame_set(f); q=[W(s,cam,p) for p in pts]
                if all(0<c.x<1 and 0<c.y<1 and c.z>0 for c in q): r.append("f%d %.0fx%.0f px"%(f,(max(c.x for c in q)-min(c.x for c in q))*1920,(max(c.y for c in q)-min(c.y for c in q))*1080))
            print("WHERE",a_,"x",b,k,len(l),"lowest %.3f"%min(p.z for p in pts),r[:6])
import json; print("LOCKED?", "SHOPS_BOOTH_body" in open(ct.ROOT+"/seats/SHOPS/lock_CD.json").read())
