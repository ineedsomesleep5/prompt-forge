import sys
from PIL import Image
d, o, f = sys.argv[1:4]; f = f.split(","); xy = [tuple(map(int, a.split(","))) for a in sys.argv[4:]] or [(180, 220)]
s = Image.new("RGB", (2160, 900*((len(f)+2)//3)))
for i, k in enumerate(f): x, y = xy[i % len(xy)]; s.paste(Image.open("%s/f_%04d.png" % (d, int(k))).convert("RGB").crop((x, y, x+720, y+900)), ((i % 3)*720, (i//3)*900))
s.save(o, quality=92)
