"""my last frames (after the window fills the picture) against the bishop's plates"""
import os, numpy as np
from PIL import Image
R = "{{FOLDER}}/"
for f in (926, 928, 929, 930):
    a, b = R+"worlds/rook/tests/exit/f_%04d.png" % f, R+"plates/bishop/p_%04d.png" % f
    if not (os.path.exists(a) and os.path.exists(b)): print(f, "missing", os.path.exists(a), os.path.exists(b)); continue
    A = Image.open(a).convert("RGB"); B = Image.open(b).convert("RGB").resize(A.size, Image.LANCZOS); d = np.abs(np.asarray(A, float)-np.asarray(B, float)); print(f, A.size, "mean diff %.2f  p99 %.1f" % (d.mean(), np.percentile(d, 99)), "| mean of mine", np.asarray(A).mean().round(1), "his", np.asarray(B).mean().round(1), "| age min", round((os.path.getmtime(a)-os.path.getmtime(b))/60, 1))
