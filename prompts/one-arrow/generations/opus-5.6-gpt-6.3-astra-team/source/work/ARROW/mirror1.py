"""frame 1, ideal flats: preview of the picture in both flats for several framings.  args: u0,v0,zu,zv,vup ...   [set=N] writes framing N into mirror.json"""
import sys, math, json, numpy as np; sys.path.insert(0, 'core'); import arrow as A, cam
from PIL import Image, ImageDraw
im = np.asarray(Image.open('stills/ARROW/mirror_v4.png').convert('RGB')).astype('f4') / 255; H, W = im.shape[:2]; J = json.load(open('work/ARROW/mirror.json')); ed, ex, ey = (np.array(J[k]) for k in ('ed', 'ex', 'ey')); f = 1
e = cam.at(f); T, ro = A.pose(f); T = np.array(T); C = np.array(e['loc']); n = np.array([0, -math.sin(ro), math.cos(ro)]); w = np.array([0, math.cos(ro), math.sin(ro)]); O = [x for x in sys.argv[1:] if ',' in x]; out = []
S, Q = np.meshgrid(np.linspace(0, .078, 1500), np.linspace(0, 1, 420)); hw = .013 * np.clip(S / .055, 0, 1) ** .72 * np.where(S > .06, 1 - .35 * ((S - .06) / .018) ** 2, 1)
for o in O:
    u0, v0, zu, zv, vup = map(float, o.split(',')); a = np.full((620, 1200, 3), (.33, .40, .47), 'f4')
    for sg in (1, -1):
        nn = (n + sg * .2 * w) / math.hypot(1, .2); P = T + S[..., None] * np.array([-1., 0, 0]) + (Q * hw * sg)[..., None] * w; d = P - C; z = d @ np.array(e['dir']); k = e['lens'] / 36; U = .5 + k * (d @ np.array(e['right'])) / z; V = .5 - k * 16 / 9 * (d @ np.array(e['up'])) / z
        I = d / np.linalg.norm(d, axis=-1, keepdims=True); r = I - 2 * (I @ nn)[..., None] * nn; dd = np.maximum(r @ ed, .15); uu = u0 + zu * (r @ ex) / dd; vv = v0 + zv * (r @ ey) / dd + (vup if sg > 0 else 0)
        c = im[np.clip(((1 - vv) * H).astype(int), 0, H - 1), np.clip((uu * W).astype(int), 0, W - 1)]; X = ((U - .6) / .4 * 1200).astype(int); Y = ((V - .42) / .40 * 620).astype(int); m = (X >= 0) & (X < 1200) & (Y >= 0) & (Y < 620); a[Y[m], X[m]] = c[m]; print(o, 'side', sg, 'u %.2f..%.2f v %.2f..%.2f' % (uu.min(), uu.max(), vv.min(), vv.max()))
    out.append(a)
while len(out) % 2: out.append(out[0] * 0)
s = np.concatenate([np.concatenate(out[i:i + 2], 1) for i in range(0, len(out), 2)], 0); q = Image.fromarray((np.clip(s, 0, 1) * 255).astype('u1')); D = ImageDraw.Draw(q); [D.text((i % 2 * 1200 + 8, i // 2 * 620 + 6), str(i) + ': ' + o, fill=(255, 255, 0)) for i, o in enumerate(O)]; q.save('stills/ARROW/m1.png')
for x in sys.argv[1:]:
    if x.startswith('set='): J.update(dict(zip(('u0', 'v0', 'zu', 'zv', 'vup'), map(float, O[int(x[4:])].split(','))))); json.dump(J, open('work/ARROW/mirror.json', 'w'))
