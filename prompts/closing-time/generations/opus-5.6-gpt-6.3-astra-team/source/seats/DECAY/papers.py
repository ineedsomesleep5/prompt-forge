"""Draws the paper atlas: 4 x 3 cells of 512 x 680, everything invented. Out: seats/DECAY/tex/paper.jpg"""
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageChops
import numpy as np, random, math, os
random.seed(5); F = r"{{FONTS}}/"; W, H = 512, 680
def ft(n, s): return ImageFont.truetype(F + n, s)
A = Image.new("RGB", (W * 4, H * 3), (200, 195, 180))
def sun(d, x, y, r, c, w=0):
    d.pieslice([x - r, y - r, x + r, y + r], 180, 360, fill=c)
    for k in range(7): a = math.pi * (k + 1) / 8; d.line([x + r * 1.2 * math.cos(a), y - r * 1.2 * math.sin(a), x + r * 1.65 * math.cos(a), y - r * 1.65 * math.sin(a)], fill=c, width=max(3, r // 7))
def ctr(d, y, t, f, c, x=W // 2, sp=0):
    if sp: w = sum(d.textlength(k, f) + sp for k in t) - sp; px = x - w / 2; [(d.text((px + sum(d.textlength(q, f) + sp for q in t[:i]), y), k, font=f, fill=c)) for i, k in enumerate(t)]
    else: d.text((x, y), t, font=f, fill=c, anchor="ma")
def lines(d, x0, y0, x1, y1, step=9, c=(90, 85, 80)):
    y = y0
    while y < y1: d.line([x0, y, x1 - (random.random() ** 3) * (x1 - x0) * .5, y], fill=c, width=2); y += step
def cell(i, bg):
    im = Image.new("RGB", (W, H), bg); return im, ImageDraw.Draw(im), (i % 4 * W, i // 4 * H)
MA, TU, TE, RO, BK = (142, 108, 138), (79, 166, 160), (180, 89, 60), (201, 143, 140), (40, 36, 40)
def c0():
    im, d, p = cell(0, (238, 214, 92)); ctr(d, 40, "FINAL", ft("ariblk.ttf", 118), BK); ctr(d, 165, "DAYS", ft("ariblk.ttf", 130), (190, 40, 40)); d.rectangle([30, 330, W - 30, 336], fill=BK); ctr(d, 352, "30 to 70% OFF", ft("arialbd.ttf", 50), BK); ctr(d, 420, "every store, every rack", ft("arial.ttf", 32), BK); ctr(d, 480, "through Saturday, June 29, 1996", ft("arialbd.ttf", 26), BK); sun(d, W // 2, 600, 38, MA); ctr(d, 612, "EASTLIGHT MALL", ft("arialbd.ttf", 34), BK, sp=6); return im, p
def c1():
    im, d, p = cell(1, (226, 218, 200)); d.rectangle([0, 0, W, 96], fill=TU); ctr(d, 24, "YOU ARE HERE", ft("arialbd.ttf", 46), (240, 235, 220)); d.polygon([(90, 200), (150, 140), (230, 140), (290, 200), (290, 280), (230, 340), (150, 340), (90, 280)], outline=BK, width=4); d.rectangle([290, 205, 470, 275], outline=BK, width=4)
    for k in range(4): d.rectangle([295 + k * 44, 150, 335 + k * 44, 203], fill=(MA, RO, TE, TU)[k]); d.rectangle([295 + k * 44, 277, 335 + k * 44, 330], fill=(TE, TU, RO, MA)[k])
    d.ellipse([180, 230, 200, 250], fill=(200, 40, 40)); f = ft("arial.ttf", 21)
    for k, t in enumerate(("1  Groove Orbit", "2  Hollis Jewelers", "3  Marlowe & Vine", "4  Sole Parade", "5  Knot Hut", "6  Video Lagoon", "7  Faraway Travel", "8  Cosmic Quarter", "9  Halloran's")): d.text((50, 370 + k * 30), t, font=f, fill=BK)
    return im, p
def c2():
    im, d, p = cell(2, (214, 207, 188)); ctr(d, 22, "The Eastlight Shopper", ft("georgiab.ttf", 42), BK); d.line([20, 80, W - 20, 80], fill=BK, width=3); d.text((24, 86), "June 27, 1996        free", font=ft("georgia.ttf", 18), fill=BK); d.text((24, 116), "Mall to close after", font=ft("georgiab.ttf", 44), fill=BK); d.text((24, 164), "13 years", font=ft("georgiab.ttf", 44), fill=BK); d.rectangle([24, 230, 300, 420], fill=(120, 116, 108))
    sun(d, 162, 370, 60, (190, 185, 172)); lines(d, 24, 436, 160, 660); lines(d, 178, 436, 322, 660); lines(d, 340, 232, 490, 660); return im, p
def rec(i, shop, items):
    im, d, p = cell(i, (232, 229, 220)); f = ft("consola.ttf", 30); ctr(d, 30, shop, ft("consolab.ttf", 40), (70, 66, 96)); y = 110; tot = 0
    for t, c in items: d.text((30, y), t, font=f, fill=(84, 80, 110)); d.text((W - 30, y), f"{c:.2f}", font=f, fill=(84, 80, 110), anchor="ra"); y += 44; tot += c
    d.line([30, y + 6, W - 30, y + 6], fill=(84, 80, 110), width=2); d.text((30, y + 20), "TOTAL", font=ft("consolab.ttf", 36), fill=(84, 80, 110)); d.text((W - 30, y + 20), f"{tot:.2f}", font=ft("consolab.ttf", 36), fill=(84, 80, 110), anchor="ra"); ctr(d, y + 90, "06/29/96  8:41 PM", f, (84, 80, 110)); ctr(d, y + 140, "THANK YOU", f, (84, 80, 110)); return im, p
def c5():
    im, d, p = cell(5, (222, 120, 60));
    for k in range(4): y = k * 170; d.rectangle([14, y + 12, W - 14, y + 158], outline=(90, 30, 20), width=4); ctr(d, y + 24, "COSMIC QUARTER", ft("arialbd.ttf", 38), (90, 30, 20)); ctr(d, y + 70, "ONE TICKET", ft("ariblk.ttf", 46), (90, 30, 20)); d.text((34, y + 126), f"0{41877 + k}", font=ft("consola.ttf", 24), fill=(150, 20, 20)); d.line([0, y + 169, W, y + 169], fill=(120, 60, 30), width=3)
    return im, p
def c6():
    im, d, p = cell(6, (224, 217, 202)); sun(d, W // 2, 330, 80, MA); ctr(d, 350, "EASTLIGHT", ft("arialbd.ttf", 46), TU, sp=8); ctr(d, 410, "Always something on.", ft("ariali.ttf", 26), MA)
    for r, a in ((96, 90), (90, 60), (101, 40)): d.ellipse([340 - r, 150 - r, 340 + r, 150 + r], outline=(140, 100 + a // 3, 60), width=5)
    return im, p
def c7():
    im, d, p = cell(7, (214, 170, 120)); ctr(d, 30, "KNOT HUT", ft("ariblk.ttf", 74), (96, 46, 22)); d.arc([130, 170, 270, 340], 20, 320, fill=(96, 46, 22), width=26); d.arc([240, 170, 380, 340], 220, 520, fill=(96, 46, 22), width=26); ctr(d, 390, "2 for 1", ft("ariblk.ttf", 90), (170, 40, 30)); ctr(d, 520, "any soft pretzel", ft("arialbd.ttf", 34), (96, 46, 22)); ctr(d, 600, "good until 6/30/96", ft("arial.ttf", 26), (96, 46, 22)); return im, p
def c8():
    im, d, p = cell(8, (120, 176, 196)); d.rectangle([0, 330, W, H], fill=(60, 130, 160)); d.polygon([(0, 480), (W, 420), (W, H), (0, H)], fill=(226, 204, 160)); d.ellipse([330, 90, 440, 200], fill=(244, 220, 150)); d.line([130, 520, 170, 250], fill=(90, 66, 44), width=18)
    for k in range(7): a = k * .9; d.line([170, 250, 170 + 120 * math.cos(a), 250 + 70 * math.sin(a)], fill=(50, 104, 66), width=16)
    ctr(d, 24, "FARAWAY TRAVEL", ft("arialbd.ttf", 48), (250, 246, 236)); ctr(d, 590, "7 nights from $399", ft("georgiab.ttf", 40), (90, 50, 40)); return im, p
def c9():
    im, d, p = cell(9, (238, 232, 214)); f = ft("segoescb.ttf", 58)
    for k, t in enumerate(("Gone to", "say goodbye.", "Back in", "5 minutes.", "", "      - Dee")): d.text((40, 90 + k * 84), t, font=f, fill=(44, 52, 130))
    return im, p
def c10():
    im, d, p = cell(10, (240, 236, 224)); d.rectangle([90, 330, 400, 560], outline=(200, 60, 60), width=9); d.polygon([(80, 335), (245, 200), (410, 335)], outline=(60, 90, 200), width=9); d.ellipse([380, 50, 470, 140], outline=(240, 170, 30), width=12)
    for x, c in ((150, (60, 150, 80)), (250, (150, 60, 160)), (340, (230, 120, 40))): d.ellipse([x - 22, 400, x + 22, 444], outline=c, width=7); d.line([x, 444, x, 520], fill=c, width=7); d.line([x - 30, 470, x + 30, 470], fill=c, width=7)
    ctr(d, 590, "ME AT THE MALL", ft("segoeprb.ttf", 44), (60, 90, 200)); return im, p
def c11():
    im, d, p = cell(11, (206, 200, 186)); lines(d, 24, 30, 240, 650, 11); lines(d, 270, 330, 490, 650, 11); d.rectangle([270, 30, 490, 300], fill=(150, 146, 138)); d.text((284, 44), "FOR LEASE", font=ft("arialbd.ttf", 38), fill=(230, 226, 214)); return im, p
L = [c0(), c1(), c2(), rec(3, "GROOVE ORBIT", [("CASSETTE SGL", 1.49), ("CD LONGBOX", 7.99), ("POSTER", 2.00)]), rec(4, "KNOT HUT", [("PRETZEL SALT", 1.25), ("LEMONADE MD", 1.10)]), c5(), c6(), c7(), c8(), c9(), c10(), c11()]
rng = np.random.default_rng(2)
def cloud(s): n = Image.fromarray((rng.random((max(2, H // s), max(2, W // s))) * 255).astype(np.uint8)).resize((W, H), Image.BICUBIC); return np.asarray(n, float) / 255
for im, p in L:
    a = np.asarray(im, float) / 255; g = a.mean(2, keepdims=True); a = (a * .55 + g * .45) * .82 + .10; n = cloud(170) * .72 + cloud(48) * .22 + cloud(12) * .06; st = np.clip((n - .60) * 9, 0, 1)[..., None]; ed = np.exp(-((n - .605) / .009) ** 2)[..., None]; a = a * (1 - st * np.array([.10, .17, .28])) * (1 - ed * np.array([.16, .24, .32])); a = a * (.86 + .18 * cloud(6)[..., None]); c = int(rng.integers(200, 480)); a[c - 2:c + 1] *= .72; a[c + 1:c + 4] *= 1.12; A.paste(Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8)), p)
os.makedirs("{{FOLDER}}/seats/DECAY/tex", exist_ok=True); A.save("{{FOLDER}}/seats/DECAY/tex/paper.jpg", quality=92); print(A.size)
