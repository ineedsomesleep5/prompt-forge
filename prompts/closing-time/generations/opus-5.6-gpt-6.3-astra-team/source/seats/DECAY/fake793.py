"""no rendering: puts a new floor map into an existing test frame with the saved mirror picture and position pass"""
import os, sys, json; os.environ["OPENCV_IO_ENABLE_OPENEXR"] = "1"
import cv2, numpy as np
f, base, mapa, mapb, out = int(sys.argv[1]), *sys.argv[2:6]; T = "seats/DECAY/test/"
b = (cv2.imread(base)[..., ::-1] / 255.0) ** 2.2; h, w = b.shape[:2]
def ex(p): a = cv2.imread(p, -1); a = a[..., [2, 1, 0]]; return cv2.resize(a, (w, h), interpolation=cv2.INTER_LINEAR if "mir" in p else cv2.INTER_NEAREST)
mir, pos = ex(f"{T}mirror/mir{f:04d}.exr"), ex(f"{T}mirror/pos{f:04d}.exr") - 100; e = json.load(open("common/decay_maps/ground.json"))
fl = np.isfinite(pos).all(-1) & (np.abs(pos[..., 2]) < .02) & (np.abs(pos).sum(-1) > .01); print("floor share", fl.mean())
def smp(p):
    a = np.load(p).astype(np.float32); u = (pos[..., 0] - e["x0"]) / (e["x1"] - e["x0"]) * e["w"] - .5; v = (pos[..., 1] - e["y0"]) / (e["y1"] - e["y0"]) * e["h"] - .5; return cv2.remap(a, u.astype(np.float32), v.astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
A, B = smp(mapa), smp(mapb); wa, wb = [np.clip(q[..., 0] / .1, 0, 1) * fl for q in (A, B)]; da, db = A[..., 2] * fl, B[..., 2] * fl
C = {c["f"]: c for c in json.load(open("common/camera.json"))["frames"]}[f]["pos"]; v = pos - np.array(C, np.float32); c = np.abs(v[..., 2]) / (np.linalg.norm(v, axis=-1) + 1e-6); F = .03 + .97 * (1 - c) ** 5
k = fl & (wa < .05) & (da < .1); W = k.astype(np.float32); bl = lambda q, s: cv2.GaussianBlur(q.astype(np.float32), (0, 0), s); dry = bl(b * W[..., None], 22) / (bl(W, 22)[..., None] + 1e-4)
k2 = fl & (wa > .95); m = mir * F[..., None]; g = np.median(b[k2].sum(-1)) / max(1e-6, np.median((m[k2] + .004).sum(-1))); wet = np.clip((m + .004) * g, 0, 1); print("gain", g)
damp = dry * .33 + wet * .10; st = lambda ww, dd: (dry * (1 - dd[..., None]) + damp * dd[..., None]) * (1 - ww[..., None]) + wet * ww[..., None]
same = np.exp(-((np.abs(wa - wb) + np.abs(da - db)) * 4))[..., None]; o = b * same + st(wb, db) * (1 - same); o = np.where(fl[..., None], o, b)
cv2.imwrite(out, (np.clip(o, 0, 1) ** (1 / 2.2) * 255).astype(np.uint8)[..., ::-1])
