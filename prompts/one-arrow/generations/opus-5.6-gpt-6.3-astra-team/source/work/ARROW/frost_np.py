"""quick look at the frost burst without a render: every grain as a soft dot over motion blur (numpy only)"""
import sys, time; sys.path.insert(0, 'core')
from unittest.mock import MagicMock
import numpy as np; import importlib.machinery as im
for n in ('bpy', 'mathutils', 'bmesh'):
    try: __import__(n)
    except ImportError: m = MagicMock(); m.__spec__ = im.ModuleSpec(n, None); sys.modules[n] = m
import cam, path, arrow_fx as X
from PIL import Image
cap = []; X.ice = lambda: None; X.grains = lambda name, c, v, t0, k, life, sz, glit, *a: cap.append((name, c, v, t0, k, life, sz, glit)); S = MagicMock(); t = time.time(); X.frost_burst(S); print('calc %.1f s' % (time.time() - t))
W, H = 1152, 648; tiles = []
for f in ([int(q) for q in sys.argv[1].split(",")] if len(sys.argv) > 1 else (101, 104, 110, 118, 130, 150)):
    im_ = np.zeros((H, W)); info = []
    for name, c, v, t0, k, life, sz, glit in cap:
        n = 0
        for sub in np.linspace(-.25, .25, 7):
            T = path.ta(f + sub); t_ = np.maximum(T - t0, 0); e = (1 - np.exp(-k * t_)) / k; al = np.minimum(t_ / 2e-5, 1) * np.maximum(1 - t_ / life, 0); P = c + v * e[:, None]; live = al > 0
            pr = [cam.project(tuple(p), f + sub) for p in P[live]]; q = np.array([(a[0], a[1], a[2] if len(a) > 2 else 1) for a in pr if a is not None]) if len(pr) else np.zeros((0, 3))
            if not len(q): continue
            r = sz[live][:len(q)] * al[live][:len(q)] ** .5; x = (q[:, 0] * W).astype(int); y = (q[:, 1] * H).astype(int); d = q[:, 2]; ok = (x >= 0) & (x < W) & (y >= 0) & (y < H) & (d > .05)
            px = r / d * 1.2 * W; np.add.at(im_, (y[ok], x[ok]), np.minimum(3.14 * px[ok] ** 2, 9) / 7); n = ok.sum(); s_ = px[ok]
        info.append(f'{name[7:]}: {n} in picture, radius px {np.percentile(s_, [10, 50, 99]).round(2) if n else ""}')
    print(f, ' | '.join(info), 'coverage max %.2f mean over lit %.3f' % (im_.max(), im_[im_ > 0].mean() if im_.any() else 0)); tiles.append(np.clip(im_ * .9, 0, 1) ** .45)
g = np.concatenate([np.concatenate(tiles[i:i + 2], 1) for i in (0, 2, 4)], 0); Image.fromarray((g * 255).astype('u1')).save('stills/ARROW/frost_np.png')
