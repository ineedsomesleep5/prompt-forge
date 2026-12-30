"""join_tint.py <n> : slow colour/level step at a join, 8 x 5 blocks, step at the join minus the mean step of its neighbours (BGR -> R,G,B)"""
import cv2, numpy as np, sys
n = int(sys.argv[1]); D = cv2.DISOpticalFlow_create(1); I = {f: cv2.resize(cv2.imread(f"frames/final/f{f:04d}.png"), (960, 540), interpolation=cv2.INTER_AREA) for f in range(n - 3, n + 3)}
def step(a, b):
    fl = D.calc(cv2.cvtColor(I[a], 6), cv2.cvtColor(I[b], 6), None); y, x = np.mgrid[0:540, 0:960].astype(np.float32); w = cv2.remap(I[b], x + fl[..., 0], y + fl[..., 1], cv2.INTER_LINEAR, borderValue=(0, 0, 0)).astype(float); ok = (w.sum(2) > 0)[..., None]; d = (w - I[a]) * ok
    return np.array([[d[r * 108:r * 108 + 108, c * 120:c * 120 + 120].mean((0, 1))[::-1] for c in range(8)] for r in range(5)])
S = {b: step(b - 1, b) for b in range(n - 2, n + 3)}; base = np.mean([S[b] for b in S if b != n], 0); J = S[n] - base
print("steps mean", {b: S[b].mean((0, 1)).round(2).tolist() for b in S}); print("join minus neighbours, luminance per block:"); print((J @ [.3, .59, .11]).round(1)); k = np.abs(J).max(2); r, c = np.unravel_index(k.argmax(), k.shape); print("largest block x", c * 240, "y", r * 216, "RGB", J[r, c].round(1))
