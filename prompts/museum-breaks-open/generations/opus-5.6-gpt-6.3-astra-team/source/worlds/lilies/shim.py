"""python -B shim.py a.png b.png : does fine detail shimmer between two neighbouring frames? finds the shift of each block by phase correlation (any size up to 40 px), then compares after shifting; prints left over / contrast per region"""
import sys, numpy as np; from PIL import Image
a, b = [np.asarray(Image.open(p).convert("L"), "f")/255 for p in sys.argv[1:3]]; B = 160; w = np.hanning(B)[:, None]*np.hanning(B)[None]; H, W = a.shape; out = []
for y in range(40, H-B-40, 170):
    for x in range(40, W-B-40, 170):
        p, q = a[y:y+B, x:x+B], b[y:y+B, x:x+B]; F = np.fft.rfft2((p-p.mean())*w)*np.conj(np.fft.rfft2((q-q.mean())*w)); c = np.fft.irfft2(F/(np.abs(F)+1e-6), (B, B)); dy, dx = np.unravel_index(c.argmax(), c.shape); dy, dx = [(-(d if d < B/2 else d-B)) for d in (dy, dx)]
        if max(abs(dy), abs(dx)) > 40: out.append((9, x, y, dx, dy, p.std())); continue
        best = 9; k = 30
        for ey in (-1, 0, 1):
            for ex in (-1, 0, 1): best = min(best, float(np.abs(p[k:-k, k:-k]-b[y+dy+ey+k:y+dy+ey+B-k, x+dx+ex+k:x+dx+ex+B-k]).mean()))
        out.append((best, x, y, dx, dy, float(p.std())))
ok = [o for o in out if o[0] < 9]; r = np.array([o[0]/max(o[5], .02) for o in ok]); print("blocks", len(out), "matched", len(ok), "| left over: median %.3f 90%% %.3f | relative to contrast: median %.2f 90%% %.2f" % (np.median([o[0] for o in ok]), np.percentile([o[0] for o in ok], 90), np.median(r), np.percentile(r, 90)))
print("typical shift", np.median([o[3] for o in ok]), np.median([o[4] for o in ok])); [print("x %4d y %4d shift %3d %3d left %.3f contrast %.3f" % (o[1], o[2], o[3], o[4], o[0], o[5])) for o in sorted(ok, reverse=True)[:6]]
