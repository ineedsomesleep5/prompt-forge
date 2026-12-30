"""which strands of the simulated mane stay: curled up ones and most of those that lie flat on the air go. keep(co, F) -> bool (N)"""
import numpy as np
def world(co, F, T): return np.stack([co[i] * T ** i for i in range(len(co))]).sum(0) @ F[:3, :3].T + F[:3, 3]
def keep(co, F, seed=3):
    r = np.random.default_rng(seed); N = co.shape[1]; bad = np.zeros(N, bool); flat = np.zeros(N)
    for T in (.05, .5, .95):
        W = world(co, F, T); D = np.diff(W, axis=1); l = np.linalg.norm(D, axis=2); L = l.sum(1); D /= l[..., None] + 1e-9; ch = np.linalg.norm(W[:, -1] - W[:, 0], axis=1) / L
        n = D.shape[1]; h = n // 3; back = (D[:, h:] * D[:, h - 4:h - 3]).sum(2).min(1); rise = np.maximum(np.diff(W[..., 2], axis=1), 0).sum(1) / L
        bad |= (ch < .86) | (rise > .10); flat = np.maximum(flat, ((W[..., 0] < -.22) & (W[..., 2] > 1.56)).mean(1))
    return ~bad & ((flat < .04) | (r.random(N) < .10)), flat
if __name__ == '__main__':
    import sys; sys.path.insert(0, 'core'); import cam; from PIL import Image, ImageDraw
    d = np.load('work/ARCHER/hair/mane_DRAW.npz'); g = np.load('work/ARCHER/hair/guides_DRAW.npz'); co, F = d['co'].astype('f8'), g['F']; k, flat = keep(co, F); print('strands', len(k), 'kept', k.mean().round(3), 'flat', (flat >= .04).mean().round(3))
    c = cam.at(90); print({a: (np.round(b, 3).tolist() if hasattr(b, '__len__') and not isinstance(b, str) else b) for a, b in c.items()})
    W = world(co, F, .9); im = []
    for m in (np.ones(len(k), bool), k):
        I = Image.new('RGB', (900, 700), (70, 90, 110)); dr = ImageDraw.Draw(I); q = np.nonzero(m)[0][::8]
        o = np.array(c['loc']); t = np.array([-.2, .1, 1.55]); v = t - o; v /= np.linalg.norm(v); s = np.cross(v, [0, 0, 1]); s /= np.linalg.norm(s); u = np.cross(s, v)
        X = W[q] - o; z = X @ v; x = 450 + 1300 * (X @ s) / z; y = 350 - 1300 * (X @ u) / z
        for a, b in zip(x, y): dr.line(list(zip(a, b)), fill=(225, 215, 195))
        im.append(I)
    O = Image.new('RGB', (1800, 700)); O.paste(im[0], (0, 0)); O.paste(im[1], (900, 0)); O.save('work/ARCHER/zz_filt.png')
