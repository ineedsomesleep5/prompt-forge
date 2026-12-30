import bpy,numpy as np
from mathutils.bvhtree import BVHTree
T={}
def tree(o):
    if o.name not in T: M=o.matrix_world; T[o.name]=BVHTree.FromPolygons([M@v.co for v in o.data.vertices],[p.vertices[:] for p in o.data.polygons])
    return T[o.name]
O=bpy.context.scene.objects; ch=[o for o in O if o.name.startswith('TABLE_chair')]; tb=[o for o in O if o.name.startswith('TABLE_table_i')]; se=[o for o in O if o.name.startswith('TABLE_set_i')]; ot=[o for o in O if o.type=='MESH' and any(o.name.startswith(k) for k in ('TABLE_ball_i','TABLE_tray_i','TABLE_oldcup','TABLE_straw_i','TABLE_bin','TABLE_island','TABLE_pier','TABLE_counter','TABLE_raft'))]
n=0
for s in se:
    p=s.matrix_world.translation
    for c in ch:
        if (c.matrix_world.translation-p).length<1.2:
            k=len(tree(s).overlap(tree(c)))
            if k: n+=1; print('HIT set/chair',s.name,s.data.name,c.name,k)
    t=min(tb,key=lambda q:(q.matrix_world.translation-p).length); top=t.matrix_world.translation.z+.74; print('SET z gap mm',s.name,round((min((s.matrix_world@v.co).z for v in s.data.vertices)-top)*1000,2)) if se.index(s)<3 else None
print('HIT sets hitting chairs',n,'of',len(se))
n=0
for i,a in enumerate(ch):
    for b in ch[i+1:]:
        if (a.matrix_world.translation-b.matrix_world.translation).length<1.0 and (ta:=a.get('x')) is None:
            k=len(tree(a).overlap(tree(b)))
            if k>40: n+=1; print('HIT chair/chair',a.name,b.name,k)
print('HIT chair pairs',n)
for o in ot:
    for c in ch+tb:
        if (np.abs(np.array(c.matrix_world.translation-o.matrix_world.translation))[:2]<1.6).all():
            k=len(tree(o).overlap(tree(c)))
            if k: print('HIT other',o.name,c.name,k)
