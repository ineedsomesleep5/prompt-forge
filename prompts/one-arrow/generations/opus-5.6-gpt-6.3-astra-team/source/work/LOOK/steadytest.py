import sys, time; sys.path.insert(0, "post"); import grade, steady, cv2, numpy as np
d, a, b, out = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), sys.argv[4]; tol = float(sys.argv[5]) if len(sys.argv) > 5 else .16
F = [np.minimum(grade.read(f"{d}/F_{f:04d}.exr")[0], 60) for f in range(a, b + 1)]; t = time.time(); P = [steady.prep(x) for x in F]
R = [steady.steady(P[i], [P[j] for j in (i-2, i-1, i+1, i+2) if 0 <= j < len(P)], tol=tol) for i in range(len(P))]; print(f"{(time.time()-t)/len(F):.2f} s per frame")
def boil(F):
    L = [np.log2(np.maximum(x.mean(-1), 0) + .01) for x in F]; E = []
    for i in range(1, len(L) - 1):
        W = [cv2.remap(L[j], M[i][n][0], M[i][n][1], cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE) for n, j in enumerate((i-1, i+1))]; r = L[i] - (W[0] + W[1]) / 2; r[np.abs(W[0] - W[1]) > .5] = 0; E.append(cv2.GaussianBlur(r, (0, 0), 3))
    return np.sqrt(np.mean(np.square(E), 0)) * 69.3
h, w = F[0].shape[:2]; yy, xx = np.mgrid[:h, :w].astype(np.float32); M = {}
for i in range(1, len(F) - 1):
    M[i] = []
    for j in (i-1, i+1): f = cv2.resize(steady.flow(P[i][1], P[j][1]), (w, h)) * 2; M[i].append((xx + f[..., 0], yy + f[..., 1]))
for n, X in (("before", F), ("after", R)):
    s = boil(X); sh = np.mean([np.abs(cv2.Laplacian(np.log2(x.mean(-1) + .01), cv2.CV_32F)).mean() for x in X[1:-1]]); print(n, "boil % p50/p90/p99", np.round(np.percentile(s, (50, 90, 99)), 2), "sharpness", round(float(sh), 4)); cv2.imwrite(f"tmp/LOOK/_{n}.png", np.clip(s / 6 * 255, 0, 255).astype(np.uint8))
i = len(F) // 2; f = a + i; m = grade.read(f"{d}/F_{f:04d}.exr")[1]; A, B = grade.grade(F[i], m, f, {"grain": 0}), grade.grade(R[i], m, f, {"grain": 0})
D = np.clip(np.abs(A.astype(int) - B.astype(int)) * 8, 0, 255).astype(np.uint8); H = np.hstack([cv2.cvtColor(cv2.imread(f"tmp/LOOK/_{n}.png"), cv2.COLOR_BGR2RGB) for n in ("before", "after")]); o = np.vstack([np.hstack([A, B]), np.hstack([D, cv2.resize(H, (w * 2, h))[:, :w]])]); cv2.imwrite(out, o)
