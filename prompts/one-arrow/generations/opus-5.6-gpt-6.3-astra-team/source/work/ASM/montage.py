"""python work/ASM/montage.py out.png cols a.png b.png ...   contact sheet with the file name's frame number"""
import sys, cv2, numpy as np, os
o, c, fs = sys.argv[1], int(sys.argv[2]), sys.argv[3:]; W = int(os.environ.get("TW", 640)); R = []
for f in fs:
    i = cv2.imread(f)
    if i is None: continue
    i = cv2.resize(i, (W, round(W * i.shape[0] / i.shape[1])), interpolation=cv2.INTER_AREA); t = os.path.splitext(os.path.basename(f))[0][-8:]; cv2.putText(i, t, (8, 20), 0, .55, (0, 0, 0), 3); cv2.putText(i, t, (8, 20), 0, .55, (255, 255, 255), 1); R.append(i)
while len(R) % c: R.append(np.zeros_like(R[0]))
cv2.imwrite(o, np.vstack([np.hstack(R[k:k + c]) for k in range(0, len(R), c)]))
