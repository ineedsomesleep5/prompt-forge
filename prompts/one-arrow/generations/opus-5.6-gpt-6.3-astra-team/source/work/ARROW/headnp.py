"""the arrow head at 1:1 as the lens sees it, shaded in numpy: development of the steel without the render queue.
python work/ARROW/headnp.py [frames] -> stills/ARROW/headnp.png"""
import sys, os, math, time; os.environ['OPENCV_IO_ENABLE_OPENEXR'] = '1'; sys.path.insert(0, 'core'); sys.path.insert(0, 'work/ARROW')
from unittest.mock import MagicMock
import importlib.machinery as im
for n in ('bpy', 'mathutils', 'bmesh'):
    m = MagicMock(); m.__spec__ = im.ModuleSpec(n, None); sys.modules[n] = m
import numpy as np, cv2, cam, arrow as A, geo as G, steelnp as SH
FR = [int(x) for x in sys.argv[1].split(',')] if len(sys.argv) > 1 else [561, 577, 590, 665, 715, 726, 737, 745, 753, 215, 306, 345]
SS = 3; PAD = 40; ac = G.Acc(); G.head(ac); grids = []
for (o, n, at), v, uv in zip(ac.nat, ac.v, ac.uv): grids.append((v, uv, at))
def up(a, nu, nv, U, W): return cv2.resize(a.reshape(nu, nv, -1).astype('f4'), (W, U), interpolation=cv2.INTER_LINEAR).reshape(U, W, -1)
Q = []
for v, uv, at in grids:
    neck = len(v) == 40 * 48; nu, nv = (40, 48) if neck else (520, len(v) // 520); U, W = (300, 400) if neck else (1700, 260) if FR[0] < 768 else (4200, 420)
    P = v.reshape(nu, nv, 3).astype('f8'); a, b = np.gradient(P, axis=0), np.gradient(P, axis=1); N = np.cross(a, b); N /= np.linalg.norm(N, axis=-1, keepdims=True) + 1e-15
    c = np.array([0, 0, 0.]) if neck else None; out = P - np.stack([P[..., 0], 0 * P[..., 0], 0 * P[..., 0]], -1); N *= np.sign((N * out).sum(-1, keepdims=True) + 1e-12)
    q = dict(P=up(P, nu, nv, U, W), N=up(N, nu, nv, U, W), uv=up(uv, nu, nv, U, W))
    for k in ('forge', 'edge', 'dist', 'tt', 'half'): q[k] = up(np.asarray(at.get(k, np.zeros(nu * nv)), 'f4'), nu, nv, U, W)[..., 0]
    Q.append({k: x.reshape(-1, x.shape[-1]) if x.ndim == 3 else x.reshape(-1) for k, x in q.items()})
D = {k: np.concatenate([q[k] for q in Q]) for k in Q[0]}
def view(f):
    ZM = .5 if f >= 768 else 1.; SS = 2 if f >= 790 else 3
    e = cam.at(f); T, ro = A.pose(f); p = A._rot(f); c, s = math.cos(p), math.sin(p); cr, sr = math.cos(ro), math.sin(ro); M = np.array([[c, 0, -s], [0, 1, 0], [s, 0, c]]) @ np.array([[1, 0, 0], [0, cr, -sr], [0, sr, cr]])
    X = D['P'] @ M.T + np.array(T); C = np.array(e['loc']); d = X - C; z = d @ np.array(e['dir']); k = e['lens'] / 36; x = (.5 + k * (d @ np.array(e['right'])) / z) * 1920 * ZM; y = (.5 - k * 16 / 9 * (d @ np.array(e['up'])) / z) * 1080 * ZM
    if ZM < 1: x0, y0, w, h = 0, 0, 960, 540
    else: x0, y0 = int(x.min()) - PAD, int(y.min()) - PAD; w, h = int(x.max()) + PAD - x0, int(y.max()) + PAD - y0
    N = D['N'] @ M.T; I = d / np.linalg.norm(d, axis=1)[:, None]; face = ((N * I).sum(1) < 0) & (x > x0) & (x < x0 + w) & (y > y0) & (y < y0 + h)
    ix = ((x - x0) * SS).astype(int); iy = ((y - y0) * SS).astype(int); o = np.argsort(-z[face]); id_ = np.nonzero(face)[0][o]; buf = np.full((h * SS, w * SS), -1); buf[iy[id_], ix[id_]] = id_
    hit = buf >= 0; g = buf[hit]; col = SH.shade({k: v[g] for k, v in D.items()}, N[g], I[g], M, f); im_ = np.zeros((h * SS, w * SS, 3), 'f4') + np.array([.10, .115, .14], 'f4'); im_[hit] = col
    m = cv2.morphologyEx(hit.astype('u1'), cv2.MORPH_CLOSE, np.ones((3, 3), 'u1')).astype(bool) & ~hit; im_ = np.where(m[..., None], cv2.medianBlur(im_, 3), im_); im_ = cv2.resize(im_, (w, h), interpolation=cv2.INTER_AREA); return im_
def tone(x): x = np.maximum(x, 0) * 1.25; return np.clip((x * (2.51 * x + .03)) / (x * (2.43 * x + .59) + .14), 0, 1) ** (1 / 2.2)
if __name__ == '__main__':
    t = time.time(); T = []
    for f in FR:
        i = tone(view(f)); s = 440 / max(i.shape[:2]) if f < 768 else 1; s = max(1, min(4, s)); i = cv2.resize(i, None, fx=s, fy=s, interpolation=cv2.INTER_CUBIC); B = 460 if f < 768 else 960; c = np.zeros((460 if f < 768 else 540, B, 3), 'f4'); h, w = min(c.shape[0], i.shape[0]), min(B, i.shape[1]); c[:h, :w] = i[:h, :w]; c = (np.clip(c, 0, 1) * 255).astype('u1').copy(); cv2.putText(c, f'{f} x{s:.1f}', (6, 452), 0, .6, (0, 255, 255), 1); T.append(c)
    NC = 4 if FR[0] < 768 else 2
    while len(T) % NC: T.append(T[0] * 0)
    cv2.imwrite('stills/ARROW/headnp.png', np.vstack([np.hstack(T[i:i + NC]) for i in range(0, len(T), NC)])[..., ::1]); print('%.1f s' % (time.time() - t))
