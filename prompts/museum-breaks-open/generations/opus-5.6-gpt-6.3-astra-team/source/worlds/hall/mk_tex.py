"""damask tile, clean Hokusai canvas (no writing), smudge map  -> tex/"""
import numpy as np, os
from PIL import Image
from scipy import ndimage as nd
O = r"D:\Blender Videos\museum\worlds\hall\tex"; R = r"D:\Blender Videos\museum\reference\paintings"
n = 1024; y, x = np.mgrid[0:2*n, 0:n]/n                                          # tile: 1 wide, 2 high (ogee), half-drop repeat
def motif(x, y):
    """one palmette, centre 0,0; symmetric; about 0.9 wide, 1.5 high"""
    X = np.abs(x); r = np.hypot(X, y*.72); a = np.arctan2(y*.72, X); m = np.zeros_like(x)
    m = np.maximum(m, (r < .10+.035*np.cos(6*a)))                                # heart
    for k, (ang, ln, w) in enumerate([(1.57, .50, .085), (1.02, .44, .075), (.52, .40, .07), (.02, .36, .065), (-.50, .40, .07), (-1.05, .46, .075), (-1.57, .54, .085)]):
        u = X*np.cos(ang)+y*.72*np.sin(ang); v = -X*np.sin(ang)+y*.72*np.cos(ang); t = (u-.13)/(ln-.13); ww = w*np.sin(np.pi*np.clip(t, 0, 1)**.8)*(1-.28*np.abs(np.sin(t*np.pi*4))); b = .035*np.sin(t*3.1)*np.sign(ang-1.56 if ang < 1.5 else 1)*(abs(ang) < 1.5); inside = (t > 0) & (t < 1) & (np.abs(v-b) < ww); vein = (np.abs(v-b) < .007) | (np.abs(np.abs(v-b)-ww*.55) < .004); m = np.where(inside, 1.-1.*vein, m)
    return m
T = np.zeros_like(x)
for cx, cy in ((.5, .5), (0, 1.5), (1, 1.5), (0, -.5), (1, -.5), (.5, 2.5)): T = np.maximum(T, motif(x-cx, y-cy))
for s in (0, .5):                                                                # the ogee band between the palmettes
    c = .25*np.cos(2*np.pi*(y/2.)*1.)
for sgn in (1, -1):
    for off in (0, 1, -1):
        c = .5+off+sgn*(.25+.25*np.cos(np.pi*(y-.5)*1.)) if True else 0; d = np.abs(x-c); T = np.maximum(T, (d < .030)*1.); T = np.where((d < .036) & (d > .030), 0, T); T = np.maximum(T, ((np.hypot(d-.052, ((y*9) % 1-.5)/9) < .017))*1.)
T = nd.gaussian_filter(T.astype(np.float32), .9, mode="wrap"); Image.fromarray((T*255).astype(np.uint8)).save(O+"/damask.png")
im = Image.open(R+"/wave.jpg").convert("RGB"); S = 3840/2324; im = im.crop([int(v*S) for v in (28, 28, 2296, 1565)]); a = np.asarray(im).astype(np.float32); H, W = a.shape[:2]; f = W/(2296-28)
def B(*b): return [int((v-28)*f) for v in b]
for x0, y0, x1, y1 in (B(128, 118, 240, 470), B(58, 270, 128, 520)):               # paint over title and signature with paper from beside it, blended
    w = x1-x0; h = y1-y0; best = a[y0:y1, x1+6:x1+6+w].copy() if x0 > 200 or True else 0
    src = a[y0:y1, x1+int(120*f)-w-4:x1+int(120*f)-4].copy() if False else best; lo_dst = np.linspace(0, 1, w)[None, :, None]; L = nd.gaussian_filter(a[y0:y1, max(0, x0-24):x0-4].mean(1), (30, 0))[:, None]; Rr = nd.gaussian_filter(a[y0:y1, x1+4:x1+24].mean(1), (30, 0))[:, None]
    base = L*(1-lo_dst)+Rr*lo_dst; det = a[int(420*f):int(420*f)+h, int(1560*f):int(1560*f)+w]; det = det-nd.gaussian_filter(det, (9, 9, 0)); a[y0:y1, x0:x1] = base+det
Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).save(O+"/wave_canvas.jpg", quality=95)
r = np.random.default_rng(1); q = sum(nd.gaussian_filter(r.standard_normal((1024, 1024)), s, mode="wrap")*s*k for s, k in ((2, .3), (8, .6), (30, 1), (90, 1.2))); q = (q-q.min())/(q.max()-q.min()); Image.fromarray((q*255).astype(np.uint8)).save(O+"/smudge.png")
P = {"sunflowers": 2400, "starry": 3000, "scream": 2400, "lilies": 2600, "mona": 1600, "pearl": 1600, "kiss": 1800, "babel": 2200, "wanderer": 1600, "temeraire": 2000, "adam": 2800, "lilies2": 1800}
for k, w in P.items():
    i = Image.open(R+"/%s.jpg" % k).convert("RGB"); s = min(1, w/i.width); c = int(min(i.size)*.008); i = i.crop((c, c, i.width-c, i.height-c)); i = i.resize((round(i.width*s), round(i.height*s)), Image.LANCZOS); i.save(O+"/p_%s.jpg" % k, quality=92); print(k, i.size)
