"""join_crop.py <n> x y w h [zoom] [gain] : the same place in frames n-2..n+1, followed by optical flow, side by side"""
import cv2, numpy as np, sys, os
R = "{{FOLDER}}/"; n, x, y, w, h = map(int, sys.argv[1:6]); z = float(sys.argv[6]) if len(sys.argv) > 6 else 2; gain = float(sys.argv[7]) if len(sys.argv) > 7 else 1; F = R + (sys.argv[8] if len(sys.argv) > 8 else "frames/final"); D = cv2.DISOpticalFlow_create(2)
I = {f: cv2.imread(f"{F}/f{f:04d}.png") for f in range(n - 2, n + 2) if os.path.exists(f"{F}/f{f:04d}.png")}; g = {f: cv2.cvtColor(I[f], 6) for f in I}; pos = {n: (x, y)}
def step(a, b, p): fl = D.calc(g[a], g[b], None)[max(0, int(p[1])):int(p[1]) + h, max(0, int(p[0])):int(p[0]) + w].reshape(-1, 2); m = np.median(fl, 0); return p[0] + m[0], p[1] + m[1]
if n - 1 in I: pos[n - 1] = step(n, n - 1, pos[n])
if n - 2 in I and n - 1 in I: pos[n - 2] = step(n - 1, n - 2, pos[n - 1])
if n + 1 in I: pos[n + 1] = step(n, n + 1, pos[n])
c = []
for f in sorted(I): px, py = int(np.clip(round(pos[f][0]), 0, 1920 - w)), int(np.clip(round(pos[f][1]), 0, 1080 - h)); t = np.clip(I[f][py:py + h, px:px + w].astype(float) * gain, 0, 255).astype(np.uint8); t = cv2.resize(t, None, fx=z, fy=z, interpolation=cv2.INTER_CUBIC); cv2.putText(t, f"f{f} {px},{py}", (6, 18), 0, .55, (0, 255, 255), 1); c.append(t); c.append(np.full((t.shape[0], 6, 3), 255, np.uint8))
o = np.hstack(c[:-1]); o = o if w * z < 900 else np.vstack([np.hstack(c[i:i + 3]) for i in range(0, len(c) - 2, 4)]); cv2.imwrite(R + "seats/DECAY/test/joins/crop.png", o); print({f: tuple(round(float(v)) for v in pos[f]) for f in pos}, o.shape)
