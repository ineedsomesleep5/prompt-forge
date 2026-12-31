"""Fast CPU look at the motion through O1's camera: points and short lines, no Blender. python view.py out.png f1 f2 ..."""
import sys, math
import numpy as np, cv2
from table import *


def cam(f):
    z = cam.z; i = int(np.argmin(abs(z["frame"] - f))); return z["pos"][i], z["rot"][i], float(z["lens"][i])


cam.z = np.load(ROOT / "seats/o1/camera.npz")


def draw(P, size, col, C, R, lens, W=960, HH=540, bg=None, near=.05, L=None):
    """L (N,3): half vector of the long axis. True sizes; what is thinner than a pixel gets darker, not bigger."""
    im = np.zeros((HH, W, 3), np.float32) if bg is None else bg; f = lens / 36 * W

    def pr(X): q = (X - C) @ R; z = np.maximum(-q[:, 2], 1e-3); return W / 2 + f * q[:, 0] / z, HH / 2 - f * q[:, 1] / z, -q[:, 2]
    L = np.zeros_like(P) if L is None else L; u, v, z = pr(P); u1, v1, _ = pr(P - L); u2, v2, _ = pr(P + L); r = f * size / np.maximum(z, 1e-3); ok = (z > near) & (u > -80) & (u < W + 80) & (v > -80) & (v < HH + 80); o = np.flatnonzero(ok); o = o[np.argsort(-z[o])]
    for i in o:
        w = 2 * r[i]; c = (col[i] * float(np.clip(1.3 - z[i] / 11, .22, 1)) * min(1, w / 1.1 + .06)).tolist()
        cv2.line(im, (int(np.clip(u1[i], -3000, 3000) * 8), int(np.clip(v1[i], -3000, 3000) * 8)), (int(np.clip(u2[i], -3000, 3000) * 8), int(np.clip(v2[i], -3000, 3000) * 8)), c, max(1, int(round(min(w, 160)))), cv2.LINE_AA, 3)
    return im


def floor(C, R, lens, W=960, HH=540):
    im = np.zeros((HH, W, 3), np.float32); f = lens / 36 * W; yy, xx = np.mgrid[0:HH, 0:W]; d = np.stack([(xx - W / 2) / f, -(yy - HH / 2) / f, -np.ones_like(xx, float)], -1) @ R.T; t = -C[2] / np.where(abs(d[..., 2]) < 1e-6, 1e-6, d[..., 2]); hit = (t > 0) & (t < 40); p = C + d * t[..., None]
    g = ((np.floor(p[..., 0]) + np.floor(p[..., 1])) % 2) * .03 + .05; im[hit] = g[hit][:, None]; return im


def lv(q, half): k = half.argmax(1); a = np.eye(3)[k]; e = np.sort(half, 1); return qrot(q, a) * np.maximum(e[:, 2] - e[:, 1], 0)[:, None]


if __name__ == "__main__":
    import motion; T = motion.T; MO = 'metal' in sys.argv; fs = [float(a) for a in sys.argv[2:] if a != 'metal']; ims = []
    cols = np.where(np.array([str(c).startswith('crystal') for c in T['cls']])[:, None], [1., .95, .85], np.where((T["cls"] == "lamp_glow")[:, None], [.35, .8, 1.], [.1, .45, .8])).astype(np.float32); sz = np.sort(T["half"], 1)[:, 1]
    for f in fs:
        p, q, s = motion.state(fc.phys(f)); C, R, l = cam(f); m = (s > 0) & ((not MO) | (T['cls'] == 'brass')); im = draw(p[m], sz[m], cols[m], C, R, l, bg=floor(C, R, l), L=lv(q, T['half'])[m])
        if not MO and motion.has_burst() :
            r = motion.shards(fc.phys(f))
            if 1: p, q, s, h = r; m = s > 0; HF = motion.shard_info()['half'] * (s / np.maximum(motion.shard_info()['scale'], 1e-9))[:, None]; im = draw(p[m], h[m], np.full((m.sum(), 3), [1., 1., 1.], np.float32), C, R, l, bg=im, L=lv(q, HF)[m])
        im = np.ascontiguousarray(np.clip(np.maximum(im, 0) ** .7 * 255, 0, 255).astype(np.uint8)); cv2.putText(im, str(int(f)), (8, 22), 0, .6, (255, 255, 255), 1); ims.append(im)
    cv2.imwrite(sys.argv[1].replace('.png', '_160.png'), cv2.resize(np.hstack([cv2.resize(i, (160, 90), interpolation=cv2.INTER_AREA) for i in ims]), None, fx=3, fy=3, interpolation=cv2.INTER_NEAREST)); n = len(ims); c = 1 if n == 1 else 2 if n <= 4 else 3; h = math.ceil(n / c); ims += [np.zeros_like(ims[0])] * (h * c - n); out = np.vstack([np.hstack(ims[i * c:i * c + c]) for i in range(h)]); cv2.imwrite(sys.argv[1], out)
