"""floor plan of what each floor point mirrors from the film camera -> test/mirror/plan.npz, plan.png"""
import os, sys, glob, numpy as np; os.environ["OPENCV_IO_ENABLE_OPENEXR"] = "1"; import cv2
D = "seats/DECAY/test/mirror/"; X0, X1, Y0, Y1 = -21, 42, -9.5, 9.5; S = 20; W, H = int((X1 - X0) * S), int((Y1 - Y0) * S); out = {}
for f in [int(a) for a in sys.argv[1:]]:
    m = cv2.imread(D + f"mir{f:04d}.exr", -1)[..., ::-1]; p = cv2.imread(D + f"pos{f:04d}.exr", -1)[..., ::-1] - 100
    ok = (np.abs(p[..., 2]) < .05) & (p[..., 0] < 41.5); i = ((p[..., 0][ok] - X0) * S).astype(int); j = ((p[..., 1][ok] - Y0) * S).astype(int); k = (i >= 0) & (i < W) & (j >= 0) & (j < H)
    a = np.zeros((H, W, 3)); n = np.zeros((H, W)); np.add.at(a, (j[k], i[k]), np.minimum(m[ok][k], 6)); np.add.at(n, (j[k], i[k]), 1)
    n2 = cv2.GaussianBlur(n, (0, 0), 1.6); a2 = cv2.GaussianBlur(a, (0, 0), 1.6); out[f"c{f}"] = (a2 / np.maximum(n2, 1e-3)[..., None]).astype(np.float32); out[f"n{f}"] = cv2.GaussianBlur((n > 0).astype(np.float32), (0, 0), 2)
    c = out[f"c{f}"]; L = c.mean(-1); v = out[f"n{f}"] > .05; print(f, "floor px", int(ok.sum()), "lum pct 10/50/90/99", np.percentile(L[v], [10, 50, 90, 99]).round(3))
    im = np.clip(c * 1.2, 0, 1) ** .4545; im[~v] = (.25, 0, .25); im = im[::-1][:, int((0 - X0) * S):]; cv2.imwrite(D + f"plan{f:04d}.png", (im[..., ::-1] * 255).astype(np.uint8))
np.savez_compressed(D + f"plan_{'_'.join(sys.argv[1:])}.npz", **out)
for f in sys.argv[1:]:
    m = cv2.imread(D + f"mir{int(f):04d}.exr", -1); cv2.imwrite(D + f"mir{int(f):04d}.png", (np.clip(m * 1.4, 0, 1) ** .4545 * 255).astype(np.uint8))
