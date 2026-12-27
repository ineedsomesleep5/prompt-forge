r"""100 % crops side by side (nothing is resized):  python director/crops.py --out renders/crops_r1.jpg [--w 540] [--h 540] [--cols 4] "<png>:x:y" ...     x,y = top left corner of the crop; "c" = picture centre"""
import argparse, os
from PIL import Image, ImageDraw
import tiles
a = argparse.ArgumentParser(); a.add_argument("--out"); a.add_argument("--w", type=int, default=540); a.add_argument("--h", type=int, default=540); a.add_argument("--cols", type=int, default=4); a.add_argument("items", nargs="+"); o = a.parse_args()
A = lambda p: p if os.path.isabs(p) else tiles.ROOT+"/"+p; n = len(o.items); rows = (n+o.cols-1)//o.cols; sh = Image.new("RGB", (min(n, o.cols)*(o.w+4), rows*(o.h+22)), (28, 28, 28)); d = ImageDraw.Draw(sh); f = tiles.font(14)
for i, t in enumerate(o.items):
    p, x, y = t.rsplit(":", 2); im = Image.open(A(p)).convert("RGB"); W, H = im.size; x = (W-o.w)//2 if x == "c" else min(int(x), W-o.w); y = (H-o.h)//2 if y == "c" else min(int(y), H-o.h); X, Y = i % o.cols*(o.w+4), i//o.cols*(o.h+22)
    d.text((X+3, Y+2), "%s  %d,%d  (%dx%d)" % ("/".join(p.replace("\\", "/").split("/")[-3:]), x, y, W, H), fill=(230, 230, 230), font=f); sh.paste(im.crop((x, y, x+o.w, y+o.h)), (X, Y+20))
sh.save(A(o.out), quality=95); print("SAVED", A(o.out), sh.size)
