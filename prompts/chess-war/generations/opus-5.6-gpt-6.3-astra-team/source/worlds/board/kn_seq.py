"""python kn_seq.py dir prefix a b : picture change from frame to frame (whole / clouds only at the rim of the picture / brightness)"""
import sys, os, numpy as np
from PIL import Image
d, p, a, b = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4]); L = None
for f in range(a, b+1):
    q = os.path.join(d, "%s%04d.png" % (p, f))
    if not os.path.exists(q): L = None; continue
    x = np.asarray(Image.open(q).convert("RGB").resize((720, 900), 3)).astype(float); m = np.ones((900, 720), bool); m[110:790, 110:610] = False
    if L is not None: e = np.abs(x-L).mean(-1); print("%d>%d  %.1f  rim %.1f  brightness %+.1f" % (f-1, f, e.mean(), e[m].mean(), x.mean()-L.mean()))
    L = x
