"""lone2.py R05 .. : one-frame jumps of brightness/colour in blocks of the picture (12 x 7): second difference against the block's own unrest in the frames around. Control: R05 f409"""
import sys, numpy as np, OpenEXR, cv2, json, os
from concurrent.futures import ThreadPoolExecutor
S = json.load(open("core/sections.json"))
def rd(x):
    s, f = x; p = f"render/frames/{s}/{f:04d}.exr"
    if not os.path.exists(p): return np.full((7, 12, 3), np.nan, np.float32)
    c = {k: v.pixels for q in OpenEXR.File(p, separate_channels=True).parts for k, v in q.channels.items() if "Combined" in k}; a = np.stack([c["ViewLayer.Combined." + k] for k in "RGB"], 2).astype(np.float32); return cv2.resize(np.clip(a / (a + .35) * 1.35, 0, 1) ** (1 / 2.2) * 255, (12, 7), interpolation=cv2.INTER_AREA)
for s in sys.argv[1:]:
    lo, hi = S[s]; F = list(range(lo, hi + 1))
    with ThreadPoolExecutor(5) as ex: A = np.stack(list(ex.map(rd, [(s, f) for f in F])))
    D = A[1:-1] - (A[:-2] + A[2:]) / 2; o = []                       # frame lo+1 ..
    for i in range(len(D)):
        j = [k for k in range(max(0, i - 7), min(len(D), i + 8)) if abs(k - i) > 1]; u = np.nanmedian(np.abs(D[j]), 0) * 1.5 + .5; q = np.abs(D[i]) / u; b = (q.max(2) > 6) & (np.abs(D[i]).max(2) > 2.5); o.append((int(b.sum()), round(float(np.nanmax(q)), 1), lo + 1 + i, [tuple(int(v) for v in x[::-1]) for x in np.argwhere(b)[:4]]))
    print(s, "frames with lone blocks (blocks, strength, frame, where col/row of 12x7):", [x for x in sorted(o)[::-1] if x[0] > 0][:12], flush=True)
