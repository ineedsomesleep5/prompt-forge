"""world points + normals on the catching hand and forearm (final pose) -> core/catch_dust.npz"""
import sys; sys.path.insert(0,'core'); from common import *; import numpy as np, catch as C
c=append_collection('publish/SAM_A_CATCH.blend','SAM_A_CATCH'); vl=bpy.context.view_layer; vl.update(); dg=bpy.context.evaluated_depsgraph_get(); r=np.random.default_rng(2); P=[];N=[];K=[]
for o in c.all_objects:
    w=2600 if o.name.startswith('CATCH_hand') else 700 if o.type=='MESH' and o.name.endswith('.R') and o.name.startswith(('SLEEVES_A_splints','SLEEVES_A_cloth','SLEEVES_A_elbow')) else 900 if o.type=='MESH' and o.name.startswith('KABUTO') and any(x in o.name.lower() for x in ('mabi','visor','brim','peak')) else 700 if o.name.startswith('MASK_A_shell') else 0
    if not w: continue
    e=o.evaluated_get(dg); me=e.to_mesh(); n=len(me.polygons); a=np.empty(n,np.float32); me.polygons.foreach_get('area',a); ce=np.empty(n*3,np.float32); me.polygons.foreach_get('center',ce); no=np.empty(n*3,np.float32); me.polygons.foreach_get('normal',no)
    M=np.array(o.matrix_world); i=r.choice(n,w,p=a/a.sum()); p=ce.reshape(-1,3)[i]@M[:3,:3].T+M[:3,3]; q=no.reshape(-1,3)[i]@np.linalg.inv(M[:3,:3]); q/=np.linalg.norm(q,axis=1,keepdims=True)+1e-9; P.append(p);N.append(q);K+= [0 if o.name.startswith('CATCH_hand') else 2 if o.name.startswith(('KABUTO','MASK')) else 1]*w; print(o.name,p.min(0),p.max(0))
P=np.concatenate(P); np.savez(P_:='core/catch_dust.npz',p=P.astype(np.float32),n=np.concatenate(N).astype(np.float32),k=np.array(K,np.int8)); print(P.shape)
