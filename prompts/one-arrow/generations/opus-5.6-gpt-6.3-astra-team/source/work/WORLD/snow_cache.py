"""makes the flake cache without Blender's renderer: q.py cpu -- --python work/WORLD/snow_cache.py"""
import sys, time; sys.path.insert(0, "core"); from common import *
import film, snow
S = film.Film([1, 400, 830], None, {}); t = time.time(); D = snow.flakes(S); print("CACHE", round(time.time() - t, 1), {k: len(v) for k, v in D.items() if k.endswith("_p")})
import numpy as np
for k in ("near", "mid", "far"): print(k, "tube left", int(snow._tube(S, D[k + "_p"], D[k + "_v"], .08).sum()), "size p50 p90 max", np.percentile(D[k + "_s"], (50, 90, 100)).round(4))
