"""what does the railing glass mirror at some pixel areas. args: -- frame step x0,x1,y0,y1 [more areas]"""
import bpy, sys, collections
A = sys.argv[sys.argv.index("--") + 1:]; f, st = int(A[0]), int(A[1]); s = bpy.context.scene; s.frame_set(f)
for o in s.objects: o.hide_viewport = bool(o.hide_render)
bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); c = s.camera; fr = [c.matrix_world @ v for v in c.data.view_frame(scene=s)]; o = c.matrix_world.translation.copy(); K = ("glass", "smoked", "mist", "air", "beam", "shaft", "haze")
def mat(h):
    ob = h[4]; me = ob.evaluated_get(dg).data; pg = getattr(me, "polygons", ()); i = pg[h[3]].material_index if h[3] < len(pg) else 0; return ob.material_slots[i].name if i < len(ob.material_slots) else "-"
for a in A[2:]:
    x0, x1, y0, y1 = map(int, a.split(",")); N = collections.Counter(); T = collections.Counter()
    for y in range(y0, y1, st):
        for x in range(x0, x1, st):
            q = fr[3] + (fr[0] - fr[3]) * (x / 1920) + (fr[2] - fr[3]) * (y / 1080); d = (q - o).normalized(); h = s.ray_cast(dg, o, d)
            if not h[0]: continue
            T[h[4].name] += 1
            if "railing_glass" not in h[4].name: continue
            n = h[2].normalized(); r = d - 2 * d.dot(n) * n; p = h[1] + r * .01; L = "nothing"
            for _ in range(8):
                g = s.ray_cast(dg, p, r)
                if not g[0]: break
                m = mat(g)
                if any(k in m.lower() for k in K): p = g[1] + r * .002; continue
                L = g[4].name + "/" + m; break
            N[L] += 1
    print("MIRR", f, a, "first hit", T.most_common(2))
    for k, n in N.most_common(9): print("MIRR   ", n, k)
