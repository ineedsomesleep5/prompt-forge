"""which frames of the opened section show the head of a standing mannequin, and how large (native px)? rays through glass"""
import bpy, re, sys
from bpy_extras.object_utils import world_to_camera_view as W
from mathutils import Vector
s=bpy.context.scene; s.render.resolution_x,s.render.resolution_y,s.render.resolution_percentage=1920,1080,100; a,b=map(int,sys.argv[-1].split(",")); dg=bpy.context.evaluated_depsgraph_get(); cam=s.camera; M=[o for o in bpy.data.objects if re.fullmatch(r"SHOPS_FASHION_mann_[ABCEFG]",o.name)]; H={}
for o in M: H[o.name[-1]]=[v.co.copy() for v in o.data.vertices if v.co.z>1.66][::60]
R={k:[] for k in H}; big={k:(0,0) for k in H}
for f in range(a,b+1,2):
    s.frame_set(f); c=cam.matrix_world.translation.copy(); dg=bpy.context.evaluated_depsgraph_get()
    for o in M:
        k=o.name[-1]; P=[o.matrix_world@p for p in H[k]]; q=[(W(s,cam,p),p) for p in P]; q=[(x,p) for x,p in q if 0<x.x<1 and 0<x.y<1 and x.z>0]
        if not q: continue
        n=0
        for x,p in q[::max(1,len(q)//14)]:
            d=p-c; L=d.length; d.normalize(); O=c.copy(); ok=False
            for _ in range(16):
                h,loc,_n,_i,ob,_m=s.ray_cast(dg,O,d)
                if not h or (loc-c).length>L-.05: ok=True; break
                m=ob.material_slots[ob.data.polygons[_i].material_index].name.lower() if ob.type=="MESH" and ob.material_slots and _i<len(ob.data.polygons) else ""
                if not any(x in m or x in ob.name.lower() for x in ("glass","haze","grille","air")): break
                O=loc+d*.004
            n+=ok
        if n>1:
            R[k].append(f); h=(max(x.y for x,_ in q)-min(x.y for x,_ in q))*1080
            if h>big[k][0]: big[k]=(h,f)
def rng(L):
    o=[]
    for f in L: o[-1].__setitem__(1,f) if o and f<=o[-1][1]+2 else o.append([f,f])
    return o
for k in R: print("VIS",k,rng(R[k]),"largest head %.0f px at f%d"%big[k])
