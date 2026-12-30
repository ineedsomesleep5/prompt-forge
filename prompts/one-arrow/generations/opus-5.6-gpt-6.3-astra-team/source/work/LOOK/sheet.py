"""python work/LOOK/sheet.py out.png TAG frames [k=v,..] [cols=N] : one graded sheet, frames in a grid, threads in parallel"""
import sys, os; sys.path.insert(0, "post"); import grade, cv2, numpy as np
from concurrent.futures import ThreadPoolExecutor
out, tag, fr = sys.argv[1:4]; ex = {}; cols = 2
for t in (sys.argv[4] if len(sys.argv) > 4 else "").split(","):
    if t.startswith("cols="): cols = int(t[5:])
    elif t: ex[t.split("=")[0]] = float(t.split("=")[1])
def g(f):
    a, m = grade.read(f"{tag}/F_{int(f):04d}.exr" if "/" in tag else f"stills/LOOK/F_{tag}_{int(f):04d}.exr"); i = grade.grade(a, m, int(f), ex); q = cv2.cvtColor(i, cv2.COLOR_BGR2GRAY); return i, (f, tuple(int(v) for v in np.percentile(q, (1, 25, 50, 90, 99))))
R = [g(f) for f in fr.split(",")]
for _, p in R: print(*p)
im = [r[0] for r in R]
while len(im) % cols: im.append(np.zeros_like(im[0]))
o = np.vstack([np.hstack(im[k:k + cols]) for k in range(0, len(im), cols)]); s = min(1, 1920 / o.shape[1]); cv2.imwrite(out, cv2.resize(o, None, fx=s, fy=s, interpolation=cv2.INTER_AREA))
