"""WORLD: quick look at the wind-shaped snow alone (light, ~100 MB, few seconds): hill shade + a view from the arrow's height"""
import re, sys, numpy as np, numba as nb, cv2
sys.path.insert(0, "core"); src = open("work/WORLD/ground_sim.py", encoding="utf8").read(); nb.set_num_threads(2)
from ground import ss
exec(src[src.index("@nb.njit(parallel=True"):src.index("import ground as _g")].replace(", cache=True", "")); b = src[src.index("    def crests("):src.index("    H = np.maximum(.03, .135 +")]; exec("\n".join(l[4:] for l in b.split("\n")))
r = .02; X, Y = np.meshgrid(np.arange(56, 74, r), np.arange(-7, 7, r), indexing="ij"); from scipy import ndimage as ni; Z = ni.gaussian_filter(sastrugi(X, Y), .7); gx, gy = np.gradient(Z, r); sl = np.degrees(np.arctan(-gx)); print("relief", np.percentile(Z, (2, 50, 98)).round(3), "slope to castle p50/90/97/99.5", np.percentile(sl, (50, 90, 97, 99.5)).round(1))
# from the arrow: camera at x 56, 1.5 m up, looks at +x; light low from the castle (+x, 6 deg), sky from above
W, H, f = 960, 540, 900; img = np.zeros((H, W), np.float32); zb = np.full(W, -1e9)
n = np.stack([-gx, -gy, np.ones_like(gx)], -1); n /= np.linalg.norm(n, axis=-1, keepdims=True); L = np.array([np.cos(.12), .15, np.sin(.12)]); L /= np.linalg.norm(L); sh = .30 * n[..., 2] + 1.6 * np.clip(n @ L, 0, 1)
hor = np.full(X.shape[1], -1e9); lit = np.ones_like(Z)          # shadows of the low light
for i in range(X.shape[0] - 1, -1, -1): hor = hor - r * np.tan(.12); lit[i] = np.clip((Z[i] - hor) / .012 + 1, 0, 1); hor = np.maximum(hor, Z[i])
sh = .30 * n[..., 2] + 1.6 * np.clip(n @ L, 0, 1) * lit
for px in range(W):
    a = (px - W / 2) / f; t = np.arange(1.2, 17.5, .02); xs = t; ys = a * t; i = (xs / r).astype(int); j = ((ys + 7) / r).astype(int); ok = (j >= 0) & (j < X.shape[1]) & (i < X.shape[0]); t, i, j = t[ok], i[ok], j[ok]
    v = H * .18 + (1.5 - Z[i, j]) / t * f; top = H
    for k in range(len(t)):
        q = int(v[k])
        if q < top: img[max(q, 0):top, px] = sh[i[k], j[k]]; top = max(q, 0)
hs = np.clip(.42 - 1.0 * gx + .3 * gy, 0, 1)[::-1]; hs = cv2.resize(hs.astype(np.float32), (755, 971)); out = np.clip(img / 1.0, 0, 1) ** .6
cv2.imwrite("stills/WORLD/drift_view.png", (out * 255).astype(np.uint8)); cv2.imwrite("stills/WORLD/drift_top.png", (hs * 255).astype(np.uint8))
