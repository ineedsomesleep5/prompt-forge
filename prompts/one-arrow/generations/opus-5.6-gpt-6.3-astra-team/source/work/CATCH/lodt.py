import sys; sys.path.insert(0,'core'); from common import *; import lod, numpy as np, time
c=append_collection('publish/SAM_A_FAR.blend','SAM_A_FAR'); o=c.all_objects[0]; me=o.data; print('N',len(me.polygons),len(me.vertices),me.materials.__len__(),[a.name for a in me.attributes])
for cell in (.0065,.012):
    t=time.time(); m=lod._cluster(me,np.full(len(me.vertices),cell),exact=True,octant=False); print('T',cell,m and (len(m.polygons),len(m.vertices)),round(time.time()-t,1))
n=len(me.polygons); mi=np.empty(n,np.int32); me.polygons.foreach_get('material_index',mi); ar=np.empty(n,np.float32); me.polygons.foreach_get('area',ar); u,k=np.unique(mi,return_counts=True)
for a,b in sorted(zip(k,u),reverse=True)[:12]: print('MAT',a,me.materials[b].name,round(float(ar[mi==b].sum()),2))
