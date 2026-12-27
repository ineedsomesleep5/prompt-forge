"""python -I motion.py dir step: mean change between neighbouring frames + brightness, to find dead seconds, jumps and black frames (numpy + Pillow, a few seconds)"""
import sys, os, numpy as np
from PIL import Image
d, st = sys.argv[1], int(sys.argv[2]); F = sorted(int(n[2:6]) for n in os.listdir(d) if n.startswith("f_") and n.endswith(".png")); A = {f: np.asarray(Image.open(os.path.join(d, "f_%04d.png" % f)).convert("RGB").resize((108, 135)), float) for f in F}
for a in range(931, 1201, 15):
    q = [f for f in F if a <= f < a+15]; m = [np.abs(A[f]-A[f-st]).mean() for f in q if f-st in A]
    if q: print("%d-%d  %.1f s  motion %5.1f (max %5.1f at %d)  light %5.1f  contrast %5.1f" % (a, a+14, (a-1)/30, np.mean(m or [0]), max(m or [0]), ([f for f in q if f-st in A] or [0])[int(np.argmax(m or [0]))], np.mean([A[f].mean() for f in q]), np.mean([A[f].std() for f in q])))
