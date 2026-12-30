"""Sections -> one continuous film sequence (ASM).   venv/Scripts/python.exe render/join.py [--in render/frames] [--out render/film] [--status]
render/frames/R01/0118.exr + R02/0118.exr -> render/film/0118.exr : overlap frames are cross-faded in linear light BEFORE the grade; all others are hard links (no disk space).
Only what is new or changed is written, so run it as often as you like. While only one of the two sections has a frame, that one is used."""
import sys, os, json, glob, argparse, numpy as np
from concurrent.futures import ThreadPoolExecutor
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(ROOT)
a = argparse.ArgumentParser(); a.add_argument("--in", dest="src", default="render/frames"); a.add_argument("--out", default="render/film"); a.add_argument("--status", action="store_true"); a = a.parse_args()
SEC = json.load(open("core/sections.json")); os.makedirs(a.out, exist_ok=True); p = lambda s, f: f"{a.src}/{s}/{f:04d}.exr"
SKIP = {("R05", 409)}          # first frame after a worker start: ground patch lit differently for this one frame; R04 has the right f409 (ASM 02:58)
def weight(s, f):
    """0..1 share of section s at frame f: ramps over its overlaps, the shares of both neighbours add up to 1"""
    lo, hi = SEC[s]; w = 1.
    for t, (x, y) in SEC.items():
        if t == s: continue
        if x < lo <= y and f <= y: w = min(w, (f - lo + 1) / (y - lo + 2))          # t comes before s
        if x <= hi < y and f >= x: w = min(w, (hi - f + 1) / (hi - x + 2))          # t comes after s
    return w
def do(f):
    have = [s for s, (x, y) in SEC.items() if x <= f <= y and (s, f) not in SKIP and os.path.exists(p(s, f))]; out = f"{a.out}/{f:04d}.exr"
    if not have: return "missing"
    kind = "blend" if len(have) == 2 else "single"; note = out + ".src"; key = json.dumps([[s, os.path.getmtime(p(s, f)), os.path.getsize(p(s, f))] for s in have])
    if os.path.exists(out) and os.path.exists(note) and open(note).read() == key: return kind
    tmp = f"{a.out}/_tmp_{f:04d}.exr"
    if os.path.exists(tmp): os.remove(tmp)
    if kind == "single": os.link(p(have[0], f), tmp)
    else:
        import OpenEXR
        A, B = (OpenEXR.File(p(s, f), separate_channels=True) for s in have); w = weight(have[0], f)
        if w < .5: A, B, w = B, A, 1 - w            # Depth is never averaged: it comes whole from the section with the larger share
        cb = {k: v for q in B.parts for k, v in q.channels.items()}
        for q in A.parts:
            for k, v in q.channels.items():
                if "depth" in k.lower(): continue
                v.pixels = (np.nan_to_num(v.pixels.astype(np.float32), posinf=1e4) * w + np.nan_to_num(cb[k].pixels.astype(np.float32), posinf=1e4) * (1 - w)).astype(v.pixels.dtype)
        A.write(tmp)
    os.replace(tmp, out); open(note, "w").write(key); return kind
if __name__ == "__main__":
    for i in range(len(SEC) - 1):
        s, t = list(SEC)[i:i + 2]; assert all(abs(weight(s, f) + weight(t, f) - 1) < 1e-9 for f in range(SEC[t][0], SEC[s][1] + 1)), (s, t)
    if a.status: r = ["blend" if sum(os.path.exists(p(s, f)) for s in SEC if SEC[s][0] <= f <= SEC[s][1]) == 2 else "single" if any(os.path.exists(p(s, f)) for s in SEC) else "missing" for f in range(1, 847)]
    else:
        with ThreadPoolExecutor(6) as ex: r = list(ex.map(do, range(1, 847)))
    miss = [i + 1 for i, k in enumerate(r) if k == "missing"]; print(f"film frames: {r.count('single')} single, {r.count('blend')} blended, {len(miss)} missing", (miss[:12] + ["..."]) if len(miss) > 12 else miss)
