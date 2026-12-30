"""spark2.py f0 f1 out.jpg : one-frame sparkles with the camera move taken out (optical flow to both neighbours), finished frames at 2/3 size, CPU, 3 threads"""
import sys, os, cv2, numpy as np; from concurrent.futures import ThreadPoolExecutor; cv2.setNumThreads(1)
D = "{{FOLDER}}/frames/final/"; a, b, o = int(sys.argv[1]), int(sys.argv[2]), sys.argv[3]; W, H = 1280, 720; X, Y = np.meshgrid(np.arange(W, dtype=np.float32), np.arange(H, dtype=np.float32))
def ld(f): return cv2.resize(cv2.imread(D + f"f{f:04d}.png", 0), (W, H), interpolation=cv2.INTER_AREA)
def one(f):
    if not all(os.path.exists(D + f"f{k:04d}.png") for k in (f - 1, f, f + 1)): return None
    c = ld(f); dis = cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM); g = cv2.GaussianBlur(c.astype(np.float32), (0, 0), 1.2); hi, lo = [], []
    for k in (f - 1, f + 1):
        n = ld(k); fl = dis.calc(c, n, None); w = cv2.GaussianBlur(cv2.remap(n, X + fl[..., 0], Y + fl[..., 1], cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE).astype(np.float32), (0, 0), 1.2); hi.append(cv2.dilate(w, np.ones((5, 5)))); lo.append(cv2.erode(w, np.ones((5, 5))))
    u = np.maximum(g - np.maximum(*hi), np.minimum(*lo) - g); u[:12] = u[-12:] = 0; u[:, :12] = u[:, -12:] = 0; y, x = np.unravel_index(int(u.argmax()), u.shape); return float(u.max()), f, int(x * 1.5), int(y * 1.5), int((u > 10).sum() * 2.25)
with ThreadPoolExecutor(3) as ex: R = [r for r in ex.map(one, range(a + 1, b)) if r]
v = [r[0] for r in R]; print("frames", len(R), "largest spot per frame: median %.1f, p90 %.1f" % (np.median(v), np.percentile(v, 90))); R.sort(reverse=True); T = []
for r in R[:8]: print("%.0f f%04d x%d y%d area %d px" % r)
for r in R[:4]:
    x, y = min(max(r[2], 160), 1760), min(max(r[3], 90), 990); T.append(np.hstack([cv2.resize(cv2.imread(D + f"f{k:04d}.png")[y - 90:y + 90, x - 160:x + 160], (640, 360), interpolation=cv2.INTER_CUBIC) for k in (r[1] - 1, r[1], r[1] + 1)]))
cv2.imwrite(o, np.vstack(T))
