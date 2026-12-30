import bpy, re, sys
from collections import Counter
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view as W
s=bpy.context.scene; s.render.resolution_x,s.render.resolution_y,s.render.resolution_percentage=1920,1080,100; cam=s.camera
for f in map(int,sys.argv[-1].split(",")):
    s.frame_set(f); dg=bpy.context.evaluated_depsgraph_get(); c=cam.matrix_world.translation.copy()
    for o in bpy.data.objects:
        if not re.fullmatch(r"SHOPS_FASHION_mann_[ABCEFG]",o.name): continue
        P=[o.matrix_world@v.co for v in o.data.vertices if v.co.z>1.68][::150]; q=[W(s,cam,p) for p in P]; ins=[(x,p) for x,p in zip(q,P) if 0<x.x<1 and 0<x.y<1 and x.z>0]
        if not ins: print("WHY",f,o.name[-1],"outside the frame, x %.2f y %.2f depth %.1f"%(q[0].x,q[0].y,q[0].z)); continue
        stop=Counter()
        for x,p in ins[:24]:
            d=p-c; L=d.length; d.normalize(); O=c.copy(); way=[]
            for _ in range(12):
                h,loc,n,i,ob,m=s.ray_cast(dg,O,d)
                if not h: way.append("free"); break
                if (loc-c).length>L-.06: way.append("SEEN"); break
                mt=ob.evaluated_get(dg).data.materials; pi=ob.evaluated_get(dg).data.polygons[i].material_index if i<len(ob.evaluated_get(dg).data.polygons) else 0; way.append(ob.name+":"+(mt[pi].name if mt and pi<len(mt) and mt[pi] else "?")); O=loc+d*.004
            stop[" > ".join(way[-4:])]+=1
        print("WHY",f,o.name[-1],"at px %d,%d"%(ins[0][0].x*1920,(1-ins[0][0].y)*1080),stop.most_common(3))
