import cv2, numpy as np, sys; sys.argv = ["x"]
exec(open("work/ASM/emb819.py").read().split("I = []")[0])
I = [cv2.resize(rd("R11", f)[640:820, 640:960], (960, 540), interpolation=cv2.INTER_CUBIC).clip(0, 255).astype(np.uint8) for f in (810, 822, 834, 844)]
cv2.imwrite("stills/ASM/star.png", np.vstack([np.hstack(I[:2]), np.hstack(I[2:])]))
