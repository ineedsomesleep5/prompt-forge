"""paint of the fresco on the posed hands: samples the scan from the match camera on every visible vertex, spreads it over the hidden sides -> data/hand_<who>.npz (co, q, fs, uv, rest, col = linear albedo). Plain python."""
import sys, numpy as np, cv2, scipy.sparse as sp, time; sys.path.insert(0, "tools")
from scipy.sparse.linalg import factorized
from scipy.ndimage import map_coordinates as mc
from warp import to_px
from handlib import fnorm, nrm
S = 4; X0, Y0, W, H = 860, 540, 1000, 420                                         # scan window
im = cv2.imread(r"D:\Blender Videos\museum\reference\paintings\adam.jpg")[Y0:Y0+H, X0:X0+W].astype(np.float32)/255
lin = lambda c: np.where(c <= .04045, c/12.92, ((c+.055)/1.055)**2.4)
sil = cv2.imread("ref/sil.png", 0) > 100
def run(who):
    t = time.time(); z = np.load(f"data/{who}_W3.npz"); co = z["co"].astype(float); q = z["q"]; fs = z["fs"]; p, k = to_px(co); P = (p-[X0, Y0])*S; n = len(co)
    dep = co[q, 1].mean(1); o = np.argsort(-dep); ids = np.zeros((H*S, W*S), np.int32); T = np.round(P*16).astype(np.int32)
    for f in o: cv2.fillConvexPoly(ids, T[q[f]], int(f)+1, cv2.LINE_8, 4)
    N = np.zeros((n, 3)); fn = fnorm(co, q)
    for a in range(4): np.add.at(N, q[:, a], fn)
    N = nrm(N); out = -1 if (N*(co-co.mean(0))).sum() < 0 else 1; N *= out; view = nrm(np.array([26., -760., -25.])-co); face = (N*view).sum(1)
    vis = np.zeros(n, bool); xi, yi = np.round(P[:, 0]).astype(int), np.round(P[:, 1]).astype(int); ok = (xi > 2) & (yi > 2) & (xi < W*S-3) & (yi < H*S-3); d0 = np.full(n, 1e9); fid = ids[yi[ok], xi[ok]]-1; g = fid >= 0; w = np.where(ok)[0]; vis[w[g]] = co[w[g], 1] < dep[fid[g]]+2.5
    vis &= face > .22
    # stay inside the painted outline: shrink the mask, so that no sky gets on the skin
    inside = np.zeros((H, W), np.uint8); s3 = cv2.resize(sil.astype(np.uint8)*255, (660, 340), interpolation=cv2.INTER_AREA); inside[560-Y0:560-Y0+340, 1040-X0:1040-X0+660] = s3; er = cv2.erode((inside > 127).astype(np.uint8), np.ones((3, 3)), iterations=1); m = mc(er, [P[:, 1]/S, P[:, 0]/S], order=0) > 0; vis &= m
    img = cv2.GaussianBlur(im, (0, 0), .55); c = np.stack([mc(img[..., 2-a], [P[:, 1]/S-.5, P[:, 0]/S-.5], order=2, mode='nearest') for a in range(3)], -1); c = lin(np.clip(c, 0, 1))
    base = np.median(c[vis], 0); print(who, "visible %.2f" % vis.mean(), "median linear", base.round(3))
    E = np.concatenate([q[:, [0, 1]], q[:, [1, 2]], q[:, [2, 3]], q[:, [3, 0]]]); A = sp.coo_matrix((np.ones(len(E)), (E[:, 0], E[:, 1])), (n, n)).tocsr(); A = A+A.T; L = sp.diags(np.asarray(A.sum(1)).ravel())-A
    c = np.log(np.clip(c, .004, 1)); wgt = np.where(vis, 1., 0.); slv = factorized((L+sp.diags(wgt*1.2+2e-5)).tocsc()); lb = np.log(base*.92); col = np.stack([slv(wgt*1.2*c[:, a]+2e-5*lb[a]) for a in range(3)], -1)
    np.savez_compressed(f"data/hand_{who}.npz", co=z["co"], q=q, fs=fs, uv=z["uv"], rest=z["rest"], col=np.exp(col).astype("f4"), vis=vis, lum0=base); print(who, "%.0fs" % (time.time()-t))
if __name__ == "__main__":
    for w in sys.argv[1:] or ("adam", "god"): run(w)
