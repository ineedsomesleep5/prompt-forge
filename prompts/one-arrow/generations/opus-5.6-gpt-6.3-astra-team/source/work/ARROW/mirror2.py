"""last shot (B7/B8): the burning field in the upper, dark flat of the scarred blade.  args: u0 v0 zu zv gain [write]   -> stills/ARROW/m2.png, work/ARROW/mirror2.json"""
import sys, math, json, numpy as np; sys.path.insert(0, 'core'); import arrow as A, cam
from PIL import Image
u0, v0, zu, zv, gain = map(float, sys.argv[1:6]); im = np.asarray(Image.open('stills/ARROW/mirror_v4.png').convert('RGB')).astype('f4') / 255; H, W = im.shape[:2]
def geo(f, sg=-1):
    e = cam.at(f); T, ro = A.pose(f); T = np.array(T); C = np.array(e['loc']); n = np.array([0, -math.sin(ro), math.cos(ro)]); w = np.array([0, math.cos(ro), math.sin(ro)])
    if n @ (C - T) < 0: n = -n
    nn = (n + sg * .2 * w) / math.hypot(1, .2); return e, T, C, w * sg, nn
e, T, C, w, nn = geo(812); R = lambda v: v - 2 * (v @ nn)[..., None] * nn if v.ndim > 1 else v - 2 * (v @ nn) * nn
p = T + np.array([-.030, 0, 0]) + w * .005; I = (p - C) / np.linalg.norm(p - C); up = np.array(e['up']); ed = R(I); ey = R(up - (up @ I) * I); ey /= np.linalg.norm(ey); ex = np.cross(ey, ed); ex *= np.sign(ex @ R(np.array(e['right'])))
out = []
for f in (776, 801, 816, 838):
    e, T, C, w, nn = geo(f); a = np.full((540, 960, 3), .12, 'f4'); S, Q = np.meshgrid(np.linspace(0, .08, 900), np.linspace(0, 1, 260)); hw = .013 * np.clip(S / .055, 0, 1) ** .85
    P = T + S[..., None] * np.array([-1., 0, 0]) + (Q * hw)[..., None] * w; d = P - C; z = d @ np.array(e['dir']); k = e['lens'] / 36; U = .5 + k * (d @ np.array(e['right'])) / z; V = .5 - k * 16 / 9 * (d @ np.array(e['up'])) / z
    I = d / np.linalg.norm(d, axis=-1, keepdims=True); r = I - 2 * (I @ nn)[..., None] * nn; dd = np.maximum(r @ ed, .15); uu = u0 + zu * (r @ ex) / dd; vv = v0 + zv * (r @ ey) / dd
    c = im[np.clip(((1 - vv) * H).astype(int), 0, H - 1), np.clip((uu * W).astype(int), 0, W - 1)] * gain; m = (U > 0) & (U < 1) & (V > 0) & (V < 1); a[(V[m] * 539).astype(int), (U[m] * 959).astype(int)] = c[m]; out.append(a)
    print(f, 'u %.2f..%.2f v %.2f..%.2f' % (uu[m].min(), uu[m].max(), vv[m].min(), vv[m].max()))
s = np.concatenate([np.concatenate(out[:2], 1), np.concatenate(out[2:], 1)], 0); Image.fromarray((np.clip(s, 0, 1) * 255).astype('u1')).save('stills/ARROW/m2.png')
if 'write' in sys.argv: json.dump(dict(ed=ed.tolist(), ex=ex.tolist(), ey=ey.tolist(), u0=u0, v0=v0, zu=zu, zv=zv, gain=gain), open('work/ARROW/mirror2.json', 'w'))
