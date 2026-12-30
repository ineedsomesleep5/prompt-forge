"""pulse.py f0 f1 [out.png] : one-frame pulses in frames/final (a spot brighter or darker than BOTH neighbours), CPU only, 1/3 size, small motion allowed"""
import os, sys; import cv2, numpy as np; cv2.setNumThreads(2)
D = "{{FOLDER}}/frames/final/"; a, b = int(sys.argv[1]), int(sys.argv[2]); G = {}
for f in range(a, b + 1):
    p = D + f"f{f:04d}.png"
    if os.path.exists(p): G[f] = cv2.GaussianBlur(cv2.resize(cv2.imread(p, 0), (640, 360), interpolation=cv2.INTER_AREA).astype(np.float32), (0, 0), 1.5)
k = np.ones((9, 9)); R = []
for f in range(a + 1, b):
    if not all(x in G for x in (f - 1, f, f + 1)): continue
    p, c, n = G[f - 1], G[f], G[f + 1]; up = c - np.maximum(cv2.dilate(p, k), cv2.dilate(n, k)); dn = np.minimum(cv2.erode(p, k), cv2.erode(n, k)) - c
    for s, m in (("+", up), ("-", dn)): y, x = np.unravel_index(int(m.argmax()), m.shape); R.append((float(m.max()), s, f, x * 3, y * 3, int((m > 6).sum()) * 9))
R.sort(reverse=True); print("frames", len(G), "tested", len(R) // 2, "median of the largest pulse per frame %.1f" % np.median([r[0] for r in R]))
for r in R[:14]: print("%s%.0f f%04d at x%d y%d, area %d px" % (r[1], r[0], *r[2:]))
