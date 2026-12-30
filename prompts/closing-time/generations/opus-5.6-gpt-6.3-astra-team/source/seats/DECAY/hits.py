"""first hit and railing-glass mirror hit on a grid, plus lights that are on. args: -- frame step out.json"""
import bpy, sys, json, time
A = sys.argv[sys.argv.index("--") + 1:]; f, st = int(A[0]), int(A[1]); s = bpy.context.scene; s.frame_set(f); T = time.time()
for o in s.objects: o.hide_viewport = bool(o.hide_render)
bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); c = s.camera; fr = [c.matrix_world @ v for v in c.data.view_frame(scene=s)]; o = c.matrix_world.translation.copy(); K = ("glass", "smoked", "mist", "air", "beam", "shaft", "haze"); G = {}
clear = {ob.name: any(m.material and any(k in m.material.name.lower() for k in K) for m in ob.material_slots) for ob in s.objects}
def go(p, d, n=7):
    for _ in range(n):
        h = s.ray_cast(dg, p, d)
        if not h[0]: return "sky", None
        if clear.get(h[4].name): p = h[1] + d * .002; G.setdefault("g", h) if "railing_glass" in h[4].name else 0; continue
        return h[4].name, h
    return "deep", None
R = []
for y in range(st // 2, 1080, st):
    for x in range(st // 2, 1920, st):
        q = fr[3] + (fr[0] - fr[3]) * (x / 1920) + (fr[2] - fr[3]) * (y / 1080); d = (q - o).normalized(); G.clear(); a, _ = go(o, d); m = ""
        if "g" in G: g = G["g"]; n = g[2].normalized(); r = d - 2 * d.dot(n) * n; m, _ = go(g[1] + r * .01, r)
        R.append([x, y, a, m])
    if time.time() - T > 45: print("HITS stopped at row", y); break
json.dump({"hits": R, "lights": {l.name: round(l.data.energy, 4) for l in s.objects if l.type == "LIGHT" and not l.hide_render and l.data.energy > 0}, "cam": [round(v, 5) for r in c.matrix_world for v in r]}, open(A[2], "w")); print("HITS", f, len(R), round(time.time() - T, 1), "s")
