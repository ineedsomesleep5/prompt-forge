"""firsts.py : which finished frames were the FIRST after a worker start, and do they differ from their neighbours? (second difference of the soft picture, against the frames around)"""
import re, os, glob, time, numpy as np, OpenEXR, cv2
from concurrent.futures import ThreadPoolExecutor
L = [l for l in open("tmp/asm_farm.log", encoding="utf-8", errors="ignore") if "starts R" in l]; st = [(re.search(r"\[(\d\d:\d\d:\d\d)\]", l).group(1), re.search(r"starts (R\d\d)", l).group(1)) for l in L if re.search(r"\[(\d\d:\d\d:\d\d)\]", l)]
hs = lambda t: (int(t[:2]) * 3600 + int(t[3:5]) * 60 + int(t[6:]) + 43200) % 86400       # noon = 0, so the night is in order
now = lambda f: hs(time.strftime("%H:%M:%S", time.localtime(os.path.getmtime(f))))
FI = []
for t, s in st:
    if not os.path.exists(f"render/log/{s}.csv"): continue
    r = [l.split(",") for l in open(f"render/log/{s}.csv") if l.count(",") >= 3]; r = [(hs(x[0]), int(x[2])) for x in r if hs(x[0]) >= hs(t)]
    if r: FI.append((s, min(r)[1], t, min(r)[0]))
def rd(s, f):
    p = f"render/frames/{s}/{f:04d}.exr"
    if not os.path.exists(p): return None
    c = {k: v.pixels for q in OpenEXR.File(p, separate_channels=True).parts for k, v in q.channels.items()}; a = np.stack([c["ViewLayer.Combined." + k] for k in "RGB"], 2).astype(np.float32); return cv2.resize(np.clip(a / (a + .35) * 1.35, 0, 1) ** (1 / 2.2) * 255, (192, 108), interpolation=cv2.INTER_AREA)
def one(x):
    s, f, t, tc = x; P = {g: rd(s, g) for g in range(f - 3, f + 4)}; q = {}
    for g in range(f - 2, f + 3):
        if all(P.get(k) is not None for k in (g - 1, g, g + 1)): d = P[g] - (P[g - 1] + P[g + 1]) / 2; q[g] = (round(float(np.abs(d).mean()), 2), round(float(np.percentile(np.abs(cv2.GaussianBlur(d, (0, 0), 4)), 99)), 1))
    p = f"render/frames/{s}/{f:04d}.exr"; same = os.path.exists(p) and abs(now(p) - tc) < 40
    return f"{s} f{f} start {t} still that render: {same} | " + "  ".join(f"{'>' if g == f else ''}{g}: {v[0]}/{v[1]}" for g, v in q.items())
if __name__ == "__main__":
    for r in ThreadPoolExecutor(4).map(one, dict.fromkeys(FI)): print(r)
