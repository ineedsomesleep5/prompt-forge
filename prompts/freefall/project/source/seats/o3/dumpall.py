import bpy, numpy as np, os, json
H=os.path.dirname(os.path.abspath(__file__)); 
with bpy.data.libraries.load(H+'/parts.blend') as (a,b): b.meshes=list(a.meshes)
o={}
def planes(m):
    big={}
    slot=[s.name.split('.')[0].startswith('crystal') for s in m.materials]
    vs=np.array([v.co[:] for v in m.vertices]); gl=sorted({i for p in m.polygons if slot[p.material_index] for i in p.vertices}); P=[]
    for p in m.polygons:
        if slot[p.material_index]:
            n=np.array(p.normal[:]); d=float(n@vs[p.vertices[0]])
            if (vs[gl]@n-d).max()<2e-5: P.append([*n,d])     # only supporting planes: the convex body without the chip
    return np.unique(np.round(P,6),axis=0)
for m in b.meshes:
    n=m.name[3:]; v=np.empty(len(m.vertices)*3,np.float32); m.vertices.foreach_get('co',v); o[n]=v.reshape(-1,3).astype(float)
    if n=='hero_drop': o['hero_planes']=planes(m)
    elif n.startswith(('spear','drop','oct','ball')): o['planes_'+n]=planes(m)
np.savez(H+'/stage/allverts.npz',**o); print('DUMP',len(o),o['hero_planes'].shape)
