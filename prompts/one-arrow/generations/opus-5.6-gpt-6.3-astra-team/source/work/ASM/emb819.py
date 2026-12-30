import cv2, numpy as np, OpenEXR
def rd(s, f):
    c = {k: v.pixels for q in OpenEXR.File(f"render/frames/{s}/{f:04d}.exr", separate_channels=True).parts for k, v in q.channels.items() if "Combined" in k}; a = np.stack([c["ViewLayer.Combined." + k] for k in "BGR"], 2).astype(np.float32); return np.clip(a / (a + .35) * 1.35, 0, 1) ** (1 / 2.2) * 255
I = []
for f in range(815, 827):
    i = cv2.resize(rd("R11", f)[500:1080, 0:960], (640, 387), interpolation=cv2.INTER_AREA).astype(np.uint8).copy(); cv2.putText(i, str(f), (8, 24), 0, .8, (0, 255, 255), 2); I.append(i)
cv2.imwrite("stills/ASM/emb819.png", np.vstack([np.hstack(I[k:k + 4]) for k in (0, 4, 8)]))
