import sys; sys.path.insert(0, 'core'); from common import *
reset(); c = append_collection('publish/SAM_B_DRAW.blend', 'SAM_B_DRAW')
for o in c.all_objects:
    if any(k in o.name for k in ('MASK', 'yodare', 'eye', 'mane', 'teeth')): print('MM', o.name, [s.material.name if s.material else None for s in o.material_slots])
for m in bpy.data.materials:
    if 'eye' in m.name.lower(): print('EYE', m.name, [(n.type, n.name, n.label) for n in m.node_tree.nodes][:40])
