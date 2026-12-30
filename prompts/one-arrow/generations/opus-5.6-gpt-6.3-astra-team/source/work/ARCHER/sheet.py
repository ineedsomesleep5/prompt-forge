import sys, cv2, numpy as np
o = sys.argv[1]; n = int(sys.argv[2]); I = [cv2.imread(f) for f in sys.argv[3:]]; h, w = I[0].shape[:2]; I = [cv2.resize(i, (w, h)) for i in I]
while len(I) % n: I.append(np.zeros_like(I[0]))
cv2.imwrite(o, np.vstack([np.hstack(I[i:i + n]) for i in range(0, len(I), n)]), [cv2.IMWRITE_JPEG_QUALITY, 88])
