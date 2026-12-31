"""is the last crystal alone? python heroclear.py : every shown piece near it, and every one between it and the lens, frames 655 to 720"""
import sys, numpy as np
import motion; from table import *
Z = np.load(ROOT / "seats/o1/camera.npz"); T = motion.T; hr = int(np.flatnonzero(T["name"] == "hero_drop")[0]); R = T["half"].max(1); near, front = {}, {}
for f in range(655, 721, 3 if len(sys.argv) < 2 else int(sys.argv[1])):
    t = float(fc.phys(f)); k = int(np.argmin(abs(Z["frame"] - f))); C, M, hx = Z["pos"][k], Z["rot"][k], 18 / Z["lens"][k]; p, q, s = motion.state(t); st = motion.shards(t); h = p[hr]
    for tag, P, S, half in (("row", p, s, R), ("shard", st[0], st[2], st[3])):
        on = S > 0
        if tag == "row": on = on.copy(); on[hr] = False
        d = np.linalg.norm(P - h, axis=1) - half
        for i in np.flatnonzero(on & (half > .0099) & (d < .25)): a = near.setdefault((tag, int(i)), [9, f, f, round(float(half[i] * 2), 3)]); a[0] = min(a[0], round(float(d[i]), 3)); a[2] = f
        c = (P - C) @ M; zz = -c[:, 2]; hc = (h - C) @ M; hz_ = -hc[2]; x, y = c[:, 0] / np.maximum(zz, 1e-3), c[:, 1] / np.maximum(zz, 1e-3); r = np.hypot(x - hc[0] / hz_, y - hc[1] / hz_); lim = .062 / hz_ + half / np.maximum(zz, .01)
        for i in np.flatnonzero(on & (zz > .02) & (zz < hz_ - .012) & (r < lim)): a = front.setdefault((tag, int(i)), [f, f, round(float(half[i] * 2), 4), round(float(zz[i]), 3)]); a[1] = f
nm = lambda k: str(T["name"][k[1]]) if k[0] == "row" else ""
print("larger than 2 cm within 25 cm (surface, first frame, last frame, size):", len(near)); [print("  ", k, nm(k), v) for k, v in sorted(near.items(), key=lambda a: a[1][0])[:30]]
print("between it and the lens (first, last frame, size, distance to lens):", len(front)); [print("  ", k, nm(k), v) for k, v in sorted(front.items(), key=lambda a: -a[1][2])[:30]]
