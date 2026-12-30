import sys; sys.path.insert(0,'core'); from common import *; import numpy as np
with bpy.data.libraries.load(P("publish","BODY.blend"),link=False) as (s,d): d.objects=["BODY_mesh"]
b=d.objects[0]; v=np.array([tuple(b.matrix_world@q.co) for q in b.data.vertices])
for z in np.arange(1.44,1.86,.02):
    k=(abs(v[:,2]-z)<.008)&(abs(v[:,0])<.13)
    if k.any(): q=v[k]; print('Z %.2f  x +-%.3f  y %.3f .. %.3f'%(z,abs(q[:,0]).max(),q[:,1].min(),q[:,1].max()))
