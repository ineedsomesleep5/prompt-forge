"""strip.py out.jpg cols width dir pre f1,f2,.. | a-b/step : joins stills into one sheet (plain Python, no encoder job needed)"""
import sys, os
from PIL import Image, ImageDraw
o, c, w, d, pre, fr = sys.argv[1:7]; c, w = int(c), int(w)
if "-" in fr: a, b = fr.split("/")[0].split("-"); L = range(int(a), int(b)+1, int((fr.split("/")+["1"])[1]))
else: L = [int(x) for x in fr.split(",")]
L = [f for f in L if os.path.exists(os.path.join(d, "%s_%04d.png" % (pre, f)))]; I = [Image.open(os.path.join(d, "%s_%04d.png" % (pre, f))).convert("RGB") for f in L]; h = round(w*I[0].height/I[0].width); S = Image.new("RGB", (c*w, -(-len(I)//c)*h))
for k, (f, i) in enumerate(zip(L, I)):
    t = i.resize((w, h), Image.LANCZOS); ImageDraw.Draw(t).text((4, 2), str(f), fill=(255, 0, 200)); S.paste(t, (k % c*w, k//c*h))
S.save(o, quality=90)
