import sys, json, numpy as np; sys.path[:0] = ["core", "work/FIRE"]; av = sys.argv[1:]; sys.argv = sys.argv[:1]
import path; CJ = {int(e["n"]): e["loc"] for e in json.load(open("core/cams/FILM.json"))["f"]}
from scipy.ndimage import map_coordinates
for a in av:
    n, i = a.split("@"); i = int(i); O = np.load(f"cache/FIRE/banner_t/{n}.npy", mmap_mode="r"); x = np.asarray(O[i]).astype(float); ny, nz = x.shape[:2]; g = np.mgrid[0:ny - 1:ny * 6j, 0:nz - 1:nz * 6j]; p = np.stack([map_coordinates(x[..., c], g, order=1) for c in range(3)], -1); d = np.hypot(p[..., 1], p[..., 2] - 1.70); m = d < .012; u, v = g[0][m], g[1][m]
    xs = p[m][:, 0]; k = d.argmin(); hu, hv = g[0].ravel()[k] / (ny - 1) * 1.03 - .66, g[1].ravel()[k] / (nz - 1) * 2.8 + .55; hx = p.reshape(-1, 3)[k, 0]; r = (np.abs(p[..., 1] + .12) < .30) & (np.abs(p[..., 2] - 1.75) < .22); sp = np.abs(np.asarray(O[min(i + 1, len(O) - 1)], float) - x).max() * 120
    print(a, "hit param y %.3f z %.3f" % (hu, hv), "x %.3f" % hx, "layers x", np.round(np.percentile(xs, [0, 50, 100]), 3), "x rel. to hit in the lens tube: %.2f .. %.2f" % (p[r][:, 0].min() - hx, p[r][:, 0].max() - hx), "all x %.2f..%.2f" % (x[..., 0].min() - hx, x[..., 0].max() - hx), "max speed %.1f" % sp)
print({f: np.round(np.array(CJ[f]) - (51.78, 0, 1.7), 2).tolist() for f in (440, 455, 462, 466, 470, 473, 476, 478)})
