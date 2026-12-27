import numpy as np, os, sys
from PIL import Image
P=lambda p: np.asarray(Image.open(p).convert("RGB")).astype(float)
for f in (1531,1532,1533,1541,1542,1543,1545,1600):
    a, b = "tests/kfin/f_%04d.png"%f, "../../final/frames/f_%04d.png"%f
    if os.path.exists(a) and os.path.exists(b):
        x, y = P(a), P(b); d = np.abs(x-y); H=len(d); print("%d against the final frame of version 1: mean %.3f, largest %d, brightness %+.2f, by tenths %s" % (f, d.mean(), d.max(), x.mean()-y.mean(), [round(float(d[H*i//10:H*(i+1)//10].mean()),2) for i in range(10)]))
