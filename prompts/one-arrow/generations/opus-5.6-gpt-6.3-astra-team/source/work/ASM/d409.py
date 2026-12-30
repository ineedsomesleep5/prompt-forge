import sys; sys.path.insert(0, "work/ASM"); import numpy as np, OpenEXR, cv2
def rd(s, f):
    c = {k: v.pixels for q in OpenEXR.File(f"render/frames/{s}/{f:04d}.exr", separate_channels=True).parts for k, v in q.channels.items()}; a = np.stack([c["ViewLayer.Combined." + k] for k in "BGR"], 2).astype(np.float32); return np.clip(a / (a + .35) * 1.35, 0, 1) ** (1 / 2.2) * 255
O = []
for f in (408, 409):
    d = rd("R04", f) - rd("R05", f); O.append(cv2.resize(np.clip(128 + 4 * cv2.GaussianBlur(d, (0, 0), 6), 0, 255).astype(np.uint8), (960, 540), interpolation=cv2.INTER_AREA))
cv2.imwrite("stills/ASM/d409.png", np.vstack(O))
