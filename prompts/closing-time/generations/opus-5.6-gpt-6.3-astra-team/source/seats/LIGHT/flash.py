"""flash check on a frame sequence: flash.py dir first last [ext]. Counts luminance swings the way broadcast rules do: a flash = a pair of opposing changes of 10% or more of
full scale (relative luminance) where the darker state is below 0.80, on more than a quarter of the picture. Prints the worst second and a plot"""
import sys, os, cv2, numpy as np
d, a, b = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]); X = []; V = cv2.VideoCapture(d) if d.endswith('.mp4') else None
if V: V.set(cv2.CAP_PROP_POS_FRAMES, a - 1)
for f in range(a, b + 1):
    if V: im = V.read()[1]
    else:
        p = [q for q in (f"{d}/f{f:04d}.png", f"{d}/f{f:04d}.jpg", f"{d}/base_f{f:04d}.png") if os.path.exists(q)]
        if not p: raise SystemExit(f"missing frame {f}")
        im = cv2.imread(p[0])
    i = cv2.resize(im, (64, 36), interpolation=cv2.INTER_AREA).astype(float) / 255; lin = np.where(i <= .04045, i / 12.92, ((i + .055) / 1.055) ** 2.4); X.append(lin @ [.0722, .7152, .2126])
X = np.array(X); n = len(X); T = np.zeros((n, *X.shape[1:]), int)                   # +1 / -1 at the moment a cell completes a 0.10 swing
ext = X[0].copy(); dirn = np.zeros(X.shape[1:], int)
for k in range(1, n):
    up, dn = X[k] - ext >= .10, ext - X[k] >= .10; T[k][up & (dirn <= 0)] = 1; T[k][dn & (dirn >= 0)] = -1; dirn = np.where(up, 1, np.where(dn, -1, dirn)); ext = np.where(up | dn, X[k], np.where(dirn > 0, np.maximum(ext, X[k]), np.where(dirn < 0, np.minimum(ext, X[k]), ext)))
ch = [(np.abs(T[k:k + 24]) > 0).sum(0) / 2 for k in range(0, max(n - 23, 1))]; area = [(c >= 3).mean() for c in ch]; k = int(np.argmax(area)); m = X.mean((1, 2)); g = np.diff(m)
print(f"worst second starts at frame {a + k}: {100 * area[k]:.1f}% of the picture has 3 or more flashes (limit: 25%)"); print("mean luminance %.3f..%.3f, biggest one-frame jump %+.3f at f%d" % (m.min(), m.max(), g[np.abs(g).argmax()], a + 1 + np.abs(g).argmax()))
# second measure: only what brightens or darkens TOGETHER (broadcast rule: concurrent area over a quarter of the picture). Moving stripes such as escalator steps swing every spot, but not at the same time
W = 3; up = np.array([(T[max(k - W + 1, 0):k + 1] > 0).any(0).mean() for k in range(n)]); dn = np.array([(T[max(k - W + 1, 0):k + 1] < 0).any(0).mean() for k in range(n)]); ev = []
for k in range(n):
    s_ = 1 if up[k] >= .25 and up[k] > 2 * dn[k] else -1 if dn[k] >= .25 and dn[k] > 2 * up[k] else 0
    if s_ and (not ev or ev[-1][1] != s_): ev.append((k, s_))
pairs = [sum(1 for i in range(1, len(ev)) if k <= ev[i - 1][0] and ev[i][0] < k + 24) / 2 for k in range(max(n - 23, 1))]; j = int(np.argmax(pairs))
print(f"together: at most {pairs[j]:.1f} flashes in one second over a quarter of the picture (limit: 3), from frame {a + j}; swings at {[(a + k, 'up' if q > 0 else 'down') for k, q in ev][:14]}; largest area at once {100 * max(up.max(), dn.max()):.0f}%")
