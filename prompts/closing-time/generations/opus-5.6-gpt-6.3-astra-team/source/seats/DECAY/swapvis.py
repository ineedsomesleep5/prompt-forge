"""through the real stage: how many floor points that differ between the two maps does each frame see?"""
import sys, json; sys.path[:0] = [r"{{FOLDER}}/common"]
import bpy, numpy as np, ct, re, time
from mathutils import Vector, Quaternion
a, b = (np.load(ct.ROOT + f"/common/decay_maps/{n}.npy", mmap_mode="r").astype(np.float32) for n in ("ground", "ground_b")); e = ct.load("decay_maps/ground.json"); W, H = e["w"], e["h"]
X = e["x0"] + (np.arange(W) + .5) * (e["x1"] - e["x0"]) / W; Y = e["y0"] + (np.arange(H) + .5) * (e["y1"] - e["y0"]) / H
d = (np.abs(np.clip(a[..., 0], -2, 1) - np.clip(b[..., 0], -2, 1)) > .15) | (np.abs(a[..., 1:] - b[..., 1:]) > .06).any(-1); s = 10; g = d[s // 2::s, s // 2::s]; j, i = np.nonzero(g); P = np.c_[X[s // 2::s][i], Y[s // 2::s][j], np.zeros(len(i))]
print("DIFF points", len(P), "x", P[:, 0].min(), P[:, 0].max(), "right of the escalators", int(((P[:, 0] > 29.5) & (P[:, 1] < 0)).sum()), "left", int(((P[:, 0] > 29.5) & (P[:, 1] > 0)).sum()))
F = {c["f"]: c for c in ct.load("camera.json")["frames"]}; sc = bpy.context.scene; dg = bpy.context.evaluated_depsgraph_get(); soft = re.compile("glass|Glass|motes|web|air|Air|haze|steam|Laminated|glazing|DECAY_", re.I); t0 = time.time(); r = np.random.default_rng(1)
for f in [int(v) for v in sys.argv[sys.argv.index("--") + 1:]]:
    sc.frame_set(f); c = F[f]; R = np.array(Quaternion(c["quat"]).to_matrix()); o = np.array(c["pos"]); v = (P - o) @ R; k = c["lens"] / 36; z = -v[:, 2]; m = (z > .1) & (np.abs(v[:, 0] / np.maximum(z, .01) * k) < .53) & (np.abs(v[:, 1] / np.maximum(z, .01) * k) < .30); q = np.nonzero(m)[0]; q = q if len(q) < 500 else r.choice(q, 500, False); n = 0; ex = []; dg = bpy.context.evaluated_depsgraph_get()
    for p in q:
        T = Vector(P[p]); O = Vector(o); D = T - O; L = D.length; D.normalize(); pos = O; ok = True
        for _ in range(12):
            hit, loc, nn, ix, ob, mm = sc.ray_cast(dg, pos, D, distance=max(0, L - .03 - (pos - O).length))
            if not hit: break
            if soft.search(ob.name): pos = loc + D * .005; continue
            ok = False; break
        if ok: n += 1; ex.append(tuple(round(float(x), 1) for x in P[p][:2]))
    print("SEE", f, "in frame", int(m.sum()), "of", len(q), "tested visible", n, ex[:3], ex[-2:])
    if time.time() - t0 > 60: print("TIME"); break
