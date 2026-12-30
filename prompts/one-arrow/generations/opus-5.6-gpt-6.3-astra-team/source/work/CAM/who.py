"""who is that: who.py -- frame u0,v0,u1,v1 maxdist MODULES     prints objects (and instances) with points inside this window of the picture (fractions, y from the top), nearer than maxdist"""
import sys, time; sys.path[:0] = ['core']; import film, cam as CM; from common import *
import numpy as np
a = args(); fr = int(a[0]); u0, v0, u1, v1 = map(float, a[1].split(",")); D = float(a[2]); S = film.build([fr], None, {}, a[3].split(","), []); s = S.scene
for f in (fr - 1, fr, fr + 1):
    s.frame_set(f); c = S.cam_at(f); w, x, y, z = c.quat; R = np.array([[1 - 2 * (y * y + z * z), 2 * (x * y - w * z), 2 * (x * z + w * y)], [2 * (x * y + w * z), 1 - 2 * (x * x + z * z), 2 * (y * z - w * x)], [2 * (x * z - w * y), 2 * (y * z + w * x), 1 - 2 * (x * x + y * y)]]); L = np.array(tuple(c.loc)); hit = {}; dg = bpy.context.evaluated_depsgraph_get()
    for i in dg.object_instances:
        o = i.object
        if o.hide_render or o.type not in ('MESH', 'POINTCLOUD', 'CURVES'): continue
        M = np.array(i.matrix_world)
        if o.type == 'MESH':
            n = len(o.data.vertices)
            if not n or n > 400000: continue
            X = np.empty(n * 3, 'f'); o.data.vertices.foreach_get("co", X)
        else:
            A = o.data.attributes.get("position"); n = len(A.data) if A else 0
            if not n: continue
            X = np.empty(n * 3, 'f'); A.data.foreach_get("vector", X)
        q = (X.reshape(-1, 3) @ M[:3, :3].T + M[:3, 3] - L) @ R; d = -q[:, 2]; k = (d > .02) & (d < D)
        if not k.any(): continue
        p = q[k, :2] / d[k, None] * c.lens / 36; u = p[:, 0] + .5; v = .5 - p[:, 1] * 16 / 9; m = (u > u0) & (u < u1) & (v > v0) & (v < v1)
        if m.any(): r = hit.setdefault((o.name, [t.name for t in o.data.materials if t][:2].__str__()), [0, 9., 0]); r[0] += int(m.sum()); r[1] = min(r[1], float(d[k][m].min())); r[2] += 1
    print("WHO", f, sorted([(round(r[1], 3), n, r[0], r[2]) for n, r in hit.items()])[:12], flush=True)
