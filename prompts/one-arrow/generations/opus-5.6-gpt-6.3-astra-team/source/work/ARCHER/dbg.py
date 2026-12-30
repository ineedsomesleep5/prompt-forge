import sys; sys.path.insert(0, 'core'); from common import *
import film, numpy as np
S = film.build([40, 104], None, {}, ['B1', 'B2'], []); s = S.scene
for f in (40, 104):
    s.frame_set(f); dg = bpy.context.evaluated_depsgraph_get()
    for n in ('ARCHER_breath', 'ARCHER_FLY_grain', 'ARCHER_FLY_lump'):
        o = bpy.data.objects.get(n)
        if not o: print('DBG', f, n, 'missing'); continue
        e = o.evaluated_get(dg); me = e.to_mesh(); v = np.empty(len(me.vertices) * 3, 'f'); me.vertices.foreach_get('co', v); v = v.reshape(-1, 3); print('DBG', f, n, 'hide', e.hide_render, o.hide_viewport, len(v), len(me.polygons), v.min(0) if len(v) else '', v.max(0) if len(v) else '', [m.name if m else None for m in me.materials]); e.to_mesh_clear()
    m = bpy.data.materials.get('ARCHER_breath'); print('DBG vals', [(n.name, round(n.outputs[0].default_value, 4)) for n in m.node_tree.nodes if n.type == 'VALUE'], [(n.name, round(n.outputs[0].default_value, 4)) for n in m.evaluated_get(dg).node_tree.nodes if n.type == 'VALUE'])
for o in bpy.data.objects:
    if o.name.endswith('_snow'): w = np.array([o.matrix_world @ v.co for v in o.data.vertices]); print('CAP', o.name, len(w), w.min(0).round(2), w.max(0).round(2))
g = bpy.data.node_groups.get('ARCHER_fly_grain'); print('DBG', [(n.type, n.name) for n in g.nodes if n.type in ('VALUE', 'INPUT_ATTRIBUTE')][:12], g.animation_data)
