import bpy, sys, os
sys.path.insert(0,"core"); from common import *
for f in ("F_lite_KABUTO_A_n","F_lite_KABUTO_B_n","F_lite_KABUTO_B_h"):
    with bpy.data.libraries.load(P("publish", f+".blend")) as (a,b): b.collections=list(a.collections); print("PR",f,a.collections[:6],a.objects[:12])
    for c in b.collections:
        for o in c.all_objects:
            if o.type=='MESH': print("PR  ",c.name,o.name,len(o.data.polygons),[round(v,3) for v in o.matrix_world.translation],[tuple(round(q,2) for q in o.bound_box[i]) for i in (0,6)],[m.name for m in o.data.materials][:4])
