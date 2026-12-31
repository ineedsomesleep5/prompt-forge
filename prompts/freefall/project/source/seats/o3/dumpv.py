import bpy, numpy as np, json, os
H=os.path.dirname(os.path.abspath(__file__)); KJ=json.load(open(os.path.join(H,'../../layout/kinds.json')))
with bpy.data.libraries.load(os.path.join(H,'parts.blend')) as (a,b): b.meshes=list(a.meshes)
ms={m.name[3:]:m for m in b.meshes}; o={}
for k in KJ:
    if k['material'].startswith('crystal'): continue
    m=ms[k['name']]; v=np.empty(len(m.vertices)*3,np.float32); m.vertices.foreach_get('co',v); o[k['name']]=v.reshape(-1,3)
np.savez(os.path.join(H,'stage/metalverts.npz'),**o); print('DUMP',len(o),sum(len(v) for v in o.values()))
