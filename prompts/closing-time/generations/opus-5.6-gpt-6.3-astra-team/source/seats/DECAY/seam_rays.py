import bpy, collections, time
from mathutils import Vector
s = bpy.context.scene; T = time.time(); W = {"DECAY_litter_UPPER", "SHOPS_ARCADE_dressing", "DECAY_tree_leaves", "SHOPS_FASHION_mann_B"}
for o in s.objects:
    if o.hide_render or o.display_type in {"WIRE", "BOUNDS"} and False: o.hide_viewport = True
s.frame_set(745); dg = bpy.context.evaluated_depsgraph_get(); c = s.camera; fr = [c.matrix_world @ v for v in c.data.view_frame(scene=s)]; o = c.matrix_world.translation.copy(); st = 8; N = collections.Counter(); B = {}
clear = lambda ob: ob.type == "MESH" and any(m and any(k in m.name.lower() for k in ("glass", "mist", "haze", "air", "beam", "shaft", "steam")) for m in ob.data.materials)
for y in range(st // 2, 1080, st):
    for x in range(st // 2, 1920, st):
        q = fr[3] + (fr[0] - fr[3]) * (x / 1920) + (fr[2] - fr[3]) * (y / 1080); d = (q - o).normalized(); p = o
        for _ in range(8):
            h = s.ray_cast(dg, p, d)
            if not h[0]: break
            if clear(h[4]): p = h[1] + d * .002; continue
            n = h[4].name
            if n in W: N[n] += 1; b = B.setdefault(n, [9999, 9999, 0, 0]); b[:] = [min(b[0], x), min(b[1], y), max(b[2], x), max(b[3], y)]
            break
    if time.time() - T > 95: print("stopped at row", y); break
for n in W: print("SEE", n, "visible px about", N[n] * st * st, "box", B.get(n))
print("time", round(time.time() - T))
