"""seamfinal.py : every overlap with the FINISHED frames of both sections: mean / 99.9 % / worst area difference in display values (of 255)"""
import json, os, numpy as np, OpenEXR, cv2
from concurrent.futures import ThreadPoolExecutor
S = json.load(open("core/sections.json")); K = list(S)
def rd(s, f):
    p = f"render/frames/{s}/{f:04d}.exr"
    if not os.path.exists(p): return None
    c = {k: v.pixels for q in OpenEXR.File(p, separate_channels=True).parts for k, v in q.channels.items()}; a = np.stack([c["ViewLayer.Combined." + k] for k in "RGB"], 2).astype(np.float32); return np.clip(a / (a + .35) * 1.35, 0, 1) ** (1 / 2.2) * 255
def one(x):
    s, t, f = x; a, b = rd(s, f), rd(t, f)
    if a is None or b is None: return f"{s}|{t} f{f} -"
    d = cv2.GaussianBlur(a - b, (0, 0), 12); return f"{s}|{t} f{f} mean {np.abs(a-b).mean():.2f} level {(a.mean((0,1))-b.mean((0,1))).round(2)} worst soft area {np.abs(d).max():.1f} at {np.unravel_index(np.abs(d).max(2).argmax(), d.shape[:2])[::-1]}"
X = [(s, t, f) for s, t in zip(K, K[1:]) for f in range(S[t][0], S[s][1] + 1)]
for r in ThreadPoolExecutor(4).map(one, X):
    if not r.endswith("-"): print(r)
