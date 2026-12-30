"""contact sheet: python sheet.py out.jpg cols width img..."""
import sys, os
from PIL import Image, ImageDraw
out, cols, w = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]); fs = sys.argv[4:]; h = w * 9 // 16
S = Image.new("RGB", (cols * w, -(-len(fs) // cols) * h))
for i, f in enumerate(fs):
    im = Image.open(f).convert("RGB").resize((w, h)); ImageDraw.Draw(im).text((6, 4), os.path.basename(f)[:-4], fill=(255, 255, 0)); S.paste(im, (i % cols * w, i // cols * h))
S.save(out, quality=88)
