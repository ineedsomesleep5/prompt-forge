"""python seats/o1/freeze.py <tag>   copies everything the master scene needs to frozen/<tag>/ (same folder layout, so it runs from there), writes HASHES.txt"""
import os, sys, shutil, hashlib, time, json
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import numpy as np
ROOT = Path(__file__).resolve().parents[2]; tag = sys.argv[1]; dst = ROOT / "frozen" / tag
assert not dst.exists(), f"{dst} exists already"
SKIP = {"tests", "test", "lab", "proof", "look", "review", "__pycache__", "audio_qc", "benchmark", "stage", "old", "cache", "tmp"}; n = 0; size = 0; H = []
def take(p):                # O2 never rewrites a cache version, so those big files become hard links and need no disk space
    global n, size
    q = dst / p.relative_to(ROOT); q.parent.mkdir(parents=True, exist_ok=True); (os.link if "cache" in p.parts and p.name != "current.json" else shutil.copy2)(p, q); n += 1; size += p.stat().st_size; H.append(f"{hashlib.md5(q.read_bytes()).hexdigest()}  {p.relative_to(ROOT).as_posix()}")
todo = []
for top in ("common", "layout", "seats/a1", "seats/a2", "seats/o1", "seats/o2", "seats/o3"):
    for p in sorted((ROOT / top).rglob("*")):
        r = p.relative_to(ROOT / top)
        if p.is_file() and not (set(r.parts[:-1]) & SKIP) and not any(x.startswith("approved") for x in r.parts) and p.suffix not in (".log", ".blend1", ".md", ".mp4") and not p.name.startswith("_"): todo.append(p)
CA = ROOT / "seats/o2/cache"; cur = CA / "current.json"; names = json.loads(cur.read_text()); was = dict(names)
def match():
    """newest fall, metal and burst that belong to the same table (O2 publishes them one after the other, so current.json can be mixed for some minutes)"""
    at = lambda d: d.name.split("_")[1]; ls = lambda k, need: sorted(d for d in CA.glob(k + "_[0-9]*") if all((d / x).exists() for x in need))
    falls = ls("fall", ("pieces.npz", "fall.npz", "fall_q.npy")); metals = ls("metal", ("metal.npz",)); bursts = ls("burst", ("burst.npz", "shards.npz", "burst_q.npy", "shards_q.npy"))
    try:
        if len(np.load(CA / names["fall"] / "pieces.npz")["kind"]) == len(np.load(CA / names["burst"] / "burst.npz")["toff"]) and (CA / names["metal"] / "metal.npz").exists(): return names          # since 08:09 O2 publishes complete sets in one step
    except Exception as e: print("current.json not usable:", e)
    for i in range(len(falls) - 1, -1, -1):
        n = len(np.load(falls[i] / "pieces.npz")["kind"]); lo, hi = at(falls[i]), at(falls[i + 1]) if i + 1 < len(falls) else "999999"
        m = [d for d in metals if lo <= at(d) < hi]; b = [d for d in bursts if lo <= at(d) < hi and len(np.load(d / "burst.npz")["toff"]) == n]
        if m and b: return dict(names, fall=falls[i].name, metal=m[-1].name, burst=b[-1].name)
    raise SystemExit("no matching set of caches")
names = match(); print("caches", names, "" if names == was else f"   (current.json says {was}, mixed, not used)")
names = {k: v for k, v in names.items() if not k.endswith("q")}      # without O2s quick trials
for v in names.values(): todo += sorted(x for x in (ROOT / "seats/o2/cache" / v).rglob("*") if x.is_file())
with ThreadPoolExecutor(8) as ex: list(ex.map(take, todo))
q = dst / "seats/o2/cache/current.json"; q.write_text(json.dumps(names)); H.append(f"{hashlib.md5(q.read_bytes()).hexdigest()}  seats/o2/cache/current.json")
H.sort(key=lambda x: x.split("  ")[1])
(dst / "HASHES.txt").write_text("\n".join(H)); print(f"frozen/{tag}: {n} files, {size / 1e6:.0f} MB, {time.strftime('%H:%M:%S')}")
