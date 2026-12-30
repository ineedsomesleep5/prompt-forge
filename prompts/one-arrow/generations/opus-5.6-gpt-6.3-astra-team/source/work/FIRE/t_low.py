"""test: preview EXR graded without / with the low smoke.  t_low.py OUT f,f,f [amount]"""
import sys, os; sys.path[:0] = ["post", "core"]; import numpy as np, cv2, time, grade, haze, firesmoke
out, fr = sys.argv[1], [int(a) for a in sys.argv[2].split(",")]; am = float(sys.argv[3]) if len(sys.argv) > 3 else 1.; src = sys.argv[4] if len(sys.argv) > 4 else "render/preview/v1/F_%04d.exr"; old = haze.add; rows = []
def new(rgb, mist, frame, C=None, z=None): t = time.time(); a = firesmoke.add(rgb, mist, frame, haze.cams().get(int(frame)), am); print(frame, "smoke", round(time.time() - t, 3), "s  mean", rgb.mean((0, 1)).round(3), "median", np.median(rgb, (0, 1)).round(3)); return old(a, mist, frame, C, z)
import subprocess
for f in fr:
    r = []
    for fn in (old, new):
        haze.add = fn; L = grade.read(src % f); im = grade.grade(L[0], L[1], f); im = im[0] if isinstance(im, tuple) else im; r.append(np.asarray(im))
    rows.append(np.hstack(r))
a = np.vstack(rows); a = a if a.dtype == np.uint8 else (np.clip(a, 0, 1) * 255).astype(np.uint8) if a.max() <= 1.5 else np.clip(a / 256 if a.max() > 256 else a, 0, 255).astype(np.uint8); cv2.imwrite(out, a)
