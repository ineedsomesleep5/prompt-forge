"""crops.py OUT.png R01 107 x y a.exr b.exr .. : crops set into the finished frame, graded, side by side 1:1"""
import sys, os, subprocess, numpy as np, OpenEXR, cv2
out, s, f, x, y = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4]), int(sys.argv[5]); X = sys.argv[6:]; os.makedirs("tmp/asm_crops", exist_ok=True); PY = os.path.abspath("venv/Scripts/python.exe"); P = []; I = []
def ch(F, n): return next(v for q in F.parts for k, v in q.channels.items() if k == "ViewLayer.Combined." + n)
for i, c in enumerate(X):
    A = OpenEXR.File(f"render/frames/{s}/{f:04d}.exr", separate_channels=True); B = OpenEXR.File(c, separate_channels=True)
    for k in "RGB": b = ch(B, k).pixels; v = ch(A, k); n = v.pixels.copy(); n[y:y + b.shape[0], x:x + b.shape[1]] = b; v.pixels = n
    h, w = b.shape; t = f"tmp/asm_crops/{i}_{f:04d}.exr"; A.write(t); P.append(t)
subprocess.run([PY, "post/grade.py", "--shot", "FILM", "--frames", ",".join([str(f)] * len(P)), "--in"] + P + ["--out"] + [p[:-3] + "png" for p in P], stdout=subprocess.DEVNULL)
for p, c in zip(P, X): i = cv2.imread(p[:-3] + "png")[y:y + h, x:x + w].copy(); cv2.putText(i, os.path.basename(c)[:-4], (6, 20), 0, .6, (255, 255, 255), 1); I.append(i)
while len(I) % 3: I.append(np.zeros_like(I[0]))
cv2.imwrite(out, np.vstack([np.hstack(I[k:k + 3]) for k in range(0, len(I), 3)]))
