"""python scatter.py    three small places in the raw pictures 41, 43, 44: a hard skin edge becomes loose spray (pixels thrown about along the edge), a dark scrap is covered with the white water beside it.  raw/re -> raw/re2"""
import os, shutil, numpy as np
from PIL import Image
os.makedirs("raw/re2", exist_ok=True); sm = lambda u: (lambda q: q*q*(3-2*q))(np.clip(u, 0, 1))
def dist(h, w, P):
    y, x = np.mgrid[0:h, 0:w].astype(np.float32); d = np.full((h, w), 1e9, np.float32)
    for (ax, ay), (bx, by) in zip(P, P[1:]): vx, vy = bx-ax, by-ay; t = np.clip(((x-ax)*vx+(y-ay)*vy)/(vx*vx+vy*vy), 0, 1); d = np.minimum(d, np.hypot(x-ax-t*vx, y-ay-t*vy))
    return d
E = {41: ([(60, 505), (95, 535), (165, 552), (212, 592), (205, 690), (190, 720)], 46, 17), 43: ([(425, 512), (487, 518), (472, 610), (428, 672)], 46, 16)}
for f in range(37, 46):
    p = "raw/re/f_%04d.png" % f; q = p.replace("/re/", "/re2/")
    if f in E:
        I = np.asarray(Image.open(p).convert("RGB")); h, w, _ = I.shape; P, wide, amp = E[f]; m = sm(1.25-dist(h, w, P)/wide); r = np.random.default_rng(f); O = I.astype(np.float32); y, x = np.mgrid[0:h, 0:w]; acc = np.zeros_like(O)
        for k in range(2): a = amp*m*np.abs(r.normal(0, 1, (h, w))).clip(0, 2.2); t = r.uniform(0, 2*np.pi, (h, w)); acc += I[np.clip(np.round(y+a*np.sin(t)), 0, h-1).astype(int), np.clip(np.round(x+a*np.cos(t)), 0, w-1).astype(int)]
        O = acc/2; O = I*(m <= 0)[..., None]+O*(m > 0)[..., None]; Image.fromarray(O.round().clip(0, 255).astype(np.uint8)).save(q)
    elif f == 44:
        I = np.asarray(Image.open(p).convert("RGB")).astype(np.float32); h, w, _ = I.shape; y, x = np.mgrid[0:h, 0:w]; m = sm((34-np.hypot((x-486)/1.2, y-441))/16)[..., None]; O = I*(1-m)+np.roll(I, (64, 26), (0, 1))*m; Image.fromarray(O.round().clip(0, 255).astype(np.uint8)).save(q)
    else: shutil.copy(p, q)
S = Image.new("RGB", (1900, 640))
for i, (f, x, y) in enumerate(((43, 330, 430), (41, 60, 480), (44, 360, 330))): S.paste(Image.open("raw/re2/f_%04d.png" % f).convert("RGB").crop((x, y, x+300, y+300)).resize((630, 630), Image.LANCZOS), (i*634, 0))
S.save("tests/r5/t.png")
