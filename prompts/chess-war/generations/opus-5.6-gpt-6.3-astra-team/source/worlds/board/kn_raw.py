"""rough colour preview of the raw pictures: python kn_raw.py out.jpg height i ..."""
import sys, numpy as np
from PIL import Image
out, h, I = sys.argv[1], int(sys.argv[2]), sys.argv[3:]; L = []
for i in I:
    a = np.load("cache/night_%s.npy" % i).astype(np.float32); al = np.maximum(a[..., 3:], .35); e = .95/np.pi; c = (a[..., :1]*np.array([.5*e, .68*e, e])+a[..., 1:2]*np.array([.006, .010, .028])+np.maximum(a[..., 2:3], 0)**1.5*np.array([.42, .026, .0014]))/al; c = c*2.2; c = (c/(1+c*.75))**(1/2.2); im = Image.fromarray((np.clip(c, 0, 1)*255).astype(np.uint8)); L.append(im.resize((int(h*im.width/im.height), h), 3) if h else im); print(i, a.shape, [np.percentile(a[..., k], [5, 50, 95]).round(3).tolist() for k in range(3)])
S = Image.new("RGB", (sum(i.width for i in L), max(i.height for i in L))); x = 0
for i in L: S.paste(i, (x, 0)); x += i.width
S.save(out, quality=90)
