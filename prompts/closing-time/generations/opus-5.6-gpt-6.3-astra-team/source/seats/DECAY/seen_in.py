"""in which frames can one object be seen. args: -- name step frame [frame ...]"""
import bpy, sys
A = sys.argv[sys.argv.index("--") + 1:]; name, st = A[0], int(A[1]); s = bpy.context.scene
s.frame_set(int(A[2]))
for o in s.objects: o.hide_viewport = bool(o.hide_render)
for f in map(int, A[2:]):
    s.frame_set(f); bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); c = s.camera; fr = [c.matrix_world @ v for v in c.data.view_frame(scene=s)]; o = c.matrix_world.translation.copy(); n = 0; b = [9999, 9999, 0, 0]
    for y in range(st // 2, 1080, st):
        for x in range(st // 2, 1920, st):
            q = fr[3] + (fr[0] - fr[3]) * (x / 1920) + (fr[2] - fr[3]) * (y / 1080); d = (q - o).normalized(); p = o
            for _ in range(5):
                h = s.ray_cast(dg, p, d)
                if not h[0]: break
                if h[4].name == name: n += 1; b = [min(b[0], x), min(b[1], y), max(b[2], x), max(b[3], y)]; break
                if any(m and any(k in m.name.lower() for k in ("glass", "smoked", "mist", "air", "beam", "shaft")) for m in getattr(h[4].data, "materials", ())): p = h[1] + d * .002; continue
                break
    print("SEEN", f, name, "px about", n * st * st, b if n else "")
