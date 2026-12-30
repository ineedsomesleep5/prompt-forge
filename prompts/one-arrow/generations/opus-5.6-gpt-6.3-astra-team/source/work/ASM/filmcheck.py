"""filmcheck.py : render/film complete and right? 846 files, size, passes, NaN, black, each one newer than or equal to its sections"""
import os, glob, json, numpy as np, OpenEXR
from concurrent.futures import ThreadPoolExecutor
S = json.load(open("core/sections.json"))
def one(f):
    p = f"render/film/{f:04d}.exr"
    if not os.path.exists(p): return f, "MISSING", ""
    c = {k: v.pixels for q in OpenEXR.File(p, separate_channels=True).parts for k, v in q.channels.items()}; a = np.stack([c["ViewLayer.Combined." + k] for k in "RGB"], 2).astype(np.float32); bad = []
    if a.shape != (1080, 1920, 3): bad.append(str(a.shape))
    if not np.isfinite(a).all(): bad.append("nan")
    if a.mean() < 1e-3 and f > 12: bad.append("black")
    if ((a[..., 0] > .5) & (a[..., 2] > .5) & (a[..., 1] < .02)).mean() > 1e-4: bad.append("pink")
    k = json.load(open(p + ".src"))
    for s, t, z in k:
        q = f"render/frames/{s}/{f:04d}.exr"
        if not os.path.exists(q) or os.path.getmtime(q) != t: bad.append("old " + s)
    return f, " ".join(bad), "|".join(sorted(x.replace("ViewLayer.", "") for x in c))
with ThreadPoolExecutor(6) as ex: R = list(ex.map(one, range(1, 847)))
B = [r[:2] for r in R if r[1]]; sets = {}
for r in R: sets.setdefault(r[2], []).append(r[0])
print("exr files", len(glob.glob("render/film/*.exr")), "| tmp left", glob.glob("render/film/_tmp*"), "| bad", B[:20]); [print("passes", len(v), "frames", v[0], "..", v[-1], ":", k[:200]) for k, v in sets.items()]
