"""SCENE.blend --python work/ASM/t_flk.py -- R07 625  -> work/ASM/seam/flk_<sec>_<f>.json : for each small thing (snow, ash, sparks, chips) number of points/instances and evaluated point positions on screen"""
import bpy, sys, json, re, numpy as np; a = sys.argv[sys.argv.index("--") + 1:]; s = bpy.context.scene; f = int(a[1]); s.frame_set(f); d = bpy.context.evaluated_depsgraph_get()
W = np.linalg.inv(np.array(s.camera.evaluated_get(d).matrix_world)); cam = s.camera.data; k = cam.lens / cam.sensor_width * 1920; R = {}; T = {}
for i in d.object_instances:
    if not i.show_self: continue
    o = i.object; n = o.original.name; M = np.array(i.matrix_world); g = o.data; T.setdefault(n, [0, 0, []]); t = T[n]; t[0] += 1; at = g.attributes.get("position") if hasattr(g, "attributes") else None; t[1] += len(at.data) if at else 0
    if re.search(r"WF_|snow|SPLIT|EMBER|SPARK|ASH|DUST|DEBRIS|FALL|flake", n, re.I) and len(t[2]) < 60000:
        if at is not None and t[0] <= 1:
            v = np.empty(len(at.data) * 3, "f4"); at.data.foreach_get("vector", v); v = v.reshape(-1, 3) @ M[:3, :3].T + M[:3, 3]
        else: v = M[:3, 3][None]
        P = v @ W[:3, :3].T + W[:3, 3]; z = -P[:, 2]; ok = z > .02; x = P[ok, 0] / z[ok] * k + 960; y = 540 - P[ok, 1] / z[ok] * k; q = (x > 1450) & (x < 1850) & (y > 100) & (y < 420); t[2] += [[round(float(u), 1) for u in r] for r in np.stack([x[q], y[q], z[ok][q]], 1)[:20000]]
json.dump(T, open(f"work/ASM/seam/flk_{a[0]}_{f}.json", "w")); print("FLK", len(T))
