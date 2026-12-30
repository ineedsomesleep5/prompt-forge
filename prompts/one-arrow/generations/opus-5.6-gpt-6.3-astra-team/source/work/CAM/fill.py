"""fills single missing frames between two rendered ones with dense optical flow (preview only).  fill.py DIR"""
import sys, os, re, glob, cv2, numpy as np
from concurrent.futures import ThreadPoolExecutor
d = sys.argv[1]; have = {int(re.findall(r"\d+", os.path.basename(p))[-1]): p for p in glob.glob(d + "/F_*.png")}; cv2.setNumThreads(1)
def one(f):
    a, b = cv2.imread(have[f - 1]), cv2.imread(have[f + 1]); ga, gb = (cv2.createCLAHE(3., (8, 8)).apply(cv2.cvtColor(x, cv2.COLOR_BGR2GRAY)) for x in (a, b)); D = cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM); D.setUseSpatialPropagation(True)
    fw, bw = D.calc(ga, gb, None), D.calc(gb, ga, None); h, w = ga.shape; X, Y = np.meshgrid(np.arange(w, dtype=np.float32), np.arange(h, dtype=np.float32))
    wa = cv2.remap(a, X - fw[..., 0] * .5, Y - fw[..., 1] * .5, cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE).astype(np.float32); wb = cv2.remap(b, X - bw[..., 0] * .5, Y - bw[..., 1] * .5, cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE).astype(np.float32)
    cv2.imwrite(f"{d}/I_{f:04d}.png", np.clip((wa + wb) * .5 + .5, 0, 255).astype(np.uint8)); return f
todo = [f for f in range(2, 846) if f not in have and f - 1 in have and f + 1 in have]
with ThreadPoolExecutor(6) as p: n = len(list(p.map(one, todo)))
print("filled", n, "still missing", [f for f in range(1, 847) if f not in have and f not in todo][:30])
