"""objects and lights at one pixel area. args: -- frame x0 x1 y0 y1 step"""
import bpy, sys, collections
from bpy_extras.object_utils import world_to_camera_view as W
f, x0, x1, y0, y1, st = map(int, sys.argv[sys.argv.index("--") + 1:]); s = bpy.context.scene; s.frame_set(f)
for o in s.objects: o.hide_viewport = bool(o.hide_render)
bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); c = s.camera; fr = [c.matrix_world @ v for v in c.data.view_frame(scene=s)]; o = c.matrix_world.translation.copy(); N = collections.Counter(); P = {}
for y in range(y0, y1, st):
    for x in range(x0, x1, st):
        q = fr[3] + (fr[0] - fr[3]) * (x / 1920) + (fr[2] - fr[3]) * (y / 1080); d = (q - o).normalized(); p = o; L = []
        for _ in range(6):
            h = s.ray_cast(dg, p, d)
            if not h[0]: break
            ob = h[4]; me = ob.evaluated_get(dg).data; pg = getattr(me, "polygons", ()); i = pg[h[3]].material_index if h[3] < len(pg) else 0; m = ob.material_slots[i].name if i < len(ob.material_slots) else "-"
            L.append(ob.name + "/" + m); P[L[-1]] = tuple(round(v, 2) for v in h[1])
            if any(k in m.lower() for k in ("glass", "mist", "haze", "air", "beam", "shaft", "smoked")): p = h[1] + d * .002; continue
            break
        N[" > ".join(L)] += 1
print("PIX", f, x0, x1, y0, y1)
for k, n in N.most_common(12): print("PIX  ", n, k, P.get(k.split(" > ")[-1]))
for l in s.objects:
    if l.type == "LIGHT" and not l.hide_render:
        v = W(s, c, l.matrix_world.translation); X, Y = v.x * 1920, (1 - v.y) * 1080
        if v.z > 0 and x0 - 25 < X < x1 + 25 and y0 - 25 < Y < y1 + 25: print("PIX   light", l.name, l.data.type, round(l.data.energy, 3), round(X), round(Y), "dist", round(v.z, 1))
