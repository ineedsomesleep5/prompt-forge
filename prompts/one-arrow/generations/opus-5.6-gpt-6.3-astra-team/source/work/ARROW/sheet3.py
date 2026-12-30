"""python work/ARROW/sheet3.py out cols a.png b.png ..  (contact sheet, name in the corner)"""
import sys, cv2, numpy as np, os
o, n, F = sys.argv[1], int(sys.argv[2]), sys.argv[3:]; I = []
for f in F: i = cv2.imread(f); cv2.putText(i, os.path.basename(f)[-8:-4], (8, 30), 0, .9, (0, 255, 255), 2); I.append(i)
while len(I) % n: I.append(I[0] * 0)
g = np.vstack([np.hstack(I[k:k + n]) for k in range(0, len(I), n)]); s = min(1, 2000 / g.shape[1]); cv2.imwrite(o, cv2.resize(g, None, fx=s, fy=s, interpolation=cv2.INTER_AREA) if s < 1 else g); print(g.shape)
