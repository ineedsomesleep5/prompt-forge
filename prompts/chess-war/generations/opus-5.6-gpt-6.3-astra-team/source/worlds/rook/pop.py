"""jumps and dead seconds in the grey preview: change between neighbouring frames, second by second"""
import os, numpy as np
from PIL import Image
fr = [f for f in range(691, 931) if os.path.exists("grey/f_%04d.png" % f)]; I = [np.asarray(Image.open("grey/f_%04d.png" % f).convert("RGB").resize((135, 169)), float) for f in fr]; d = np.array([np.abs(a-b).mean() for a, b in zip(I, I[1:])]); med = np.array([np.median(d[max(0, i-4):i+5]) for i in range(len(d))])
print("frames", len(fr), "newest", round((max(os.path.getmtime("grey/f_%04d.png" % f) for f in fr)-min(os.path.getmtime("grey/f_%04d.png" % f) for f in fr))/60, 1), "min span"); print("possible jumps (> 2.2 x neighbours):", [(fr[i+1], round(d[i], 1), round(d[i]/med[i], 1)) for i in range(len(d)) if d[i] > 2.2*med[i]])
for a in range(691, 931, 30): k = [d[i] for i in range(len(d)) if a <= fr[i] < a+30]; print("%d-%d motion %.1f (min %.1f)" % (a, a+29, np.mean(k), np.min(k)))
