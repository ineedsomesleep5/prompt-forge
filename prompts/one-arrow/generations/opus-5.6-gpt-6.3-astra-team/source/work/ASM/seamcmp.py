"""seamcmp.py R06:R07:554 R07:R08:625 ...  -> stills/ASM/seams_saved.png + numbers"""
import sys, numpy as np, cv2, OpenEXR
def rd(p):
    import os
    if not os.path.exists(p): q = os.path.basename(p)[:-4].split("_"); p = f"render/frames/{q[0]}/{q[1]}.exr"
    with OpenEXR.File(p, separate_channels=True) as e: c = {k: v.pixels for q in e.parts for k, v in q.channels.items() if "Combined" in k and k[-1] in "RGB"}
    i = np.stack([c[k] for k in sorted(c, key=lambda k: "BGR".index(k[-1]))], -1).astype("f4"); i = cv2.resize(i, (960, 540), interpolation=cv2.INTER_AREA) if i.shape[1] > 960 else i; return 255 * np.clip(i / (i + .25) * 1.2, 0, 1)
R = []
for x in sys.argv[1:]:
    a, b, f = x.split(":"); A, B = rd(f"work/ASM/seam/{a}_{int(f):04d}.exr"), rd(f"work/ASM/seam/{b}_{int(f):04d}.exr"); h, w = A.shape[:2]; z = lambda i: cv2.resize(i, (w // 16, h // 16), interpolation=cv2.INTER_AREA); d = np.abs(z(A) - z(B)).max(-1); j = np.unravel_index(d.argmax(), d.shape); print(f"{a}|{b} f{f}: mean {d.mean():.2f} worst {d.max():.1f} at x {j[1]/d.shape[1]:.2f} y {j[0]/d.shape[0]:.2f}  bias BGR", np.round((B - A).mean((0, 1)), 2))
    R.append(cv2.resize(np.hstack([A, B, np.clip(np.abs(cv2.blur(A, (9, 9)) - cv2.blur(B, (9, 9))) * 6, 0, 255)]), (1920, 360), interpolation=cv2.INTER_AREA))
cv2.imwrite("stills/ASM/seams_saved.png", np.vstack(R))
