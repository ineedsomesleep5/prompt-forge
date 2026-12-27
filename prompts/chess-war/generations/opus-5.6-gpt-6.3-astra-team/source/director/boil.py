r"""does anything boil, crawl or flash from frame to frame? python director/boil.py <dir> [--w 540]
For three frames in a row the two outer ones are moved onto the middle one (optical flow). Where the outer two agree with each other but the middle one differs, it flickers.
Prints per world: mean flicker, 99.9 % value, worst 27 px block with its place (0-255), and saves boil_<first frame>.jpg: middle frame + flicker x10 of the worst triple."""
import sys, os, re, argparse, collections, numpy as np, cv2
a = argparse.ArgumentParser(); a.add_argument("dir"); a.add_argument("--w", type=int, default=540); o = a.parse_args(); cv2.setNumThreads(6)
F = {int(m[1]): os.path.join(o.dir, f) for f in os.listdir(o.dir) if (m := re.match(r"[a-z]+_(\d+)\.png$", f))}; W, H = o.w, o.w*5//4
im = {n: cv2.resize(cv2.imdecode(np.fromfile(p, np.uint8), 1), (W, H), interpolation=cv2.INTER_AREA) for n, p in F.items()}
dis = cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM); gx, gy = np.meshgrid(np.arange(W, dtype=np.float32), np.arange(H, dtype=np.float32)); g = {n: cv2.cvtColor(i, cv2.COLOR_BGR2GRAY) for n, i in im.items()}
def onto(n, m): f = dis.calc(g[n], g[m], None); return cv2.remap(im[m], gx+f[..., 0], gy+f[..., 1], cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE).astype(np.float32)
runs = []
for n in sorted(F):
    if runs and n == runs[-1][-1]+1: runs[-1].append(n)
    else: runs.append([n])
for r in runs:
    if len(r) < 3: continue
    best = None; M = []
    for n in r[1:-1]:
        p, q, c = onto(n, n-1), onto(n, n+1), im[n].astype(np.float32); d = np.abs(c-(p+q)/2).max(2); d[np.abs(p-q).max(2) > 5] = 0; h, w = H//27*27, W//27*27; b = d[:h, :w].reshape(h//27, 27, w//27, 27).mean((1, 3)); j = np.unravel_index(b.argmax(), b.shape)
        v = (b.max(), d.mean(), np.percentile(d, 99.9), n, j[1]*27, j[0]*27, d); M.append(d.mean()); best = v if best is None or v[0] > best[0] else best
    x, y = best[4], best[5]; e = cv2.cvtColor(np.clip(best[6]*10, 0, 255).astype(np.uint8), cv2.COLOR_GRAY2BGR); t = im[best[3]].copy(); [cv2.rectangle(i, (x, y), (x+27, y+27), (0, 255, 255), 1) for i in (t, e)]; cv2.imencode(".jpg", np.hstack([t, e]))[1].tofile(os.path.join(o.dir, "boil_%04d.jpg" % r[0]))
    print("%4d-%-4d mean %.2f  p99.9 %.1f  worst block %.1f at %d,%d in f%d (at %d px)  %s" % (r[0], r[-1], np.mean(M), best[2], best[0], x, y, best[3], W, "PASS" if best[0] < 6 and np.mean(M) < 1.2 else "LOOK"))
