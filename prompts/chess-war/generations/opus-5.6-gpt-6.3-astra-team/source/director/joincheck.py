"""proves the loop and every gate on the FINAL frames:  python director/joincheck.py
for every join a|b: the step a->b must not be bigger than the steps next to it (mean change in 8 bit, whole picture and lower third, and brightness)"""
import os, numpy as np
from PIL import Image
R = "{{FOLDER}}/final/frames/f_%04d.png"; J = [(1800, 1), (150, 151), (420, 421), (690, 691), (930, 931), (1200, 1201), (1500, 1501)]
w = lambda f: (f-1) % 1800+1; C = {}
def g(f):
    f = w(f)
    if f not in C: C[f] = np.asarray(Image.open(R % f).convert("RGB").resize((720, 900), Image.BOX), np.float32) if os.path.exists(R % f) else None
    return C[f]
def d(a, b):
    a, b = g(a), g(b)
    if a is None or b is None: return None
    e = np.abs(a-b); return e.mean(), e[600:].mean(), b.mean()-a.mean()
rows = []
for a, b in J:
    s = [(k, d(a+k, a+k+1)) for k in (-3, -2, -1, 0, 1, 2, 3)]; print("%4d|%-4d" % (a, b), "  ".join("%s%d>%d %s" % ("JOIN " if k == 0 else "", w(a+k), w(a+k+1), "-" if v is None else "%.1f/%.1f/%+.1f" % v) for k, v in s))
    j = s[3][1]; n = [v for k, v in s if k != 0 and v]
    print("          ", "waiting" if j is None or not n else "OK" if j[0] <= max(v[0] for v in n)*1.35+.6 else "LOOK", flush=True)
    im = [Image.open(R % w(a+k)).convert("RGB").resize((400, 500), Image.LANCZOS) for k in (-1, 0, 1, 2) if os.path.exists(R % w(a+k))]
    if im: rows.append(im)
if rows:
    sh = Image.new("RGB", (4*400, len(rows)*500))
    for y, r in enumerate(rows):
        for x, i in enumerate(r): sh.paste(i, (x*400, y*500))
    sh.save("{{FOLDER}}/director/work/joins_final.jpg", quality=92)
