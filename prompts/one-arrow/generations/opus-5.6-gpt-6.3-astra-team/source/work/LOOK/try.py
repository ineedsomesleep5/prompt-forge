"""python work/LOOK/try.py out.png TAG frames [k=v,..  k=v,..]   : grade EXRs stills/LOOK/F_TAG_xxxx.exr in several variants (rows)"""
import sys, os; sys.path.insert(0, "post"); import grade, cv2, numpy as np
out, tag, fr = sys.argv[1:4]; V = sys.argv[4:] or [""]; rows = []
D = {f: grade.read(f"{tag}_{int(f):04d}.exr" if "/" in tag else f"stills/LOOK/F_{tag}_{int(f):04d}.exr") for f in fr.split(",")}
for v in V:
    ex = {k: float(q) for k, q in (t.split("=") for t in v.split(",") if t)}; im = [grade.grade(a, m, int(f), ex) for f, (a, m) in D.items()]
    g = [cv2.cvtColor(i, cv2.COLOR_BGR2GRAY) for i in im]; print(v, [tuple(np.percentile(x, (1, 25, 50, 90, 99)).astype(int)) for x in g]); rows.append(np.hstack(im))
o = np.vstack(rows); s = min(1, 1920 / o.shape[1]); cv2.imwrite(out, cv2.resize(o, None, fx=s, fy=s, interpolation=cv2.INTER_AREA))
