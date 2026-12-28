"""a 2.6 times finer filament map of the great swirl only, for the flight into it (frames 640-690): the big map is too coarse there.   python sn_fine.py -> tex/lic_fine.png"""
import os; os.environ["NUMBA_NUM_THREADS"] = "4"
import sn_sky as SK, numpy as np, cv2
from sn_const import *
BOX = (-.313, .407, -.134, .586)                   # px0, px1, py0, py1 of the piece, S1 in the middle (same numbers in sn_mats.FINE)
if __name__ == "__main__":
    z = np.load(SK.W+r"\flow.npz"); vx, vy = z["vx"], -z["vy"]; NY, NX = vx.shape; n = 1000; X, Y = np.meshgrid(np.linspace(BOX[0], BOX[1], n), np.linspace(BOX[3], BOX[2], n)); mx = ((X-DOM[0])/(DOM[1]-DOM[0])*(NX-1)).astype(np.float32); my = ((DOM[3]-Y)/(DOM[3]-DOM[2])*(NY-1)).astype(np.float32); c = lambda q: cv2.GaussianBlur(cv2.remap(q.astype(np.float32), mx, my, cv2.INTER_CUBIC), (0, 0), 3.)
    C, D = [c(q) for q in SK.double(vx, vy)]; m = np.hypot(C, D)+1e-6; ux = np.sqrt(np.clip(.5*(1+C/m), 0, 1)); uy = np.sqrt(np.clip(.5*(1-C/m), 0, 1))*np.where(D >= 0, 1, -1)
    S = SK.layers(5120, ux, uy, seed=100, k=1.); o = np.stack([np.clip(S[i]/7+.5, 0, 1) for i in (2, 1, 0)], -1); p = SK.R+r"\tex\lic_fine.png"; cv2.imwrite(p, (o*255+.5).astype(np.uint8), [cv2.IMWRITE_PNG_COMPRESSION, 2]); print("fine", o.shape, "%.0f MB" % (os.path.getsize(p)/2**20)); cv2.imwrite(SK.W+r"\fine.jpg", np.hstack([cv2.resize(o, (900, 900), interpolation=3), o[2000:2900, 3000:3900]])*255)
