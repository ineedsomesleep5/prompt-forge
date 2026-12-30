import sys, numpy as np, OpenEXR, cv2
def rd(s, f):
    c = {k: v.pixels for q in OpenEXR.File(f"render/frames/{s}/{f:04d}.exr", separate_channels=True).parts for k, v in q.channels.items()}; a = np.stack([c["ViewLayer.Combined." + k] for k in "BGR"], 2).astype(np.float32); return np.clip(a / (a + .35) * 1.35, 0, 1) ** (1 / 2.2) * 255
if __name__ != "__main__": raise SystemExit
R = []
for s in ("R04", "R05"):
    P = [rd(s, f)[620:1080, 560:1400] for f in (408, 409, 410)]; print(s, [p[60:, 100:700].mean((0, 1)).round(1) for p in P])
    r = np.hstack(P).astype(np.uint8).copy(); cv2.putText(r, s + " f408 409 410", (8, 24), 0, .8, (0, 255, 255), 2); R.append(r)
cv2.imwrite("stills/ASM/g409.png", np.vstack(R))
