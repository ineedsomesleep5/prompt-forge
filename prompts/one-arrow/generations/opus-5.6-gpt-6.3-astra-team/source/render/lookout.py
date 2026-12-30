"""lookout.py DIR [a-b] [every]: finds broken frames in linear EXRs (ASM): wrong size, NaN, all black, missing texture (magenta), fireflies (single hot pixels). One line per suspicious frame."""
import sys, os, re, glob, time, numpy as np, OpenEXR, cv2; from concurrent.futures import ThreadPoolExecutor
cv2.setNumThreads(1); RING = np.ones((3, 3), np.uint8); RING[1, 1] = 0; T0 = time.time()
d = sys.argv[1]; lo, hi = (map(int, sys.argv[2].split("-")) if len(sys.argv) > 2 else (1, 9999)); st = int(sys.argv[3]) if len(sys.argv) > 3 else 1
P = {int(re.search(r"(\d{4})\.exr$", p)[1]): p for p in glob.glob(d + "/*.exr") if re.search(r"(^|[\\/_])\d{4}\.exr$", p) and "_tmp" not in p}; F = [f for f in sorted(P) if lo <= f <= hi][::st]
def one(f):
    try:
        with OpenEXR.File(P[f], separate_channels=True) as e: c = {k: v.pixels for q in e.parts for k, v in q.channels.items()}
        k = [n for n in c if n[-2:] in (".R", ".G", ".B") and ("Combined" in n)] or [n for n in c if n in ("R", "G", "B")]; k = sorted(k, key=lambda n: "RGB".index(n[-1])); a = np.stack([c[n] for n in k[:3]], -1).astype(np.float32)
    except Exception as x: return f, dict(err=repr(x)[:80])
    bad = int((~np.isfinite(a)).sum()); a = np.nan_to_num(a, posinf=60); r, g, b = a[..., 0], a[..., 1], a[..., 2]; m = (r > .02) & (b > .02) & (g < .25 * np.minimum(r, b)); l = a.max(-1)
    n = cv2.dilate(l, RING); hot = (l > 4 * n + .25); y, x = np.nonzero(m); return f, dict(size=l.shape, bad=bad, mean=float(l.mean()), pink=int(m.sum()), at=(round(float(np.median(x)) / l.shape[1], 2), round(float(np.median(y)) / l.shape[0], 2)) if len(x) else None, fly=int(hot.sum()), ch=len(c))
with ThreadPoolExecutor(12) as ex: R = dict(ex.map(one, F))
S = [r["size"] for r in R.values() if "size" in r]; big = max(set(S), key=S.count) if S else None; n = 0
for f, r in R.items():
    w = [r["err"]] if "err" in r else [t for t in (f"size {r['size']}" * (r["size"] != big), f"{r['bad']} NaN" * (r["bad"] > 0), "BLACK" * (r["mean"] < 2e-4), f"PINK {r['pink']} px at {r['at']}" * (r["pink"] > 3e-5 * big[0] * big[1]), f"{r['fly']} hot pixels" * (r["fly"] > 12)) if t]
    if w: n += 1; print(f, "; ".join(w))
print(f"LOOKOUT {d}: {len(F)} frames, size {big}, {n} suspicious, {time.time()-T0:.0f} s; missing", [f for f in range(F[0], F[-1] + 1, st) if f not in P][:20] if F else "all")
