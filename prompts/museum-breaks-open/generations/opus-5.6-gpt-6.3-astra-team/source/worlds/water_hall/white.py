"""python white.py <pictures in> <pictures out> <churn pictures> f f f      the churned white water of our own frames 40-44 as a mass in front of the lens
where: edge = height of its torn upper edge (0 = top of the picture, 1 = bottom, below 0 = everything white);  open = the film that starts to run off (the render shows through its holes)"""
import sys, os, numpy as np
from PIL import Image
from numpy.fft import rfft2, irfft2, fftfreq, rfftfreq
I, O, C = sys.argv[1:4]
#        source, mirrored, light, edge, open
T = {31: (38, 0, .86, .90, 0), 32: (39, 0, .86, .87, 0), 33: (40, 0, .86, .84, 0), 34: (41, 0, .85, .82, 0), 35: (42, 0, .84, .80, 0), 36: (43, 0, .83, .77, 0), 1543: (43, 1, .97, -1., 0), 1544: (44, 1, .97, -1., 0), 1715: (39, 0, .78, .84, 0), 1716: (40, 0, .82, .665, 0), 1717: (43, 1, .86, .40, 0), 1718: (44, 0, .84, -1., 0), 1719: (40, 1, .86, .52, 0), 1720: (39, 0, .84, .74, 0)}
CR = {31: .52, 32: .52, 33: .52, 34: .52, 35: .52, 36: .52, 1715: .20, 1716: .16, 1717: .30, 1719: .32, 1720: .40}      # which part of the source
GA = {1715: 1.5, 1716: 1.6, 1717: 2.3, 1718: 2.6, 1719: 2.3, 1720: 1.8}
sm = lambda a, b, x: (lambda u: u*u*(3-2*u))(np.clip((x-a)/(b-a), 0, 1))
def blur(a, s): h, w = a.shape; f = np.exp(-2*np.pi**2*s*s*(fftfreq(2*h)[:, None]**2+rfftfreq(2*w)[None]**2)); b = np.pad(a, ((0, h), (0, w)), mode="symmetric"); return irfft2(rfft2(b)*f, b.shape)[:h, :w].astype(np.float32)
lin = lambda a: np.where(a <= .04045, a/12.92, ((a+.055)/1.055)**2.4); srgb = lambda a: np.where(a <= .0031308, a*12.92, 1.055*np.clip(a, 1e-9, None)**(1/2.4)-.055)
def noise(h, w, seed):
    r = np.random.default_rng(seed); n = np.zeros((h, w), np.float32)
    for k, a in ((5, 1.), (11, .6), (26, .38), (60, .22), (150, .13)): g = r.random((round(k*h/w)+2, k+2)).astype(np.float32)*2-1; n += a*np.asarray(Image.fromarray(g).resize((w, h), Image.BICUBIC))
    return n
for f in map(int, sys.argv[4:]):
    s, m, li, edge, op = T[f]; B = Image.open(I+"/f_%04d.png" % f).convert("RGB"); w, h = B.size; b = lin(np.asarray(B, np.float32)/255); c = Image.open(C+"/f_%04d.png" % s).convert("RGB")
    C0 = c.height
    if edge > 0:      # the mass alone: from the height where it begins in the source (its edge at .56) scaled into the place
        z = max(1-edge+.10, .45); top = CR.get(f, .30); c = c.crop((0, round(top*c.height), c.width, min(c.height, round((top+z)*c.height)))); c = c.resize((w, round(h*c.height/C0)), Image.LANCZOS); K = Image.new("RGB", (w, h)); K.paste(c, (0, h-c.height)); c = K
    c = c.resize((w, h), Image.LANCZOS); c = c.transpose(Image.FLIP_LEFT_RIGHT) if m else c; c = lin(np.asarray(c, np.float32)/255); L = c@np.array((.2126, .7152, .0722), np.float32); g = GA.get(f, 1.)      # g > 1: more contrast (crests stay white, the hollows go down to dark turquoise), for the dark hall of 1715-1720
    if g > 1: Lb = blur(L, w*.006)*.55+L*.45; q = np.clip(Lb/np.percentile(L[L > .02], 97), .02, 1.15); c = c*(q**(g-1))[..., None]; k = (1-sm(.15, .75, q))[..., None]; c = c*(1-k)+k*(c*np.array((.45, 1.02, 1.05), np.float32)+np.array((.001, .012, .013), np.float32))
    c = c*li**2.2*np.array((.94, 1., 1.03), np.float32)
    if edge > 0:
        y = np.linspace(0, 1, h)[:, None]; n = noise(h, w, 31 if f < 100 else f); d = (y-edge)+n*.055; tex = (L-blur(L, w*.012))*1.2; a = sm(-.010, .085, d+tex*.10); r = np.random.default_rng(f)      # torn edge, above it single drops
        up = np.clip(-(d+tex*.10), 0, 1); cl = sm(-.15, .95, noise(h, w, 77 if f < 100 else f+500)); dens = np.exp(-up/.020)*cl*(d < .03); dr = np.zeros((h, w), np.float32); q_ = w/1440.      # drops thrown up from the edge: many fine ones, few larger ones, in tufts
        for size, am in ((.50, .110), (.80, .030), (1.25, .0055), (1.9, .0008)): z_ = max(size*q_, .42); dr = np.maximum(dr, np.clip(blur(((r.random((h, w)) < dens*am)*r.uniform(.35, 1., (h, w))).astype(np.float32), z_)*z_*z_*6.3, 0, 1))
        a = np.maximum(a, dr*.92); col = np.where((a > 0)[..., None], c+li*np.array((.004, .036, .037), np.float32)*np.clip(1-L*2.2, 0, 1)[..., None], c)
    elif op:
        bl = b@np.array((.2126, .7152, .0722), np.float32); a = sm(.12, .34, blur(bl, w*.004)+(L-.55)*.25); col = c
    else: a, col = np.ones((h, w), np.float32), c
    o = b*(1-a[..., None])+col*a[..., None]; os.makedirs(O, exist_ok=True); im = Image.fromarray((np.clip(srgb(o), 0, 1)*255+.5).astype(np.uint8)); im.save(O+"/f_%04d.png" % f); print("WHITE %d from %d  cover %.2f  light %.1f" % (f, s, a.mean(), np.asarray(im, float).mean()))
