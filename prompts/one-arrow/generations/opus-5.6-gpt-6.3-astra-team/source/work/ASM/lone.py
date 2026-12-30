"""lone.py R05 .. : patches that are in ONE frame only. Neighbours are moved onto the frame (optical flow), what neither of them explains is soft-filtered and compared with the frames around"""
import sys, os, numpy as np, OpenEXR, cv2, json
from concurrent.futures import ThreadPoolExecutor
S = json.load(open("core/sections.json")); W, H = 640, 360; cv2.setNumThreads(1)
def rd(s, f):
    p = f"render/frames/{s}/{f:04d}.exr"
    if not os.path.exists(p): return None
    c = {k: v.pixels for q in OpenEXR.File(p, separate_channels=True).parts for k, v in q.channels.items() if "Combined" in k}; a = np.stack([c["ViewLayer.Combined." + k] for k in "BGR"], 2).astype(np.float32); return cv2.resize(np.clip(a / (a + .35) * 1.35, 0, 1) ** (1 / 2.2) * 255, (W, H), interpolation=cv2.INTER_AREA)
gx, gy = np.meshgrid(np.arange(W, dtype=np.float32), np.arange(H, dtype=np.float32))
def warp(a, b):                                   # b moved onto a
    g = [cv2.cvtColor(x.astype(np.uint8), cv2.COLOR_BGR2GRAY) for x in (a, b)]; fl = cv2.DISOpticalFlow_create(1).calc(g[0], g[1], None); return cv2.remap(b, gx + fl[..., 0], gy + fl[..., 1], cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
def res(P, f):
    if P.get(f - 1) is None or P.get(f + 1) is None or P.get(f) is None: return None
    d = [cv2.GaussianBlur(P[f] - warp(P[f], P[k]), (0, 0), 7) for k in (f - 1, f + 1)]; same = (np.sign(d[0]) == np.sign(d[1])); m = (np.minimum(np.abs(d[0]), np.abs(d[1])) * same).max(2); return m
for s in sys.argv[1:]:
    lo, hi = S[s]; F = list(range(lo, hi + 1))
    with ThreadPoolExecutor(5) as ex: P = dict(zip(F, ex.map(lambda f: rd(s, f), F))); M = dict(zip(F, ex.map(lambda f: res(P, f), F)))
    v = {f: float(np.sqrt((m ** 2).mean())) for f, m in M.items() if m is not None}; o = []
    for f in v:
        n = [v[g] for g in range(f - 5, f + 6) if g in v and g != f]; k = v[f] / (np.median(n) + .15); o.append((round(k, 2), f, round(v[f], 2)))
    print(s, "most lonely frames (times the frames around, frame, size):", sorted(o)[::-1][:5], flush=True)
