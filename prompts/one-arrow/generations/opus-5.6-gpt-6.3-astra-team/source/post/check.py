"""LOOK: numbers of graded pictures against the targets in ref/LOOK.md.  python post/check.py a.png b.png ... | folder   -> one line each, !! = outside
Also prints the biggest brightness step between consecutive pictures (jumps at seams)."""
import sys, os, glob, re, cv2, numpy as np
from concurrent.futures import ThreadPoolExecutor
F = [f for a in sys.argv[1:] for f in (sorted(glob.glob(os.path.join(a, "*.png"))) if os.path.isdir(a) else [a])]
def m(f):
    a = cv2.imread(f); a = cv2.resize(a, (480, 270), interpolation=cv2.INTER_AREA); g = cv2.cvtColor(a, cv2.COLOR_BGR2GRAY); p = [int(v) for v in np.percentile(g, (1, 50, 99))]
    b, gr, r = [a[..., i].astype(np.float32) for i in range(3)]; cool = (b > r + 6) & (g > 40) & (g < 190); bl = float((b[cool] / np.maximum(r[cool], 1)).mean()) if cool.sum() > 200 else 0
    warm = float(((r > b * 1.5) & (r > 110)).mean() * 100); neon = float(((r > 200) & (b < 8)).mean() * 100); return p, float((a.max(-1) >= 250).mean() * 100), bl, warm, neon, g.mean()
with ThreadPoolExecutor(8) as P: R = list(P.map(m, F))
prev = None
for f, (p, clip, bl, warm, neon, mean) in zip(F, R):
    n = int((re.findall(r"\d+", os.path.basename(f)) or [0])[-1]); w = []
    if not 3 <= p[0] <= 24: w.append("black level")
    if not 22 <= p[1] <= 125: w.append("median")
    if p[2] < 90: w.append("no highlight")
    if clip > (10 if 433 <= n <= 552 else 2): w.append("clipped")
    if bl and not 1.1 <= bl <= 1.75: w.append("snow blue")
    if neon > .5: w.append("neon")
    if prev and n - prev[0] == 1 and abs(mean - prev[1]) > 7: w.append(f"JUMP {mean-prev[1]:+.0f}")
    print(f"{os.path.basename(f):28s} p1 {p[0]:3d}  med {p[1]:3d}  p99 {p[2]:3d}  clip {clip:4.1f}%  blue/red {bl:4.2f}  warm {warm:4.1f}%  mean {mean:5.1f}  {'!! ' + ', '.join(w) if w else 'ok'}"); prev = (n, mean)
