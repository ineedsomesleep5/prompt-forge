"""f2p.py TAG SCALE STEP R11 [R10 ..]   finished 1080p frames -> small EXRs in render/preview/TAG, so the preview does not render them again (use preview.py --resume)"""
import sys, os, json, glob, numpy as np, cv2, OpenEXR
from concurrent.futures import ThreadPoolExecutor
tag, sc, step = sys.argv[1], float(sys.argv[2]), int(sys.argv[3]); SEC = json.load(open("core/sections.json")); out = f"render/preview/{tag}"; os.makedirs(out, exist_ok=True)
def one(p):
    f = int(os.path.basename(p)[:4]); d = f"{out}/F_{f:04d}.exr"
    if os.path.exists(d): return 0
    with OpenEXR.File(p, separate_channels=True) as e: ch = {k: v.pixels for q in e.parts for k, v in q.channels.items()}; hd = {k: v for k, v in e.parts[0].header.items() if k in ("compression", "type")}
    ch = {k: cv2.resize(v.astype(np.float32), None, fx=sc, fy=sc, interpolation=cv2.INTER_AREA).astype(np.float16 if "Depth" not in k else np.float32) for k, v in ch.items()}
    with OpenEXR.File({"compression": OpenEXR.ZIP_COMPRESSION, "type": OpenEXR.scanlineimage}, ch) as o: o.write(d + ".tmp"); 
    os.replace(d + ".tmp", d); return 1
prev = lambda s: max([v[1] for v in SEC.values() if v[0] < SEC[s][0]] or [0]); J = [p for s in sys.argv[4:] for p in glob.glob(f"render/frames/{s}/[0-9]*.exr") if int(os.path.basename(p)[:4]) > prev(s) and (int(os.path.basename(p)[:4]) - 1) % step == 0]
with ThreadPoolExecutor(6) as ex: print("small frames", sum(ex.map(one, J)), "of", len(J))
