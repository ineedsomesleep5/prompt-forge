"""how many transparent cards the camera rays cross: covered part of the picture per fire, every 24 frames"""
import json, math, sys, os, numpy as np; sys.path[:0] = ["core"]; import firetable as ft
C = {int(e["n"]): e for e in json.load(open("core/cams/FILM.json"))["f"]}; R = {n: json.load(open(f"cache/FIRE/{n}/cards.json")) for n in ft.FIRES if os.path.exists(f"cache/FIRE/{n}/cards.json")}
for f in range(12, 865, 24):
    e = C[f]; w, x, y, z = e["quat"]; M = np.array([[1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)], [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)], [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]]); k = e["lens"] / 36; o = {}
    for n, S in R.items():
        if not ft.FIRES[n]["r"][0] <= f <= ft.FIRES[n]["r"][1]: continue
        for s, d in S.items():
            v = d.get(str(f))
            if not v: continue
            cx, cy, cz, a, W, H = v; r = np.array((-math.sin(a), math.cos(a), 0)); P = np.array([(np.array((cx, cy, cz)) + r * i * W / 2 + np.array((0, 0, j * H / 2)) - e["loc"]) @ M for i in (-1, 1) for j in (-1, 1)]); D = np.maximum(-P[:, 2], .05); u, q = P[:, 0] / D * k, P[:, 1] / D * k
            ar = max(0, min(.5, u.max()) - max(-.5, u.min())) * max(0, min(.28125, q.max()) - max(-.28125, q.min())) / .5625; o[n] = o.get(n, 0) + ar
    t = sorted(((round(v, 2), n) for n, v in o.items() if v > .02), reverse=True); print(f"f{f}: {sum(o.values()):.2f} pictures of cards;", " ".join(f"{n} {v}" for v, n in t[:8]))
