"""patched frames against the untouched ones: every pass, whole frame; zero outside the crop"""
import OpenEXR, numpy as np, glob, os
from concurrent.futures import ThreadPoolExecutor
def one(p):
    q = p.replace("frames/", "frames_safe/").replace("\\", "/"); 
    if os.path.samefile(p, q): return None
    A, B = (OpenEXR.File(x, separate_channels=True) for x in (q, p)); a = {k: v.pixels for r in A.parts for k, v in r.channels.items()}; b = {k: v.pixels for r in B.parts for k, v in r.channels.items()}
    if list(a) != list(b) or len(A.parts) != len(B.parts): return p, "CHANNELS DIFFER"
    D = np.zeros((1080, 1920), bool); other = 0
    for k in a:
        d = ~((a[k] == b[k]) | (np.isnan(a[k]) & np.isnan(b[k])))
        if "Combined" in k: D |= d
        else: other += int(d.sum())
    y, x = np.nonzero(D); return p, len(a), "changed box", (int(x.min()), int(y.min()), int(x.max() - x.min() + 1), int(y.max() - y.min() + 1)), "other passes changed", other, os.path.getsize(q), os.path.getsize(p)
if __name__ == "__main__":
    P = [p.replace("\\", "/") for s in ("R10", "R11") for p in sorted(glob.glob(f"render/frames/{s}/[0-9]*.exr"))]
    R = [r for r in ThreadPoolExecutor(6).map(one, P) if r]; print(len(P), "frames,", len(R), "patched"); bad = [r for r in R if r[1] == "CHANNELS DIFFER" or r[5] or r[3][2] > 182 or r[3][3] > 138]; print("BAD", bad); [print(*r) for r in R[::9]]
