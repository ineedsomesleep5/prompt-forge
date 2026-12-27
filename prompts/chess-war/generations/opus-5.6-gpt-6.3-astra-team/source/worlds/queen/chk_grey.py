"""grey strip: jumps between neighbours + contact sheets tests/grey0.png, grey1.png"""
import cv2, numpy as np
F = list(range(1201, 1501, 2)); I = [cv2.imread("grey/f_%d.png" % f) for f in F]; g = [cv2.GaussianBlur(cv2.resize(i, (108, 135), interpolation=cv2.INTER_AREA), (0, 0), 2).astype(np.float32) for i in I]
d = np.array([np.abs(a-b).mean() for a, b in zip(g[1:], g[:-1])]); med = np.array([np.median(d[max(0, i-4):i+5]) for i in range(len(d))]); r = d/(med+.3)
print("jumps (frame, difference, times its neighbours):", [(F[i+1], round(float(d[i]), 1), round(float(r[i]), 1)) for i in np.argsort(-r)[:10]]); print("smallest motion:", [(F[i+1], round(float(d[i]), 1)) for i in np.argsort(d)[:6]])
for n, (a, b) in enumerate(((0, 75), (75, 150))):
    S = [cv2.resize(i, (180, 225), interpolation=cv2.INTER_AREA) for i in I[a:b]]
    for q, s in enumerate(S): cv2.putText(s, str(F[a+q]), (3, 220), 0, .42, (255, 255, 255), 1)
    cv2.imwrite("tests/grey%d.png" % n, np.vstack([np.hstack(S[k:k+15]) for k in range(0, 75, 15)]))
