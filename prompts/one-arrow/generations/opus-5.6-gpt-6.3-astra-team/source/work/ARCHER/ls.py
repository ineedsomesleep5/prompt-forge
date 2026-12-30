import sys; sys.path.insert(0, 'core'); from common import *
reset(); c = append_collection('publish/SAM_B_DRAW.blend', 'SAM_B_DRAW'); bpy.context.scene.frame_set(97); dg = bpy.context.evaluated_depsgraph_get()
for o in sorted(c.all_objects, key=lambda o: o.name): e = o.evaluated_get(dg); print('OB', o.name, o.type, 'hide' if o.hide_render else '', len(o.data.vertices) if o.type == 'MESH' else '', len(e.data.vertices) if o.type == 'MESH' else '', tuple(round(x, 2) for x in o.matrix_world.translation), o.get('part'), o.parent_bone)
