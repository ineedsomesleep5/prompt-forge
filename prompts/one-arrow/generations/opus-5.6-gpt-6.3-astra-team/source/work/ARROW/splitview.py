"""the split as CAM sees it, painted in numpy from the caches (no Blender).  python work/ARROW/splitview.py [frames] [folder] [topo] -> stills/ARROW/splitview.png"""
import numpy as np, cv2, sys, time; sys.path.insert(0, 'core'); import arrow as A, cam, path
from concurrent.futures import ThreadPoolExecutor
FR = [int(x) for x in (sys.argv[1] if len(sys.argv) > 1 else '609,617,621,625,629,633,637,641,645,649,653,657').split(',')]; D = sys.argv[2] if len(sys.argv) > 2 else 'publish/arrow'; Z = np.load(sys.argv[3] if len(sys.argv) > 3 else 'work/ARROW/split_topo.npz'); ps = Z['ps']; W, H = 960, 540
FC = {n: Z[n + '_f'] for n in (sys.argv[4].split(',') if len(sys.argv) > 4 else ('STRIPS', 'FIBRES', 'SILK', 'FEATHERS', 'DEBRIS'))}; MT = {n: Z[n + '_m'] for n in FC}
def verts(n, p):
    nv = int(FC[n].max()) + 1; f = f'{D}/{n}.pc2'; nv = np.fromfile(f, '<i4', 1, offset=16)[0]; j = int(np.clip(np.searchsorted(ps, p) - 1, 0, len(ps) - 2)); u = np.clip((p - ps[j]) / (ps[j + 1] - ps[j]), 0, 1); g = lambda j: np.fromfile(f, '<f4', nv * 3, offset=32 + j * nv * 12).reshape(-1, 3); return g(j) * (1 - u) + g(j + 1) * u
COL = dict(STRIPS=[(26, 40, 78), (128, 180, 214)], FIBRES=[(140, 188, 218)], SILK=[(90, 60, 45)], FEATHERS=[(200, 205, 210), (150, 170, 190), (60, 70, 80)], DEBRIS=[(26, 40, 78), (128, 180, 214)])
def frame(f):
    p = min(max((1 + A.FOE_K) * (path.tip(f)[0] - 64.), 0), ps[-1]); T = np.array(A.foe_tip(f)); e = cam.at(f); C = np.array(e['loc']); r, u, d = (np.array(e[k]) for k in ('right', 'up', 'dir')); k = e['lens'] / 36 * W; im = np.zeros((H, W, 3), 'u1'); im[:] = np.linspace(95, 150, H)[:, None, None] * np.array([1., .88, .8])[None, None]; J = []
    for n in FC:
        V = verts(n, p) + T; q = V - C; z = q @ d; s = np.stack([W / 2 + k * (q @ r) / np.maximum(z, 1e-3), H / 2 - k * (q @ u) / np.maximum(z, 1e-3)], -1); F = FC[n]; zf = z[F].min(1); ok = (zf > .012) & (np.abs(s[F] - (W / 2, H / 2)) < 2500).all((1, 2)); i = np.nonzero(ok)[0]; a, b, c = V[F[i, 0]], V[F[i, 1]], V[F[i, 2]]; N = np.cross(b - a, c - a); N /= np.linalg.norm(N, axis=1)[:, None] + 1e-12; v = q[F[i, 0]]; N *= -np.sign((N * v).sum(1))[:, None]
        L = .30 + .45 * np.clip(N @ np.array([-.3, -.35, .85]), 0, 1) + .35 * np.clip(-(N * v).sum(1) / np.linalg.norm(v, axis=1), 0, 1); cl = np.array(COL[n], 'f4')[np.minimum(MT[n][i], len(COL[n]) - 1)] * L[:, None]; J.append((z[F[i]].mean(1), s[F[i]], cl))
    S = np.linspace(0, 1, 160); P = np.array([A.point(f, x) for x in S]); q = P - C; z = q @ d; s = np.stack([W / 2 + k * (q @ r) / z, H / 2 - k * (q @ u) / z], -1); rad = np.where(S < .08, .011 * np.sin(np.pi * np.clip(S / .08, 0, 1) ** .6), .0043)
    zz = np.concatenate([j[0] for j in J]); ss = np.concatenate([j[1] for j in J]); cc = np.clip(np.concatenate([j[2] for j in J]), 0, 255); o = np.argsort(-zz); px = np.rint(ss[o] * 16).astype('i4'); cl = cc[o].tolist(); zz = zz[o]; own = sorted([(z[i], i) for i in range(159) if z[i] > .01 and z[i + 1] > .01], reverse=True); m = 0
    def mine(i): cv2.line(im, tuple(int(x) for x in np.clip(s[i], -4000, 4000)), tuple(int(x) for x in np.clip(s[i + 1], -4000, 4000)), (150, 140, 135) if S[i] < .08 else (22, 26, 60), max(1, int(2 * k * rad[i] / z[i])), cv2.LINE_AA)
    for i in range(len(px)):
        while m < len(own) and own[m][0] > zz[i]: mine(own[m][1]); m += 1
        cv2.fillConvexPoly(im, px[i], cl[i], cv2.LINE_AA, 4)
    while m < len(own): mine(own[m][1]); m += 1
    cv2.putText(im, f'{f} p={p:.2f}', (8, 24), 0, .7, (0, 255, 255), 2); return im
if __name__ == '__main__':
    t = time.time(); I = list(ThreadPoolExecutor(4).map(frame, FR))
    while len(I) % 3: I.append(I[0] * 0)
    g = np.vstack([np.hstack(I[i:i + 3]) for i in range(0, len(I), 3)]); cv2.imwrite('stills/ARROW/splitview.png', cv2.resize(g, None, fx=.72, fy=.72, interpolation=cv2.INTER_AREA)); print('%.1f s' % (time.time() - t))
