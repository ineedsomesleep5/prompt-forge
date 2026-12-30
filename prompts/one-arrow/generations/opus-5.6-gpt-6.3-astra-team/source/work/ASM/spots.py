import cv2, numpy as np
R = []
for s, F in (("R11", (816, 817, 818, 819)), ("R05", (421, 422, 423, 424)), ("R05", (438, 439, 440, 441)), ("R04", (334, 335, 336, 337))):
    r = np.hstack([cv2.resize(cv2.imread(f"tmp/clip/{s}/F_{f:04d}.png"), (720, 405), interpolation=cv2.INTER_AREA) for f in F]); cv2.putText(r, f"{s} {F}", (8, 24), 0, .8, (0, 255, 255), 2); R.append(r)
cv2.imwrite("stills/ASM/spots.png", np.vstack(R))
