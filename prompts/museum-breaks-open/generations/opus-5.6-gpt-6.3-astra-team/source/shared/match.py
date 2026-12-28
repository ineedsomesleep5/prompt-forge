r"""THE MATCH: your match frame next to the famous painting (4:5 crop). No Blender, no queue, call it as often as you like.
  python "D:/Blender Videos/museum/shared/match.py" <world> <picture.png> [--out x.jpg] [--box x,y,w]
-> renders/match/<world>.jpg : painting | your frame | 50 % overlay | big shapes of both (blurred, posterised); below, the same at 216 px (that is what a phone shows).
--box: another 4:5 crop of the scan, as fractions of its width/height: left, top, width. Default boxes: BOX below. `python match.py crops` writes the painting crops to reference/crops/<world>.jpg (use them as background image or for overlays)."""
import sys, os, argparse
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageOps
Image.MAX_IMAGE_PIXELS = None; ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BOX = {"wave": (.165, .0, .547), "starry": (.055, .0, .634), "scream": (.0, .0, .993), "lilies": (.107, .0, .786), "adam": (.255, .17, .235)}      # left, top, width (fractions)
def crop(world, box=None):
    im = Image.open(f"{ROOT}/reference/paintings/{world}.jpg").convert("RGB"); W, H = im.size; x, y, w = box or BOX[world]; x, y, w = x*W, y*H, w*W; h = w*1.25
    if h > H-y: h = H-y; w2 = h*.8; x += (w-w2)/2; w = w2
    return im.crop((round(x), round(y), round(x+w), round(y+h)))
def shapes(im, n=5): return ImageOps.posterize(ImageOps.autocontrast(im.convert("L").filter(ImageFilter.GaussianBlur(im.width/45)), cutoff=1), 2).convert("RGB")
def sheet(world, pic, out=None, box=None):
    W, H, w, h, g = 540, 675, 216, 270, 6; A = crop(world, box).resize((W, H), Image.LANCZOS); B = Image.open(pic).convert("RGB").resize((W, H), Image.LANCZOS); S = Image.new("RGB", (W, H)); SA, SB = shapes(A), shapes(B)
    S.paste(SA.resize((W//2, H//2)), (0, H//4)); S.paste(SB.resize((W//2, H//2)), (W//2, H//4)); P = [A, B, Image.blend(A, B, .5), S]
    im = Image.new("RGB", (4*(W+g)+g, H+h+3*g+22), (24, 24, 24)); d = ImageDraw.Draw(im); f = ImageFont.truetype("C:/Windows/Fonts/arial.ttf", 15)
    for i, (p, t) in enumerate(zip(P, ("the painting", os.path.basename(str(pic)), "50 % overlay: do the big shapes sit in the same places?", "big shapes: painting left, yours right"))): x = g+i*(W+g); d.text((x+2, 3), f"{world}: {t}", fill=(235, 235, 235), font=f); im.paste(p, (x, 22)); im.paste(p.resize((w, h), Image.LANCZOS), (x+(W-w)//2, 22+H+g))
    out = out or f"{ROOT}/renders/match/{world}.jpg"; os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True); im.save(out, quality=93); print("MATCH", out, im.size); return out
if __name__ == "__main__":
    if sys.argv[1:] == ["crops"]:
        os.makedirs(f"{ROOT}/reference/crops", exist_ok=True)
        for w in BOX: c = crop(w); c.thumbnail((1440, 1800)); c.save(f"{ROOT}/reference/crops/{w}.jpg", quality=94); print(w, c.size)
    else:
        a = argparse.ArgumentParser(); a.add_argument("world", choices=list(BOX)); a.add_argument("picture"); a.add_argument("--out"); a.add_argument("--box"); o = a.parse_args(); sheet(o.world, o.picture, o.out, o.box and tuple(float(v) for v in o.box.split(",")))
