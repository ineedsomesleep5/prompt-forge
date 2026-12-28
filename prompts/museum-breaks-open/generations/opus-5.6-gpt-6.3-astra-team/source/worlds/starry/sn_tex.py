"""flow.npz + lic_<n>.npz -> tex/: lic.png (three filament maps, 8 bit), base.exr (colour + where the light is), shift.exr (streamline offsets at -h, +h)"""
import os, sys; os.environ["OPENCV_IO_ENABLE_OPENEXR"] = "1"
import cv2, numpy as np, sn_exr
from sn_const import *
cv2.setNumThreads(4); R = r"D:\Blender Videos\museum\worlds\starry"; W = R+r"\work"; T = R+r"\tex"; HS = .06
z = np.load(W+r"\flow.npz"); vx, vy = z["vx"], -z["vy"]; NY, NX = vx.shape; kx, ky = (NX-1)/3., (NY-1)/2.1
def shift(sg, n=24):
    X, Y = np.meshgrid(np.arange(NX, dtype=np.float32), np.arange(NY, dtype=np.float32)); a, b = X.copy(), Y.copy(); st = HS/n
    for _ in range(n): ux, uy = cv2.remap(vx, a, b, 1, borderMode=1), cv2.remap(vy, a, b, 1, borderMode=1); q = np.hypot(ux, uy)+1e-3; a, b = a+(sg*st*kx*ux/q).astype(np.float32), b+(sg*st*ky*uy/q).astype(np.float32)
    return (a-X)/(NX-1), -(b-Y)/(NY-1)                       # in uv units, v up
# coherent = 0 where the direction flips its sign (a line field has such cuts): there the filaments stand still, else the picture breaks along the cut
sg_ = .020*kx; bl = lambda q: cv2.GaussianBlur(q.astype(np.float32), (0, 0), sg_); q_ = np.hypot(vx, vy)+1e-4; coherent = np.hypot(bl(vx/q_), bl(vy/q_)); coherent = np.clip((coherent-.35)/.45, 0, 1); coherent = np.clip((bl(coherent*coherent*(3-2*coherent))-.46)/.46, 0, 1); print("still area %.3f" % (coherent < .3).mean()); cv2.imwrite(W+r"\coherent.jpg", (coherent*255).astype(np.uint8))
m, p = [[c*coherent for c in shift(k)] for k in (-1, 1)]; sn_exr.write(T+r"\shift.exr", {"R": m[0], "G": m[1], "B": p[0], "A": p[1]})
import sn_tone; b, c = sn_tone.base(z); sn_exr.write(T+r"\base.exr", {"R": c[..., 0], "G": c[..., 1], "B": c[..., 2], "A": b}); print("base", b.shape, b.min(), b.max(), flush=True)
if len(sys.argv) > 1:
    q = np.load(W+r"\lic_%s.npz" % sys.argv[1]); o = np.stack([np.clip(q["arr_%d" % i].astype(np.float32)/7+.5, 0, 1) for i in (2, 1, 0)], -1); cv2.imwrite(T+r"\lic.png", (o*255+.5).astype(np.uint8), [cv2.IMWRITE_PNG_COMPRESSION, 2]); print("lic", o.shape, "%.0f MB" % (os.path.getsize(T+r"\lic.png")/2**20))
