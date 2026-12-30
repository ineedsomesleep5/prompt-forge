"""which hats / back banners / war banners fill a big part of the frame, and for how long. slabs.py [stage]"""
import sys, json, numpy as np; sys.path.insert(0, 'core'); from ground import ground_z as GZ
D = 'work/ARMY/stage/' if 'stage' in sys.argv else 'core/'; L = np.load(D + 'army_layout.npz'); meta = json.load(open(D + 'army_meta.json')); men, sp, fl = L['men'], L['spears'], L['flags']; F = {e['n']: e for e in json.load(open('core/cams/FILM.json'))['f']}
def R(q): w, x, y, z = q; return np.array([[1 - 2 * (y * y + z * z), 2 * (x * y - w * z), 2 * (x * z + w * y)], [2 * (x * y + w * z), 1 - 2 * (x * x + z * z), 2 * (y * z - w * x)], [2 * (x * z - w * y), 2 * (y * z + w * x), 1 - 2 * (x * x + y * y)]])
k = np.where(np.abs(men[:, 1]) < 6)[0]; P, rad, nm = [], [], []
for i in k:
    m = men[i]; s = meta['soldiers'][int(m[4])]; h = np.array(s['hat']) * m[3]; c, q = np.cos(m[2]), np.sin(m[2]); P.append([m[0] + c * h[0] - q * h[1], m[1] + q * h[0] + c * h[1], GZ(m[0], m[1]) + h[2]]); rad.append(.23); nm.append(f"hat {s['pose']} {s['outfit']['hat']} man{i} x{m[0]:.1f} y{m[1]:.2f}")
for x in sp[(sp[:, 10] > 50) & (np.abs(sp[:, 1]) < 6)]:
    t = 1.5 - x[8]; g = np.array([x[0], x[1], GZ(x[0], x[1])]) + x[2:5] + x[5:8] * (t - .45); P.append(g + [0, .2, 0]); rad.append(.36); nm.append(f"backbanner x{x[0]:.1f} y{x[1]:.2f}")
for x in fl[np.abs(fl[:, 1]) < 8]: P.append([x[0], x[1] + .35, GZ(x[0], x[1]) + 3.7 * x[3]]); rad.append(.7); nm.append(f"warbanner x{x[0]:.1f} y{x[1]:.2f}")
TH = .04; P, rad = np.array(P), np.array(rad); hit = {}
for f in range(140, 440):
    e = F[f]; v = (P - np.array(e['loc'])) @ R(e['quat']); z = -v[:, 2]; k_ = e['lens'] / 18.; ok = z > .12; u = np.where(ok, v[:, 0] / np.maximum(z, .01) * k_, 9); w = np.where(ok, v[:, 1] / np.maximum(z, .01) * k_ / .5625, 9); r = np.where(ok, rad / np.maximum(z, .01) * k_, 0)
    a = np.minimum(u + r, 1) - np.maximum(u - r, -1); b = np.minimum(w + r / .5625 * .5, 1) - np.maximum(w - r / .5625 * .5, -1); cov = np.clip(a, 0, 2) * np.clip(b, 0, 2) / 4
    for i in np.where(cov > TH)[0]: hit.setdefault(i, []).append((f, round(float(cov[i]), 2)))
for i, h in sorted(hit.items(), key=lambda x: -sum(c for _, c in x[1]))[:22]: print(nm[i], f"f{h[0][0]}-{h[-1][0]} ({len(h)} frames) max {max(c for _, c in h)}")
