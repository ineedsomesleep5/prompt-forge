"""hill shade of the near ground: hill.py x0 x1 out.jpg"""
import sys, numpy as np, cv2, scipy.ndimage as ni
a, b, out = float(sys.argv[1]), float(sys.argv[2]), sys.argv[3]
d = np.load("tmp/WORLD/near.npz"); r = float(d["r"]); x0 = float(d["x0"]); y0 = float(d["y0"]); print(d["z"].shape, r, x0, y0)
Z = d["z"]; ax = 0 if Z.shape[0] > Z.shape[1] else 1; Z = Z if ax == 0 else Z.T       # [x, y]
k = 1; z = Z[int((a - x0) / r):int((b - x0) / r):k, ::k].astype(np.float32); z = ni.gaussian_filter(z, 1.)
gx, gy = np.gradient(z, r * k); n = np.stack([-gx, -gy, np.ones_like(gx)], -1); n /= np.linalg.norm(n, axis=-1, keepdims=True)
L = np.array([.75, -.35, .32]); L /= np.linalg.norm(L); s = np.clip(n @ L, 0, 1); im = (np.clip(s * 1.5, 0, 1) * 255).astype(np.uint8)
im = np.flipud(im.T); f = 1500 / im.shape[1]; cv2.imwrite(out, cv2.resize(im, None, fx=f, fy=f, interpolation=cv2.INTER_AREA), [1, 88])
