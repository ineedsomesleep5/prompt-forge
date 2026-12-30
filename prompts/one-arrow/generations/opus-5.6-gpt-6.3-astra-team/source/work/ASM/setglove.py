"""setglove.py [--write]   glove crops (tag fin) over the untouched R01 frames; without --write into tmp/glove/ only (before/after picture), with --write as NEW files into render/frames/R01 (originals: render/frames_safe/R01)"""
import os, sys, glob, numpy as np, OpenEXR, cv2, subprocess
W = "--write" in sys.argv; S = "R01"; os.makedirs(f"render/frames_safe/{S}", exist_ok=True); os.makedirs("tmp/glove", exist_ok=True); PY = os.path.abspath("venv/Scripts/python.exe")
for p in glob.glob(f"render/frames/{S}/[0-9]*.exr"):
    g = f"render/frames_safe/{S}/{os.path.basename(p)}"
    if not os.path.exists(g): os.link(p, g)
def ch(F, n): return next(v for q in F.parts for k, v in q.channels.items() if k == "ViewLayer.Combined." + n)
def edge(n, lo, hi, m=36):
    """1 inside, soft to 0 at a cut that is not the picture's own border"""
    e = np.ones(n, np.float32); r = np.arange(n) + .5; s = lambda u: np.clip(u, 0, 1) ** 2 * (3 - 2 * np.clip(u, 0, 1))
    if lo: e *= s(r / m)
    if hi: e *= s((n - r) / m)
    return e
B = {}
for l in open("tmp/asm_glove2.log", errors="ignore"):
    if l.startswith("BOX "): q = [int(v) for v in l.split()[1:]]; B[q[0]] = q[1:]
done = []
for f, (x, y, w, h) in sorted(B.items()):
    c = f"work/ASM/glove/{S}_{f:04d}_fin.exr"; src = f"render/frames_safe/{S}/{f:04d}.exr"
    if not os.path.exists(c): continue
    A = OpenEXR.File(src, separate_channels=True); C = OpenEXR.File(c, separate_channels=True); b = np.stack([ch(C, k).pixels for k in "RGB"], 2).astype(np.float32); a = np.stack([ch(A, k).pixels for k in "RGB"], 2).astype(np.float32); hh, ww = b.shape[:2]; best = None
    for dx in (-1, 0, 1):
        for dy in (-1, 0, 1):
            X, Y = x + dx, y + dy
            if X < 0 or Y < 0 or X + ww > 1920 or Y + hh > 1080: continue
            d = np.abs(a[Y:Y + hh, X:X + ww] - b); d = float(np.median(np.r_[d[:30].ravel(), d[:, -30:].ravel()])); best = min(best or (9, 0, 0), (d, X, Y))
    d, X, Y = best; m = edge(hh, Y > 0, Y + hh < 1080)[:, None] * edge(ww, X > 0, X + ww < 1920)[None]; m = m[..., None]; n = a.copy(); n[Y:Y + hh, X:X + ww] = a[Y:Y + hh, X:X + ww] * (1 - m) + b * m
    for i, k in enumerate("RGB"): v = ch(A, k); v.pixels = n[..., i].astype(v.pixels.dtype)
    dst = f"render/frames/{S}/{f:04d}.exr" if W else f"tmp/glove/n_{f:04d}.exr"; t = (f"render/frames/{S}/_tmp_g{f:04d}.exr" if W else dst + ".tmp"); A.write(t); os.replace(t, dst); done.append(f); print(f, "box asked", (x, y, w, h), "placed", X, Y, ww, hh, "rim", round(d, 5), flush=True)
if not W:
    F = [f for f in (99, 103, 107, 111, 115) if f in done]; ins = [f"render/frames_safe/{S}/{f:04d}.exr" for f in F] + [f"tmp/glove/n_{f:04d}.exr" for f in F]; outs = [f"tmp/glove/{k}_{f}.png" for k in "ab" for f in F]
    subprocess.run([PY, "post/grade.py", "--shot", "FILM", "--frames", ",".join(map(str, F + F)), "--in"] + ins + ["--out"] + outs, stdout=subprocess.DEVNULL); R = []
    for f in F:
        x, y, w, h = B[f]; x0 = max(0, min(x + w // 3, 1920 - 760)) if x > 0 else 0; y0 = 480; r = [cv2.imread(f"tmp/glove/{k}_{f}.png")[y0:y0 + 480, x0:x0 + 760].copy() for k in "ab"]; cv2.putText(r[0], f"f{f} before | after", (8, 24), 0, .7, (255, 255, 255), 2); R.append(np.hstack(r))
    if R: cv2.imwrite("stills/ASM/glove_before_after.png", np.vstack(R)); print("stills/ASM/glove_before_after.png")
