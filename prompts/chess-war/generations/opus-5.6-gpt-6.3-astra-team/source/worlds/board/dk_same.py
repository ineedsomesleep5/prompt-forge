"""dk_same.py a b frames : is the slim file's picture the checked one? size of the difference, and how much of it is more than render noise"""
import sys, os, numpy as np
from PIL import Image
a, b, F = sys.argv[1], sys.argv[2], sys.argv[3:]
for f in F:
    p, q = ("tests/%s/f_%s.png" % (d, f) for d in (a, b))
    if not (os.path.exists(p) and os.path.exists(q)): print(f, "missing"); continue
    x, y = (np.asarray(Image.open(z).convert("RGB")).astype(int) for z in (p, q)); d = np.abs(x-y); m = d[:700].max(-1); print("%s mean %.3f, upper part %.3f, share over 12: %.5f, largest %d, brightness %+.3f" % (f, d.mean(), d[:700].mean(), (m > 12).mean(), m.max(), (y-x).mean()))
