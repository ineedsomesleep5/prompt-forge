"""Do two neighbour sections give the same picture? (ASM)   venv/Scripts/python.exe render/seam.py [R03,R04 ...] [--scale .333] [--spp 32]
Every section renders the middle frame of its overlaps; the two versions of each frame are compared (blocks of 16 px, so noise does not count). Report + pictures: stills/ASM/seam_*.png"""
import sys, os, json, subprocess, argparse
from concurrent.futures import ThreadPoolExecutor
os.environ.setdefault("OPENCV_IO_ENABLE_OPENEXR", "1"); import cv2, numpy as np
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(ROOT); PY = os.path.join(ROOT, "venv", "Scripts", "python.exe")
a = argparse.ArgumentParser(); a.add_argument("sec", nargs="?", default=""); a.add_argument("--scale", default=".333"); a.add_argument("--spp", default="32"); a.add_argument("--compare", action="store_true"); a = a.parse_args()
SEC = json.load(open("core/sections.json")); K = list(SEC); mid = {(K[i], K[i + 1]): (SEC[K[i + 1]][0] + SEC[K[i]][1]) // 2 for i in range(len(K) - 1)}
if a.sec: mid = {k: f for k, f in mid.items() if k[0] in a.sec.split(",") and k[1] in a.sec.split(",")}
out = "render/seam"; os.makedirs(out, exist_ok=True); png = lambda s, f: f"{out}/F_{s}_{f:04d}.png"
def go(s):
    fr = sorted({f for k, f in mid.items() if s in k})
    if fr: subprocess.run([PY, "tools/q.py", "gpu", "--timeout", "400", "--", "--python", "core/film.py", "--", "--sec", "{}-{}".format(*SEC[s]), "--frames", ",".join(map(str, fr)), "--scale", a.scale, "--spp", a.spp, "--out", out, "--tag", s], stdout=open(f"{out}/{s}.log", "w"), stderr=subprocess.STDOUT)
if not a.compare:
    with ThreadPoolExecutor(3) as ex: list(ex.map(go, SEC))
for (s, t), f in mid.items():
    x, y = cv2.imread(png(s, f)), cv2.imread(png(t, f))
    if x is None or y is None: print(f"{s}|{t} f{f}: MISSING picture, see {out}/{s}.log {t}.log"); continue
    h, w = x.shape[:2]; lo = lambda i: cv2.resize(i.astype(np.float32), (w // 16, h // 16), interpolation=cv2.INTER_AREA); d = np.abs(lo(x) - lo(y)).max(-1); j = np.unravel_index(d.argmax(), d.shape); ok = d.mean() < .8 and d.max() < 8
    print(f"{s}|{t} f{f}: mean {d.mean():.2f}  worst block {d.max():.1f} of 255 at x {j[1]/d.shape[1]:.2f} y {j[0]/d.shape[0]:.2f}  {'ok' if ok else '<-- DIFFERENT'}")
    cv2.imwrite(f"stills/ASM/seam_{f:04d}.png", np.hstack([x, y, cv2.applyColorMap(np.clip(cv2.resize(d, (w, h), interpolation=cv2.INTER_NEAREST) * 12, 0, 255).astype(np.uint8), cv2.COLORMAP_INFERNO)]))
