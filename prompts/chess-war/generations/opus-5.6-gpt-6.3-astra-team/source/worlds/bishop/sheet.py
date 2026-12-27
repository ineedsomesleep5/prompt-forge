"""python -I sheet.py out.jpg cols width frame|path ...   contact sheet of test frames (Pillow, light, no GPU)"""
import sys, os
from PIL import Image, ImageDraw
out, cols, w = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]); H = os.path.dirname(os.path.abspath(__file__)); L = []
for a in sys.argv[4:]: L.append((a, os.path.join(H, "tests", "f_%04d.png" % int(a)) if a.isdigit() else a))
L = [(a, p) for a, p in L if os.path.exists(p)]; h = int(w*1.25); rows = -(-len(L)//cols); S = Image.new("RGB", (cols*w, rows*h))
for i, (a, p) in enumerate(L):
    im = Image.open(p).convert("RGB").resize((w, h), Image.LANCZOS); ImageDraw.Draw(im).text((5, 4), os.path.basename(a), fill=(255, 255, 0)); S.paste(im, (i % cols*w, i//cols*h))
S.save(out, quality=92); print(out, S.size, len(L))
