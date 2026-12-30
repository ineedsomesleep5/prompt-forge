import sys
from PIL import Image, ImageDraw
fs=sys.argv[2:]; I=[Image.open(f"stills/ARMY/{f}").convert("RGB") for f in fs]; W=960; H=[int(W*x.size[1]/x.size[0]) for x in I]; h=max(H); r=-(-len(I)//2); o=Image.new("RGB",(W*2,h*r))
for i,x in enumerate(I): x=x.resize((W,H[i]),Image.LANCZOS).point(lambda v:min(255,int(255*(v/255)**.75*1.25))); ImageDraw.Draw(x).text((8,6),fs[i],fill=(255,255,90)); o.paste(x,(W*(i%2),h*(i//2)))
o.save(sys.argv[1],quality=92); print(o.size)
