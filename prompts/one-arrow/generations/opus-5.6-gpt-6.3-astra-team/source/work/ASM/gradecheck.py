"""gradecheck.py : render/graded/0001..0846.png : count, size, depth, newer than the film frame, black, level jumps (mean) and one-frame blocks"""
import os, cv2, numpy as np
from concurrent.futures import ThreadPoolExecutor
cv2.setNumThreads(1); F = range(1, 847)
def one(f):
    p = f"render/graded/{f:04d}.png"; e = f"render/film/{f:04d}.exr"
    if not os.path.exists(p): return f, "MISSING", None, 0
    i = cv2.imread(p, cv2.IMREAD_UNCHANGED)
    if i is None: return f, "UNREADABLE", None, 0
    b = [] if i.shape == (1080, 1920, 3) else [str(i.shape)]; b += [str(i.dtype)] if i.dtype != np.uint16 else []; a = i[..., :3].astype(np.float32) / (65535 if i.dtype == np.uint16 else 255) * 255
    if os.path.getmtime(p) < os.path.getmtime(e + ".src"): b.append("older than film")
    return f, " ".join(b), cv2.resize(a, (12, 7), interpolation=cv2.INTER_AREA), float((a.max(2) >= 254.5).mean())
with ThreadPoolExecutor(8) as ex: R = list(ex.map(one, F))
B = [(r[0], r[1]) for r in R if r[1]]; print("graded", sum(r[2] is not None for r in R), "| bad", len(B), B[:12], "| clipped white max", max((round(r[3] * 100, 2), r[0]) for r in R), "%")
A = np.stack([r[2] if r[2] is not None else np.full((7, 12, 3), np.nan, np.float32) for r in R]); m = A.mean((1, 2, 3)); D = A[1:-1] - (A[:-2] + A[2:]) / 2; d = m[1:-1] - (m[:-2] + m[2:]) / 2
print("darkest", [(int(i) + 1, round(float(m[i]), 1)) for i in np.argsort(m)[:3]], "| level jumps", sorted([(round(float(x), 2), i + 2) for i, x in enumerate(d) if abs(x) > 1.2], key=lambda t: -abs(t[0]))[:14]); o = []
for i in range(len(D)):
    j = [k for k in range(max(0, i - 7), min(len(D), i + 8)) if abs(k - i) > 1]; u = np.nanmedian(np.abs(D[j]), 0) * 1.5 + .5; q = np.abs(D[i]) / u; n = int(((q.max(2) > 6) & (np.abs(D[i]).max(2) > 2.5)).sum()); o.append((n, i + 2))
s = {f for n, f in o if n > 3}; print("lone (no neighbour frame marked):", [(n, f) for n, f in o if n > 3 and f - 1 not in s and f + 1 not in s])
