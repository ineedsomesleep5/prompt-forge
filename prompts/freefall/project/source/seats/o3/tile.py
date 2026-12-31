"""python tile.py out.png a.png b.png ... : two columns with names"""
import sys, os, cv2, numpy as np
ims = []
for p in sys.argv[2:]:
    i = cv2.imread(p); i = np.zeros((540, 960, 3), np.uint8) if i is None else i; cv2.putText(i, os.path.basename(p)[:-4], (10, 28), 0, .8, (255, 255, 255), 2); ims.append(i)
if len(ims) % 2: ims.append(np.zeros_like(ims[0]))
cv2.imwrite(sys.argv[1], np.vstack([np.hstack(ims[i:i + 2]) for i in range(0, len(ims), 2)]))
