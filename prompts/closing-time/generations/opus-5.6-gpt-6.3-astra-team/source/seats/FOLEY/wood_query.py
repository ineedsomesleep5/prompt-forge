"""Read only the wood chair and table coordinates, through tools/bl.py build FOLEY."""
from pathlib import Path
from mathutils import Quaternion
import sys,bpy,numpy as np,json
root=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(root/'common'))
import ct
cam=json.loads((root/'common'/'camera.json').read_bytes())['frames']
ct.reset()
c=ct.append(str(root/'seats'/'TABLE'/'out'/'food.blend'),'FOOD')
bpy.context.view_layer.update()
for species,anchor in [('chair',1038),('table',1098)]:
    camera=cam[anchor-1];R=np.array(Quaternion(camera['quat']).to_matrix())
    rows=[]
    for o in c.all_objects:
        if o.type!='MESH' or ('TABLE_'+species+'_i') not in o.name:continue
        if species=='chair' and 'oak' not in o.data.name:continue
        p=np.array(o.matrix_world.translation)
        p[2]+=(-.43 if species=='chair' else .74)
        r=p-np.array(camera['pos']);dist=np.linalg.norm(r);pan=r@R[:,0]/dist
        if species=='chair' and (pan>-.63 or dist<2.5):continue
        if species=='table' and dist<1.:continue
        rows.append((round(float(dist),3),o.name,o.data.name,p.round(3).tolist(),round(float(pan),3)))
    print(species,sorted(rows)[:5])
