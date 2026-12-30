"""setin.py : all ember crops (tag fin) into render/frames/<sec>/####.exr. The untouched frame is kept in render/frames_safe/<sec>/ and is always the source, so it can run again."""
import os, shutil, numpy as np, OpenEXR, cv2, glob, re, sys
AT = {}
for s in ("R10", "R11"):
    for l in open(f"tmp/asm_ember_{s}.log", errors="ignore"):
        if l.startswith("AT "): q = l.split(); AT[s, int(q[1])] = float(q[2]), float(q[3])
def ch(F, n): return next(v for q in F.parts for k, v in q.channels.items() if k == "ViewLayer.Combined." + n)
for s in ("R10", "R11"):
    os.makedirs(f"render/frames_safe/{s}", exist_ok=True)
    for p in glob.glob(f"render/frames/{s}/[0-9]*.exr"):
        g = f"render/frames_safe/{s}/{os.path.basename(p)}"
        if not os.path.exists(g): os.link(p, g)
for (s, f), (cx, cy) in sorted(AT.items()):
    c = f"work/ASM/ember/{s}_{f:04d}_fin.exr"; src = f"render/frames_safe/{s}/{f:04d}.exr"; dst = f"render/frames/{s}/{f:04d}.exr"
    if not os.path.exists(c) or not os.path.exists(src): print("skip", s, f); continue
    A = OpenEXR.File(src, separate_channels=True); B = OpenEXR.File(c, separate_channels=True); b = np.stack([ch(B, k).pixels for k in "RGB"], 2).astype(np.float32); h, w = b.shape[:2]; a = np.stack([ch(A, k).pixels for k in "RGB"], 2).astype(np.float32)
    x0, y0 = max(cx - 90, 0), max(cy - 68, 0); best = None
    for dx in (-1, 0, 1):
        for dy in (-1, 0, 1):
            x, y = int(x0 + .5) + dx, int(y0 + .5) + dy
            if x < 0 or y < 0 or x + w > 1920 or y + h > 1080: continue
            d = np.abs(a[y:y + h, x:x + w] - b); d = float(np.median(np.r_[d[:25].ravel(), d[-25:].ravel()])); best = min(best or (9, 0, 0), (d, x, y))
    d, x, y = best; m = np.zeros((h, w), np.float32); m[14 if y else 0:h - 14, 14 if x else 0:w - 14] = 1; m = cv2.GaussianBlur(m, (0, 0), 5); m[-1] = 0; m[:, -1] = 0
    if y: m[0] = 0
    if x: m[:, 0] = 0
    m = m[..., None]; n = a.copy(); n[y:y + h, x:x + w] = a[y:y + h, x:x + w] * (1 - m) + b * m
    for i, k in enumerate("RGB"): v = ch(A, k); v.pixels = n[..., i].astype(v.pixels.dtype)
    t = f"render/frames/{s}/_tmp_e{f:04d}.exr"; A.write(t); os.replace(t, dst); print(s, f, "at", x, y, w, h, "rim", round(d, 5), "bad" if d > .004 else "", flush=True)
