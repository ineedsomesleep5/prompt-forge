"""dk_seq.py dir prefix a b : step from frame to frame (upper 45 %), fine detail and brightness, new film beside the kept final frames (same size)"""
import sys, os, numpy as np
from PIL import Image
from concurrent.futures import ThreadPoolExecutor as T
d, p, a, b = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4]); F = "{{FOLDER}}/final/frames/f_%04d.png"; C = [(1543,1551),(1556,1564),(1604,1610),(1675,1681),(1688,1690),(1694,1694),(1698,1699),(1706,1712)]
def ld(f):
    q = os.path.join(d, "%s%04d.png" % (p, f))
    if not os.path.exists(q): return None
    x = Image.open(q).convert("RGB"); y = Image.open(F % f).convert("RGB").resize(x.size, Image.BOX); r = []
    for z in (x, y):
        z = np.asarray(z).astype(np.float32); z = z[:int(len(z)*.45)]; g = z.mean(-1); r.append((z, np.abs(4*g[1:-1, 1:-1]-g[:-2, 1:-1]-g[2:, 1:-1]-g[1:-1, :-2]-g[1:-1, 2:]).mean(), z.mean()))
    return r
with T(6) as ex: L = dict(zip(range(a, b+1), ex.map(ld, range(a, b+1))))
S = {}
for f in range(a, b):
    if L[f] and L[f+1]: S[f+1] = [np.abs(L[f+1][k][0]-L[f][k][0]).mean() for k in (0, 1)]
for f in S:
    n = [S[g][0] for g in range(f-3, f+4) if g in S and g != f]; m = np.median(n); w = any(x <= f <= y+1 for x, y in C); fl = "  <<<" if S[f][0] > 1.35*m+.5 else ""
    print("%d %s step new %5.2f film %5.2f | detail new %5.2f film %5.2f | brightness new %5.1f film %5.1f%s" % (f, "H" if w else " ", *S[f], L[f][0][1], L[f][1][1], L[f][0][2], L[f][1][2], fl))
