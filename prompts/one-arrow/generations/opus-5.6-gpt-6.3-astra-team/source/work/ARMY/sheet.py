import sys, glob
from PIL import Image, ImageDraw
out, k = sys.argv[1], int(sys.argv[2]); e = sorted(sum([glob.glob(f'stills/ARMY/seq/{p}_*.jpg') for p in sys.argv[3:]], []), key=lambda x: x[-8:-4]); I = [Image.open(x).convert('RGB') for x in e]; w, h = I[0].size; r = -(-len(I) // k); o = Image.new('RGB', (w * k, h * r))
for i, x in enumerate(I): x = x.point(lambda v: min(255, int(v * 1.6))); ImageDraw.Draw(x).text((6, 4), e[i][-8:-4], fill=(255, 220, 90)); o.paste(x, (w * (i % k), h * (i // k)))
o.save(out, quality=90); print(o.size, len(I))
