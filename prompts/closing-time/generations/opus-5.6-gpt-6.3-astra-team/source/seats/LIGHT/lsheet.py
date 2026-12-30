"""lsheet.py outdir_name out.jpg cols frames... : contact sheet of lock proofs with measured means"""
import sys, cv2, numpy as np, os
d, o, c = sys.argv[1], sys.argv[2], int(sys.argv[3]); R = []
for f in map(int, sys.argv[4].split(",")):
    p = f"board/lock/{d}/f{f:04d}.png"
    if not os.path.exists(p): print("missing", f); continue
    a = cv2.imread(p); g = cv2.cvtColor(a, cv2.COLOR_BGR2GRAY); print(f, "mean %.0f p50 %.0f p95 %.0f p99 %.0f" % (g.mean(), *np.percentile(g, (50, 95, 99)))); a = cv2.resize(a, (1920 // c, 1080 // c), interpolation=cv2.INTER_AREA); cv2.putText(a, str(f), (6, 22), 0, .6, (0, 255, 255), 2); R.append(a)
while len(R) % c: R.append(np.zeros_like(R[0]))
cv2.imwrite(o, np.vstack([np.hstack(R[i:i + c]) for i in range(0, len(R), c)]), [1, 92])
