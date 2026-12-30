"""strip.py R07 [every=24] [--dir render/frames/R07] [--out x.png]: finished farm frames for the eye (ASM). Per frame one row: whole picture + three 1:1 crops (sharpest spot, darkest busy spot = where the denoiser smears snow, brightest spot = fireflies). Graded."""
import sys, os, re, glob, subprocess, json, numpy as np, cv2
s = sys.argv[1]; st = int(sys.argv[2]) if len(sys.argv) > 2 and sys.argv[2].isdigit() else 24; g = lambda k, d: sys.argv[sys.argv.index(k) + 1] if k in sys.argv else d
d = g("--dir", f"render/frames/{s}"); out = g("--out", f"stills/ASM/strip_{s}.png"); PY = os.path.abspath("venv/Scripts/python.exe"); tmp = f"tmp/asm_strip/{s}"; os.makedirs(tmp, exist_ok=True)
F = sorted(int(m[1]) for p in glob.glob(d + "/*.exr") if (m := re.search(r"(?:^|[\\/_])(\d{4})\.exr$", p)) and "_tmp" not in p); a = json.load(open("core/sections.json")).get(s, [F[0], F[-1]]); want = list(range(a[0] + 6, a[1] + 1, st)); F = sorted({min(F, key=lambda f: abs(f - w)) for w in want}) if F else sys.exit("no frames yet")
src = lambda f: next(p for p in glob.glob(f"{d}/*{f:04d}.exr") if "_tmp" not in p); png = lambda f: f"{tmp}/F_{f:04d}.png"; todo = [f for f in F if not os.path.exists(png(f)) or os.path.getmtime(png(f)) < os.path.getmtime(src(f))]
if todo: subprocess.run([PY, "post/grade.py", "--shot", "FILM", "--frames", ",".join(map(str, todo)), "--in"] + [src(f) for f in todo] + ["--out"] + [png(f) for f in todo], stdout=subprocess.DEVNULL)
W = 480; H = 480; rows = []
for f in F:
    im = cv2.imread(png(f)); h, w = im.shape[:2]; y = cv2.cvtColor(im, cv2.COLOR_BGR2GRAY).astype(np.float32); hp = np.abs(y - cv2.GaussianBlur(y, (0, 0), 3)); b = lambda i: cv2.blur(i, (W, H))[H // 2:h - H // 2, W // 2:w - W // 2]
    mx = lambda m: (lambda j: (j[1], j[0]))(np.unravel_index(int(m.argmax()), m.shape)); e, l = b(hp), b(y); pts = [mx(e), mx(e / (l + 12) * (l > 4) * (l < 70)), mx(b(np.where(y > 250, 1, 0).astype(np.float32)) + l * 1e-4)]
    full = cv2.resize(im, (int(H * w / h), H), interpolation=cv2.INTER_AREA); cv2.putText(full, f"{s} f{f}", (10, 26), 0, .8, (255, 255, 255), 2)
    for (x0, y0), c in zip(pts, ((80, 255, 80), (255, 160, 80), (80, 160, 255))): k = H / h; cv2.rectangle(full, (int(x0 * k), int(y0 * k)), (int((x0 + W) * k), int((y0 + H) * k)), c, 1)
    rows.append(np.hstack([full] + [im[y0:y0 + H, x0:x0 + W] for x0, y0 in pts]))
cv2.imwrite(out, np.vstack(rows)); print("STRIP", out, F, rows[0].shape)
