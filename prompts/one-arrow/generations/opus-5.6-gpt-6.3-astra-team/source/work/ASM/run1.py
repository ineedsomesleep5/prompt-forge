"""run1.py R07 585 x0 y0 [w h n] : n consecutive graded frames, same 1:1 crop (denoiser wobble)"""
import sys, cv2, numpy as np; s, f, x, y = sys.argv[1], *map(int, sys.argv[2:5]); w, h, n = (list(map(int, sys.argv[5:8])) + [480, 360, 8][len(sys.argv[5:8]):]); I = []
for k in range(n): i = cv2.imread(f"tmp/clip/{s}/F_{f+k:04d}.png")[y:y+h, x:x+w].copy(); cv2.putText(i, str(f + k), (6, 18), 0, .55, (255, 255, 255), 1); I.append(i)
c = 4; cv2.imwrite("stills/ASM/run1.png", np.vstack([np.hstack(I[k:k + c]) for k in range(0, n, c)]))
