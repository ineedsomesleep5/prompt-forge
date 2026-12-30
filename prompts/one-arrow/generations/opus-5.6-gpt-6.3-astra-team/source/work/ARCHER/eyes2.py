import sys; sys.path.insert(0, 'core'); from common import *
import film, cam, numpy as np
S = film.build([64], None, {}, ['B1'], []); s = S.scene; F = (1, 16, 34, 50, 64, 78, 90, 100, 108); H = {}
eyes = [o for o in bpy.data.objects if o.get('part') == 'MASK' and '_eye' in o.name]
for f in F:
    s.frame_set(f); dg = bpy.context.evaluated_depsgraph_get(); C = Vector(cam.at(f)['loc'])
    for o in eyes:
        e = o.evaluated_get(dg); me = e.data; M = e.matrix_world; hit = []
        for p in me.polygons:
            c = M @ p.center; n = (M.to_3x3() @ p.normal).normalized(); d = (C - c).normalized()
            if n.dot(d) < .15: continue
            q = c + d * .0012; ok = True
            for _ in range(25):      # towards the lens, only the mask, helmet and hair may hide the eye
                h = s.ray_cast(dg, q, d, distance=.35)
                if not h[0]: break
                if h[4].get('part') in ('MASK', 'KABUTO', 'HAIR'): ok = False; break
                q = h[1] + d * .001
            if ok: hit.append((*(2 * n.dot(d) * n - d), p.area * n.dot(d)))
        H[f, o.name[-1]] = np.array(hit) if hit else np.zeros((0, 4))
res = []
for yaw in range(-90, 100, 10):
    for z in (-.1, -.2, -.3, -.4, -.5, -.6):
        r = (1 - z * z) ** .5; D = np.array((r * math.cos(math.radians(yaw)), r * math.sin(math.radians(yaw)), z)); a = [sum(H[f, k][H[f, k][:, :3] @ D > math.cos(math.radians(7)), 3].sum() * 1e6 for k in 'LR') for f in F]; res.append((sum(x > .05 for x in a), min(a), yaw, z, [round(x, 2) for x in a]))
for r in sorted(res, reverse=True)[:14]: print('DIR', r[0], round(r[1], 3), 'yaw', r[2], 'z', r[3], r[4])
print('EYES at', [tuple(round(x, 3) for x in sum((o.matrix_world @ Vector(b) for b in o.bound_box), Vector()) / 8) for o in eyes])
