"""paste.py OUTDIR tag R10:794 ... : new ember crop into the finished frame (soft edge), graded; before | after 1:1 x3 -> stills/ASM/ember2.png"""
import sys, os, re, subprocess, numpy as np, OpenEXR, cv2, glob
out, tag = sys.argv[1:3]; X = [x.split(":") for x in sys.argv[3:]]; os.makedirs(out, exist_ok=True); PY = os.path.abspath("venv/Scripts/python.exe")
AT = {}
for s in {x[0] for x in X}:
    for l in open(f"tmp/asm_ember_{s}.log", errors="ignore"):
        if l.startswith("AT "): q = l.split(); AT[s, int(q[1])] = float(q[2]), float(q[3])
def ch(F, n): return next(v for q in F.parts for k, v in q.channels.items() if k == "ViewLayer.Combined." + n)
R = []
for s, f in X:
    f = int(f); A = OpenEXR.File(f"render/frames/{s}/{f:04d}.exr", separate_channels=True); B = OpenEXR.File(f"work/ASM/ember/{s}_{f:04d}_{tag}.exr", separate_channels=True); cx, cy = AT[s, f]
    b = np.stack([ch(B, c).pixels for c in "RGB"], 2).astype(np.float32); h, w = b.shape[:2]; a = np.stack([ch(A, c).pixels for c in "RGB"], 2).astype(np.float32); best = None
    for dx in (-1, 0, 1):          # exact place of the crop: least difference on its rim
        for dy in (-1, 0, 1):
            x, y = int(cx - w / 2 + .5) + dx, int(cy - h / 2 + .5) + dy
            if x < 0 or y < 0 or x + w > 1920 or y + h > 1080: continue
            d = np.abs(a[y:y + h, x:x + w] - b); d[34:-34, 40:-40] = 0; d = np.median(np.r_[d[:30].ravel(), d[-30:].ravel()]); best = min(best or (9, 0, 0), (d, x, y))
    d, x, y = best; m = np.zeros((h, w), np.float32); m[14:-14, 14:-14] = 1; m = cv2.GaussianBlur(m, (0, 0), 5)[..., None]; m[[0, -1]] = 0; m[:, [0, -1]] = 0
    n = a.copy(); n[y:y + h, x:x + w] = a[y:y + h, x:x + w] * (1 - m) + b * m; print(s, f, "place", x, y, "rim diff", round(float(d), 5), "level", round(float(np.median(b)), 4), "peak", b.max(axis=(0, 1)))
    for i, c in enumerate("RGB"): v = ch(A, c); v.pixels = n[..., i].astype(v.pixels.dtype)
    A.write(f"{out}/{s}_{f:04d}.exr"); R.append((s, f, x, y, w, h))
G = lambda src, dst: subprocess.run([PY, "post/grade.py", "--shot", "FILM", "--frames", ",".join(str(r[1]) for r in R), "--in"] + src + ["--out"] + dst, stdout=subprocess.DEVNULL)
G([f"render/frames/{r[0]}/{r[1]:04d}.exr" for r in R], [f"{out}/{r[0]}_{r[1]:04d}_a.png" for r in R]); G([f"{out}/{r[0]}_{r[1]:04d}.exr" for r in R], [f"{out}/{r[0]}_{r[1]:04d}_b.png" for r in R]); I = []
for s, f, x, y, w, h in R:
    p = [cv2.resize(cv2.imread(f"{out}/{s}_{f:04d}_{k}.png")[y:y + h, x:x + w], None, fx=2, fy=2, interpolation=cv2.INTER_CUBIC) for k in "ab"]; cv2.putText(p[0], f"f{f} before | after", (6, 18), 0, .5, (255, 255, 255), 1); I.append(np.vstack(p))
cv2.imwrite("stills/ASM/ember2.png", np.hstack(I))
