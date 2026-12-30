"""visible pixels of the objects named in a json list, by sight lines. args: -- frame list.json step row0 row1"""
import bpy, sys, json, collections, time
from mathutils import Vector
A = sys.argv[sys.argv.index("--") + 1:]; f = int(A[0]); W = set(json.load(open(A[1]))); st = int(A[2]); r0, r1 = int(A[3]), int(A[4]); s = bpy.context.scene; T = time.time()
s.frame_set(f)
for o in s.objects:
    o.hide_viewport = bool(o.hide_render)
bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); c = s.camera; fr = [c.matrix_world @ v for v in c.data.view_frame(scene=s)]; o = c.matrix_world.translation.copy(); N = collections.Counter(); B = {}
clear = lambda ob: ob.type == "MESH" and any(m and any(k in m.name.lower() for k in ("glass", "mist", "haze", "air", "beam", "shaft", "steam")) for m in ob.data.materials)
for y in range(r0 + st // 2, r1, st):
    for x in range(st // 2, 1920, st):
        q = fr[3] + (fr[0] - fr[3]) * (x / 1920) + (fr[2] - fr[3]) * (y / 1080); d = (q - o).normalized(); p = o
        for _ in range(8):
            h = s.ray_cast(dg, p, d)
            if not h[0]: break
            n = h[4].name
            if n not in W and clear(h[4]): p = h[1] + d * .002; continue
            if n in W: N[n] += 1; b = B.setdefault(n, [9999, 9999, 0, 0]); b[:] = [min(b[0], x), min(b[1], y), max(b[2], x), max(b[3], y)]
            break
    if time.time() - T > 100: print("SEE stopped at row", y); break
print("SEE", f, "rows", r0, r1, "total visible px about", sum(N.values()) * st * st, [(n, k * st * st, B[n]) for n, k in N.most_common(14)])
