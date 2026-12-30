"""contact sheet of frames from a folder: cs.py out.jpg dir cols f1 f2 .."""
import sys, cv2, numpy as np
o, d, c = sys.argv[1], sys.argv[2], int(sys.argv[3]); im = []
for f in sys.argv[4:]:
    i = cv2.imread(f"{d}/F_{int(f):04d}.png")
    if i is None: print("missing", f); continue
    cv2.putText(i, f, (8, 22), 0, .6, (255, 255, 255), 1); im.append(i)
while len(im) % c: im.append(im[0] * 0)
cv2.imwrite(o, np.vstack([np.hstack(im[k:k + c]) for k in range(0, len(im), c)]), [1, 93])
