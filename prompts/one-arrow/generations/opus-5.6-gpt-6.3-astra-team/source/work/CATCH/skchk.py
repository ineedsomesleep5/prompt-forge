import sys; sys.path.insert(0,'core'); from common import *; import numpy as np
c=append_collection('publish/SAM_A_CATCH.blend','SAM_A_CATCH'); print('KM',[ (k,list(c[k])[:6]) for k in c.keys() if 'keys' in k])
for o in c.all_objects:
    sk=getattr(o.data,'shape_keys',None) if o.data else None
    if sk and not o.name.startswith('CATCH'):
        n=len(o.data.vertices); a=np.empty(n*3,np.float32); o.data.vertices.foreach_get('co',a); r=[]
        for b in sk.key_blocks: q=np.empty(n*3,np.float32); b.data.foreach_get('co',q); r.append((b.name,round(b.value,2),round(float(np.abs(q-a).max())*1000,1)))
        print('SK',o.name,sk.use_relative,round(sk.eval_time,1),r[:4],len(r))
