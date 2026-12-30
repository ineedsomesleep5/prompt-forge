import cv2, numpy as np, glob, sys
P = [cv2.imread(glob.glob(f"tmp/clip/R04/**/F_{f:04d}.png", recursive=True)[0]) for f in (396, 402, 408, 413)]
cv2.imwrite("stills/ASM/r04_hands.png", np.vstack([np.hstack([p[440:1080, 1160:1920] for p in P[i:i+2]]) for i in (0, 2)])); print(P[0].shape)
