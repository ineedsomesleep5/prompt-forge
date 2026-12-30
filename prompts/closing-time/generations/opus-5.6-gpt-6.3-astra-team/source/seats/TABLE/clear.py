import bpy,sys,json,numpy as np
from mathutils.kdtree import KDTree
C=json.load(open(r"{{FOLDER}}/common/camera.json")); P=np.array([c['pos'] for c in C['frames']]); fr=np.arange(1,1441); m=(fr>=835); P,fr=P[m],fr[m]; dg=bpy.context.evaluated_depsgraph_get(); R=[]
for o in bpy.context.scene.objects:
    if o.type!='MESH' or 'steam' in o.name or 'mist' in o.name: continue
    M=np.array(o.matrix_world); n=len(o.data.vertices); v=np.empty(n*3); o.data.vertices.foreach_get('co',v); v=v.reshape(-1,3)@M[:3,:3].T+M[:3,3]; lo,hi=v.min(0),v.max(0)
    q=np.maximum(np.maximum(lo-P,P-hi),0);
    if np.linalg.norm(q,axis=1).min()>.5: continue
    k=KDTree(n); [k.insert(p,i) for i,p in enumerate(v)]; k.balance(); d=np.array([k.find(p)[2] for p in P]); i=d.argmin(); R.append((round(float(d[i]),3),int(fr[i]),o.name))
print('CLR camera',C['version']); [print('CLR',r) for r in sorted(R)[:14]]
