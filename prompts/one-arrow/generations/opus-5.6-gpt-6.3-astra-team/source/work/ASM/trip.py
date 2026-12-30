import cv2, numpy as np, OpenEXR
def rd(s, f):
    c = {k: v.pixels for q in OpenEXR.File(f"render/frames/{s}/{f:04d}.exr", separate_channels=True).parts for k, v in q.channels.items()}; a = np.stack([c["ViewLayer.Combined." + k] for k in "BGR"], 2).astype(np.float32); return np.clip(a / (a + .35) * 1.35, 0, 1) ** (1 / 2.2) * 255
for n, X in (("a", [("R04", 329), ("R02", 177)]), ("b", [("R10", 761), ("R02", 121)])):
    R = []
    for s, f in X:
        r = np.hstack([cv2.resize(rd(s, g), (960, 540), interpolation=cv2.INTER_AREA) for g in (f - 1, f, f + 1)]).astype(np.uint8).copy(); cv2.putText(r, f"{s} f{f-1} >{f} {f+1}", (8, 24), 0, .8, (0, 255, 255), 2); R.append(r)
    cv2.imwrite(f"stills/ASM/trip_{n}.png", np.vstack(R))
r = np.vstack([np.hstack([cv2.resize(rd(s, g), (960, 540), interpolation=cv2.INTER_AREA) for g in (481, 482, 483)]) for s in ("R05", "R06")]); cv2.imwrite("stills/ASM/trip_c.png", r.astype(np.uint8))
