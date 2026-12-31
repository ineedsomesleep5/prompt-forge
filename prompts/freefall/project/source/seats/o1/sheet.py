"""python seats/o1/sheet.py <dir> <out.jpg> <frames> [cols] [width]   contact sheet with frame numbers"""
import sys
from pathlib import Path
from PIL import Image, ImageDraw
def fl(t):
    o = []
    for p in t.split(","):
        p, _, s = p.partition("x"); a, _, b = p.partition("-"); o += list(range(int(a), int(b or a) + 1, int(s or 1)))
    return o
d, out, fr = Path(sys.argv[1]), sys.argv[2], fl(sys.argv[3]); cols = int(sys.argv[4]) if len(sys.argv) > 4 else 5; w = int(sys.argv[5]) if len(sys.argv) > 5 else 480; h = w * 9 // 16
im = [(f, next((p for e in ("png", "jpg") if (p := d / f"{f:04d}.{e}").exists()), None)) for f in fr]; im = [x for x in im if x[1]]
S = Image.new("RGB", (cols * w, -(-len(im) // cols) * h))
for k, (f, p) in enumerate(im):
    i = Image.open(p).convert("RGB").resize((w, h), Image.LANCZOS); ImageDraw.Draw(i).text((6, 4), f"{f}  {(f-1)/24:.1f}s", fill=(255, 255, 255)); S.paste(i, (k % cols * w, k // cols * h))
S.save(out, quality=88); print(out, S.size, len(im))
