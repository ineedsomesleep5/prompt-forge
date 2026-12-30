import sys; sys.path.insert(0, 'core')
import bpy, film, cam
from mathutils import Vector
S = film.build([829], None, {}, ['ARROW', 'B7', 'B8'], []); s = S.scene
for f in (790, 829):
    s.frame_set(f); d = bpy.context.evaluated_depsgraph_get(); e = cam.at(f); k = e['lens'] / 36; C = Vector(e['loc'])
    for u, v in ((.25, .5), (.4, .3), (.52, .8), (.75, .5)):
        w = (Vector(e['dir']) + Vector(e['right']) * ((u - .5) / k) + Vector(e['up']) * ((.5 - v) * 9 / 16 / k)).normalized(); o = C; h = []
        for _ in range(3):
            ok, p, n, i, ob, m = s.ray_cast(d, o, w)
            if not ok: break
            h.append((ob.name, round((p - C).length, 3), [x.material.name for x in ob.material_slots][:2] if ob.material_slots else [], ob.hide_render)); o = p + w * 1e-4
        print('RAY', f, (u, v), h)
