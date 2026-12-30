import sys, numpy as np, OpenEXR, cv2, os
def rd(s, f):
    c = {k: v.pixels for q in OpenEXR.File(f"render/frames/{s}/{f:04d}.exr", separate_channels=True).parts for k, v in q.channels.items()}; a = np.stack([c["ViewLayer.Combined." + k] for k in "BGR"], 2).astype(np.float32); return np.clip(a / (a + .35) * 1.35, 0, 1) ** (1 / 2.2) * 255
R = []
for s, t, f, x, y in [("R04","R05",409,919,498),("R05","R06",481,1152,945),("R05","R06",482,1680,453),("R05","R06",484,1680,546),("R05","R06",485,575,540),("R05","R06",486,410,564)]:
    a, b = rd(s, f), rd(t, f); w, h = 480, 270; x0 = min(max(x - w//2, 0), 1920 - w); y0 = min(max(y - h//2, 0), 1080 - h)
    A, B = a[y0:y0+h, x0:x0+w], b[y0:y0+h, x0:x0+w]; D = np.clip(np.abs(A - B) * 3, 0, 255); r = np.hstack([A, B, D]).astype(np.uint8).copy()
    cv2.putText(r, f"{s}|{t} f{f}", (6, 18), 0, .5, (0, 255, 255), 1); R.append(r)
cv2.imwrite("stills/ASM/seamcrop2.png", np.vstack(R))
