import sys; sys.path.insert(0, 'core'); from common import *
import film, time, numpy as np
S = film.build([106], None, {}, ['B1', 'B2'], []); s = S.scene; t = time.time(); s.frame_set(106); dg = bpy.context.evaluated_depsgraph_get()
for k in ('powder', 'grain', 'lump'):
    o = bpy.data.objects.get('ARCHER_FLY_' + k); e = o.evaluated_get(dg); me = e.to_mesh(); print('TB2', k, len(me.vertices), len(me.polygons), [m.name for m in me.materials], e.hide_render); e.to_mesh_clear()
print('TB2 eval', round(time.time() - t, 2)); 
for n in ('ARCHER_KEY', 'ARCHER_BACK', 'ARCHER_FROSTBACK'): o = bpy.data.objects[n]; c = o.light_linking.receiver_collection; print('TB2', n, c.name if c else None, len(c.objects) if c else 0, {z.light_linking.link_state for z in c.collection_objects} if c else '')
