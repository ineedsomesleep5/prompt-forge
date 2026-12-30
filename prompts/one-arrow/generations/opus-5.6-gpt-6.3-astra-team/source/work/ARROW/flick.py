"""how bright, how warm and how big the head is, frame by frame (numpy steel): finds blinking.  python work/ARROW/flick.py a b step"""
import sys; a_, b_, st_ = map(int, sys.argv[1:4]); sys.argv = ['x', '561']; sys.path.insert(0, 'work/ARROW')
import headnp as H, numpy as np, cam, arrow as A, math
D = {k: v[::9] for k, v in H.D.items()}
for f in range(a_, b_ + 1, st_):
    e = cam.at(f); T, ro = A.pose(f); p = A._rot(f); c, s = math.cos(p), math.sin(p); cr, sr = math.cos(ro), math.sin(ro); M = np.array([[c, 0, -s], [0, 1, 0], [s, 0, c]]) @ np.array([[1, 0, 0], [0, cr, -sr], [0, sr, cr]])
    X = D['P'] @ M.T + np.array(T); C = np.array(e['loc']); d = X - C; z = d @ np.array(e['dir']); I = d / np.linalg.norm(d, axis=1)[:, None]; N = D['N'] @ M.T; g = np.nonzero(((N * I).sum(1) < 0) & (D['forge'] < .5))[0]; k = e['lens'] / 36
    x = (.5 + k * (d @ np.array(e['right'])) / z) * 1920; y = (.5 - k * 16 / 9 * (d @ np.array(e['up'])) / z) * 1080; B = np.full((1080, 1920), 1e9)
    xi, yi = x[g].astype(int), y[g].astype(int); ok = (xi >= 0) & (xi < 1920) & (yi >= 0) & (yi < 1080); g, xi, yi = g[ok], xi[ok], yi[ok]
    if len(g) < 20: print(f, 'off'); continue
    o = np.argsort(-z[g]); im = np.full((1080, 1920), -1); im[yi[o], xi[o]] = g[o]; q = im[im >= 0]; col = H.SH.shade({k_: v[q] for k_, v in D.items()}, N[q], I[q], M, f); L = col @ np.array([.0722, .7152, .2126]); hgt = np.ptp(np.nonzero((im >= 0).any(1))[0]); print(f, f'high {hgt:4d}px area {len(q):6d} mean {L.mean():.3f} p95 {np.percentile(L, 95):.2f} warm {(col[:, 2] / (col[:, 0] + 1e-3)).mean():.2f}', '#' * int(L.mean() * 120), flush=True)
