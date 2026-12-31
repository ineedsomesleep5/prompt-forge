import bpy, numpy as np, os
H=os.path.dirname(os.path.abspath(__file__)); o={}
for src in (H+'/parts.blend', H+'/../o2/shards.blend', H+'/shards.blend'):
    if not os.path.exists(src): print('DUMP missing',src); continue
    with bpy.data.libraries.load(src) as (a,b): b.objects=list(a.objects); names=list(a.objects)
    for nme,ob in zip(names,b.objects):
        if ob is None or ob.type!='MESH' or nme in o: continue
        m=ob.data; m.calc_loop_triangles(); v=np.empty(len(m.vertices)*3,np.float32); m.vertices.foreach_get('co',v); t=np.empty(len(m.loop_triangles)*3,np.int32); m.loop_triangles.foreach_get('vertices',t); o[nme]=v.reshape(-1,3)[t.reshape(-1,3)]
np.savez(H+'/stage/tris.npz',**o); print('DUMP',len(o),'meshes',sum(len(t) for t in o.values()),'triangles')
