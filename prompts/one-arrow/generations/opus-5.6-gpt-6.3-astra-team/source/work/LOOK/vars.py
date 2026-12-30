"""python work/LOOK/vars.py out.png in.exr frame "k=v,k=v" "k=v" ... : one frame, one picture per variant (a leading empty string = as it is)"""
import sys; sys.path.insert(0, "post"); import grade, cv2, numpy as np
from concurrent.futures import ThreadPoolExecutor
out, src, f = sys.argv[1:4]; V = sys.argv[4:]; a, m = grade.read(src)
def g(v):
    i = grade.grade(a.copy(), m.copy(), int(f), {t.split("=")[0]: float(t.split("=")[1]) for t in v.split(",") if t}); print(v or "now", np.percentile(cv2.cvtColor(i, cv2.COLOR_BGR2GRAY), (1, 25, 50, 90, 99)).astype(int).tolist()); return i
im = [g(v) for v in V]
while len(im) % 2: im.append(np.zeros_like(im[0]))
o = np.vstack([np.hstack(im[k:k+2]) for k in range(0, len(im), 2)]); s = min(1, 1920 / o.shape[1]); cv2.imwrite(out, cv2.resize(o, None, fx=s, fy=s, interpolation=cv2.INTER_AREA))
