"""the beat of the fire in B8, measured from the simulated flames (sum of light of the castle's cards, plus a torch-sized fire for the fast part) -> core/fire_rhythm.json {frame: gain}, mean 1 before the roof falls.
roof fall: world clock, starts f822: flare within .2 s, dies within a second."""
import sys; sys.path.insert(0, "work/FIRE"); import exr
import json, numpy as np; sys.path.insert(0, "core"); import path
from concurrent.futures import ThreadPoolExecutor
def total(n, fr):
    J = json.load(open(f"cache/FIRE/{n}/cards.json"))
    def one(f):
        s = 0.
        for k, d in J.items():
            if str(f) in d: a = exr.read(f"cache/FIRE/{n}/s{k}_{f:04d}.exr"); v = d[str(f)]; s += float(a[..., 3].mean()) * abs(v[4] * v[5])      # A B G R: 3 = R = flame; size in metres
        return s
    with ThreadPoolExecutor(4) as ex: return np.array(list(ex.map(one, fr)))
fr = np.arange(740, 865); g = total("GREAT", fr); print("GREAT", (g / g.mean())[::8].round(3)); fast = None
for n in ("FAR4", "PAL2", "PAL1", "T7", "T8", "HOUSE1"):
    J = json.load(open(f"cache/FIRE/{n}/cards.json")); k = [f for f in fr if any(str(f) in d for d in J.values())]; print(n, len(k), k[:1], k[-1:])
np.save("cache/FIRE/banner_t/great_sum.npy", np.stack((fr, g)))
t = np.array([path.tw(f) for f in fr]); q = total("T7", fr); sm = lambda x, s: np.array([np.sum(x * np.exp(-((t - a) / s) ** 2 / 2)) / np.sum(np.exp(-((t - a) / s) ** 2 / 2)) for a in t]); q = q / sm(q, .5); g = g / np.interp(740, fr, g)
base = g ** 1.6 * (1 + .55 * (q - 1)); base = np.clip(base, .55, 1.6); te = t - path.tw(822); fl = np.where(te > 0, (1 - np.exp(-np.maximum(te, 0) / .10)) * np.exp(-np.maximum(te - .10, 0) / .42), 0); fl = fl * (1 + .35 * (q - 1)); K = {int(f): round(float(v), 4) for f, v in zip(fr, base * (1 + 1.1 * fl))}
json.dump(dict(gain=K, flare={int(f): round(float(v), 4) for f, v in zip(fr, fl)}, note=__doc__), open("core/fire_rhythm.json", "w")); print({f: K[f] for f in range(812, 865, 3)})
