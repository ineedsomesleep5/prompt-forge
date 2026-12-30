"""embers() of core/fire.py without Blender: how many embers stand in the picture of B8, and where. also the cost of the positions near the lens elsewhere"""
import sys, re, math, json, os, random, numpy as np; sys.path[:0] = ["core"]; import path
src = open("core/fire.py", encoding="utf8").read(); a = src.index("def embers("); b = src.index('    me = bpy.data.meshes.new("FIRE_EMBERS")'); code = src[a:b] + "    return p, sz, heat, vel, m\n"
P = lambda *q: os.path.join(*q); G = dict(np=np, math=math, json=json, os=os, random=random, path=path, P=P); import firetable
G.update({k: getattr(firetable, k) for k in dir(firetable) if k.isupper()}); exec(code, G); p, sz, heat, vel, m = G["embers"](None); print("embers", len(p), "of the castle", m, flush=True)
for e in json.load(open("core/cams/FILM.json"))["f"]:
    f = int(e["n"])
    if f not in (300, 440, 520, 700, 740, 764, 790, 804, 806, 812, 822, 827, 834, 840, 846): continue
    w, x, y, z = e["quat"]; M = np.array([[1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)], [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)], [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]])
    n = len(vel) if len(vel) == len(p) else len(p); q = p + vel[:n] * (path.tw(f) - 1.16) if len(vel) == len(p) else p; c = (q - np.array(e["loc"])) @ M; d = -c[:, 2]; k = e["lens"] / 36; u = .5 + c[:, 0] / np.maximum(d, 1e-3) * k; v = c[:, 1] / np.maximum(d, 1e-3) * k; near = np.arange(len(p)) < len(p) - m
    i = (d > .02) & (np.abs(v) < .29) & (u > 0) & (u < 1); ap = e["lens"] / e["fstop"] / 1000; blur = ap * k * 1920 * np.abs(1 / e["focus"] - 1 / np.maximum(d, .02)); px = sz / np.maximum(d, .02) * k * 1920
    j = i & near; big = j & (px > 3); print(f"f{f} near: {j.sum():4d} in frame, right 2/3: {(j & (u > .33)).sum():4d}, over 3 px: {big.sum():3d}, largest {px[j].max() if j.any() else 0:5.1f} px, nearest {d[j].min() if j.any() else 9:.2f} m (focus {e['focus']:.2f}); castle {(i & ~near).sum()}", flush=True)
