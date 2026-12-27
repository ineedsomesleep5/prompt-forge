"""python kn_view.py out.jpg size frame ... : new test pictures (tests/kn/k_XXXX.png) over the present finals"""
import sys, os
from PIL import Image, ImageDraw
out, h, F = sys.argv[1], int(sys.argv[2]), [int(x) for x in sys.argv[3:]]; w = int(h*.8); S = Image.new("RGB", (w*len(F), h*2))
for i, f in enumerate(F):
    old = r"{{FOLDER}}\final\frames\f_%04d.png" % f
    if not os.path.exists(old) and f < 1501: old = r"{{FOLDER}}\final\plates\king\p_%04d.png" % f
    for j, p in enumerate((r"{{FOLDER}}\worlds\board\tests\kn\k_%04d.png" % f, old)):
        if os.path.exists(p): im = Image.open(p).convert("RGB").resize((w, h), 3); ImageDraw.Draw(im).text((6, 6), ("new " if j == 0 else "old ")+str(f), fill=(255, 255, 0)); S.paste(im, (i*w, j*h))
S.save(out, quality=88)
