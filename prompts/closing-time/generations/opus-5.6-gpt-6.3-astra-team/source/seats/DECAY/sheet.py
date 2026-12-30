import sys, glob
from PIL import Image
# sheet.py out.png cols width files...
out, cols, w = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]); fs = [f for a in sys.argv[4:] for f in sorted(glob.glob(a))]
ims = [Image.open(f).convert("RGB") for f in fs]; ims = [i.resize((w, int(i.height * w / i.width)), Image.LANCZOS) for i in ims]; h = max(i.height for i in ims); r = -(-len(ims) // cols)
S = Image.new("RGB", (cols * w, r * h))
for k, i in enumerate(ims): S.paste(i, (k % cols * w, k // cols * h))
S.save(out)
