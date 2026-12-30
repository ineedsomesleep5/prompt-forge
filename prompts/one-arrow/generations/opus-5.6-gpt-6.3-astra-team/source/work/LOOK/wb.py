"""wb.py dir : share of pure white and of crushed black per frame, worst frames; brightness mean per 20 frames"""
import sys, glob, re, cv2, numpy as np
from concurrent.futures import ThreadPoolExecutor
P = sorted(glob.glob(sys.argv[1] + "/*.png"))
def f(p): i = cv2.imread(p); return int(re.findall(r"\d+", p)[-1]), 100 * (i.min(-1) > 245).mean(), 100 * (i.max(-1) < 10).mean(), i.mean()
with ThreadPoolExecutor(8) as X: R = list(X.map(f, P))
print("white worst", [(a, round(b, 2)) for a, b, _, _ in sorted(R, key=lambda r: -r[1])[:6]]); print("black worst", [(a, round(c, 2)) for a, _, c, _ in sorted(R, key=lambda r: -r[2])[:6]])
print("mean", {a: int(np.mean([m for n, _, _, m in R if a <= n < a + 20])) for a in range(1, 847, 20) if any(a <= n < a + 20 for n, *_ in R)})
