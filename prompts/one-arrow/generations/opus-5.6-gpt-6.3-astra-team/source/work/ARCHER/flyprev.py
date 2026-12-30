"""numpy look at the flying frost: python work/ARCHER/flyprev.py out.png f f f   (reads fly.npz)"""
import sys, os, numpy as np, cv2; sys.path.insert(0, 'core'); import cam, path
Z = np.load('work/ARCHER/fly.npz'); W, H = 1280, 720; out = []
def pos(k, f):
    g = lambda n: Z[k + '_' + n]; t = path.tw(f) - g('t0'); on = t > 0; t = np.maximum(t, 0); dr = g('drag'); e = (1 - np.exp(-dr * t)) / dr; vt = g('wind').copy(); vt[:, 2] -= 9.81 / dr; return (g('p0') + (g('v0') - vt) * e[:, None] + vt * t[:, None])[on], g('size')[on, 0]
def proj(P, f):
    d = cam.at(f); q = np.array(d['quat']) if 'quat' in d else None; w, x, y, z = q; R = np.array([[1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)], [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)], [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]])
    c = (P - np.array(d['loc'])) @ R; dep = -c[:, 2]; k = d['lens'] / 36 * W; return W / 2 + c[:, 0] / dep * k, H / 2 - c[:, 1] / dep * k, dep, k
for f in map(int, sys.argv[2:]):
    I = np.zeros((H, W), np.float32); sh = cam.at(f)['shutter']
    for s in np.linspace(-.5, .5, 5):
        for k, a in (('powder', 1.), ('grain', 1.6), ('lump', 1.)):
            P, S = pos(k, f + s * sh); x, y, d, kk = proj(P, f + s * sh); ok = (d > .1) & (x > 1) & (x < W - 2) & (y > 1) & (y < H - 2); np.add.at(I, (y[ok].astype(int), x[ok].astype(int)), a * np.minimum(3.14 * .5 * (S[ok] / d[ok] * kk) ** 2, 4.) / 5)
    v = np.clip(1 - np.exp(-I * 1.0), 0, 1); base = np.float32([70, 55, 42]); im = base + v[..., None] * (np.float32([250, 238, 220]) - base); im = im.clip(0, 255).astype(np.uint8).copy(); cv2.putText(im, f'f{f}', (20, 40), 0, 1, (200, 200, 200), 2); out.append(im)
while len(out) % 2: out.append(np.zeros_like(out[0]))
cv2.imwrite(sys.argv[1], np.vstack([np.hstack(out[i:i + 2]) for i in range(0, len(out), 2)]))
