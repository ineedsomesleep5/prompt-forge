"""python work/LOOK/tolsweep.py dir f0 f1 tol,tol.. [radius] : flicker (fine 1 px and soft 3 px) and sharpness for several steady tolerances, no pictures"""
import sys; sys.path.insert(0, "post"); import grade, steady, cv2, numpy as np
d, a, b = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]); T = [float(x) for x in sys.argv[4].split(",")]; R = int(sys.argv[5]) if len(sys.argv) > 5 else 2
F = [np.minimum(grade.read(f"{d}/F_{f:04d}.exr")[0], 60) for f in range(a, b + 1)]; P = [steady.prep(x) for x in F]; h, w = F[0].shape[:2]; yy, xx = np.mgrid[:h, :w].astype(np.float32); M = {}
I = range(R, len(F) - R)
for i in I:
    for j in (i - 1, i + 1): f = cv2.resize(steady.flow(P[i][1], P[j][1]), (w, h)) * 2; M[i, j] = (xx + f[..., 0], yy + f[..., 1])
def stat(X, name):
    L = {i: np.log2(np.maximum(X[i].mean(-1), 0) + .01) for i in X}; E1, E3 = [], []
    for i in I:
        if i - 1 not in L or i + 1 not in L: continue
        W = [cv2.remap(L[j], *M[i, j], cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE) for j in (i - 1, i + 1)]; r = L[i] - (W[0] + W[1]) / 2; r[np.abs(W[0] - W[1]) > .5] = 0; E1.append(r); E3.append(cv2.GaussianBlur(r, (0, 0), 3))
    q = lambda E: np.round(np.percentile(np.sqrt(np.mean(np.square(E), 0)) * 69.3, (50, 90)), 2)
    print(f"{a}-{b} {name:9s} fine", q(E1), "soft", q(E3), "sharp", round(float(np.mean([np.abs(cv2.Laplacian(L[i], cv2.CV_32F)).mean() for i in I])), 4), flush=True)
stat(dict(enumerate(F)), "raw")
for t in T: stat({i: steady.steady(P[i], [P[j] for j in range(i - R, i + R + 1) if j != i and 0 <= j < len(P)], tol=t) for i in range(len(F))}, f"tol {t}")
