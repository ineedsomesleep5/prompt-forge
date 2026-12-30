"""python work/LOOK/boil.py out.png dir f0 f1 : denoiser boil. Neighbour frames are motion-compensated (DIS flow), the rest is low-frequency flicker. Prints % of the local level, writes a heat map (white = 6 %)"""
import sys; sys.path.insert(0, "post"); import grade, cv2, numpy as np
out, d, a, b = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4]); F = [grade.read(f"{d}/F_{f:04d}.exr")[0] for f in range(a, b + 1)]
L = [np.log2(np.maximum(x.mean(-1), 0) + .01) for x in F]; g8 = [np.clip((l + 6.6) * 32, 0, 255).astype(np.uint8) for l in L]; h, w = L[0].shape; yy, xx = np.mgrid[:h, :w].astype(np.float32); D = cv2.DISOpticalFlow_create(1); E = []
for i in range(1, len(L) - 1):
    W = []
    for j in (i - 1, i + 1): f = D.calc(g8[i], g8[j], None); W.append(cv2.remap(L[j], xx + f[..., 0], yy + f[..., 1], cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE))
    r = L[i] - (W[0] + W[1]) / 2; r[np.abs(W[0] - W[1]) > .5] = 0; E.append(cv2.GaussianBlur(r, (0, 0), 3))
s = np.sqrt(np.mean(np.square(E), 0)) * .693; print("boil % median, p90, p99:", np.round(np.percentile(s * 100, (50, 90, 99)), 2)); cv2.imwrite(out, np.clip(s / .06 * 255, 0, 255).astype(np.uint8))
