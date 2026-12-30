import bpy,numpy as np
from mathutils.bvhtree import BVHTree
from mathutils import Vector
def box(lo,hi): v=[(x,y,z) for x in (lo[0],hi[0]) for y in (lo[1],hi[1]) for z in (lo[2],hi[2])]; f=[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)]; return BVHTree.FromPolygons([Vector(q) for q in v],f)
B={'raft1 long':((42.48,-2.97,8.30),(45.20,-1.53,8.52)),'raft2':((54.05,-5.4,8.05),(55.95,-3.8,8.60)),'raft3':((52.45,4.85,8.30),(54.35,6.35,8.55)),'chains1':((42.5,-2.97,8.5),(45.2,-1.53,10.9))}
dg=bpy.context.evaluated_depsgraph_get()
for o in bpy.context.scene.objects:
    if o.type!='MESH' or o.hide_render: continue
    M=o.matrix_world; b=np.array([M@Vector(c) for c in o.bound_box]); lo,hi=b.min(0),b.max(0)
    for n,(l,h) in B.items():
        if (lo<np.array(h)).all() and (hi>np.array(l)).all():
            me=o.data; t=BVHTree.FromPolygons([M@v.co for v in me.vertices],[p.vertices[:] for p in me.polygons]); k=len(t.overlap(box(l,h))); ins=sum(1 for v in me.vertices if all(l[i]<(M@v.co)[i]<h[i] for i in range(3)))
            if k or ins: print('HIT',n,o.name,'faces',k,'verts inside',ins)
print('HIT done')
