"""Read the leg tips on TABLE's overturned chairs. Only through tools/bl.py build FOLEY."""
from pathlib import Path
import bpy,sys,json
import numpy as np
from mathutils import Quaternion
here=Path(__file__).resolve().parent
root=here.parents[1]
sys.path.insert(0,str(root/'common'))
import ct
ct.reset()
c=ct.append(str(root/'seats'/'TABLE'/'out'/'food.blend'),'FOOD')
cameras=json.loads((root/'common'/'camera.json').read_text())['frames']
bpy.context.view_layer.update()
positions=[]
print('first',[(o.name,tuple(o.location),tuple(o.matrix_world.translation)) for o in c.all_objects if 'chair' in o.name][:3])
for o in c.all_objects:
    if 'chair_i' not in o.name or not 46<o.matrix_world.translation.x<56 or abs(o.matrix_world.translation.y)>5:continue
    coords=np.array([tuple(o.matrix_world@p.co) for p in o.data.vertices])
    if coords[:,2].max()<5.9:continue
    bits=coords[coords[:,2]>coords[:,2].max()-.029]
    for v in bits[::max(1,len(bits)//32)]:
        if not any(np.linalg.norm(v-r[1])<.05 for r in positions):positions.append((o.name,v))
rows=[]
for f in range(1025,1112):
    ca=cameras[f-1]
    right=np.array(Quaternion(ca['quat']).to_matrix())[:,0]
    for name,v in positions:
        delta=v-np.array(ca['pos'])
        dist=np.linalg.norm(delta)
        pan=(right@delta)/dist
        rows.append(dict(f=f,obj=name,pos=np.round(v,3).tolist(),dist=round(dist,3),pan=round(pan,3)))
(here/'checks'/'chair_tips.json').write_text(json.dumps(rows))
for side in [-1,1]:
    used=set()
    for r in sorted(rows,key=lambda r:r['dist']):
        if side*r['pan']<.54 or r['obj'] in used:continue
        print(r)
        used.add(r['obj'])
        if len(used)==4:break
