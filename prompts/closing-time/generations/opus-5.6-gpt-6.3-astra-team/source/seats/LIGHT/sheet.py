"""contact sheet: sheet.py out.jpg cols width img..."""
import sys; from PIL import Image, ImageDraw
o, c, w = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]); I = [Image.open(p).convert("RGB") for p in sys.argv[4:]]; h = int(w * I[0].height / I[0].width); r = -(-len(I) // c)
S = Image.new("RGB", (c * w, r * h))
for i, (im, p) in enumerate(zip(I, sys.argv[4:])): S.paste(im.resize((w, h), Image.LANCZOS), (i % c * w, i // c * h)); ImageDraw.Draw(S).text((i % c * w + 6, i // c * h + 4), p.replace("\\", "/").split("/")[-1], fill=(255, 255, 0))
S.save(o, quality=92)
