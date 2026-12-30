import json, math, sys, os
import numpy as np
from PIL import Image, ImageDraw
sys.path.insert(0, "core"); import firetable
FC = {int(e["n"]): e for e in json.load(open("core/cams/FILM.json"))["f"]}
def R(q): w,x,y,z=q; return np.array([[1-2*(y*y+z*z),2*(x*y-z*w),2*(x*z+y*w)],[2*(x*y+z*w),1-2*(x*x+z*z),2*(y*z-x*w)],[2*(x*z-y*w),2*(y*z+x*w),1-2*(x*x+y*y)]])
out=[]
for f in map(int, sys.argv[1].split(",")):
    im = Image.open(f"work/FIRE/pv/{f:04d}.png").convert("RGB"); W,H = im.size; d = ImageDraw.Draw(im); e = FC[f]; M = R(e["quat"]); k = e["lens"]/36
    for n, F in firetable.FIRES.items():
        if F["kind"] != "wood": continue
        r = 1.35*F.get("scale",1); pts=[]
        for a in np.linspace(0, 2*math.pi, 73):
            p = np.array([F["at"][0]+r*math.cos(a), F["at"][1]+r*1.15*math.sin(a), F["at"][2] if len(F["at"])>2 else 0.]); c = (p-np.array(e["loc"]))@M
            pts.append((W*(.5+c[0]/-c[2]*k), H*.5-W*c[1]/-c[2]*k) if c[2] < -.05 else None)
        vis=[p for p in pts if p and -W<p[0]<2*W and -H<p[1]<2*H]
        if len(vis)>5: print(f, n, F["at"], r, "u %.2f-%.2f v %.2f-%.2f" % (min(p[0] for p in vis)/W, max(p[0] for p in vis)/W, min(p[1] for p in vis)/H, max(p[1] for p in vis)/H))
        for a,b in zip(pts, pts[1:]):
            if a and b: d.line([a,b], fill=(0,255,255), width=1)
    out.append(im)
W = max(i.width for i in out); S = Image.new("RGB", (W, sum(i.height for i in out))); y=0
for i in out: S.paste(i,(0,y)); y+=i.height
S.save("tmp/fire_outline.png"); print(S.size)
