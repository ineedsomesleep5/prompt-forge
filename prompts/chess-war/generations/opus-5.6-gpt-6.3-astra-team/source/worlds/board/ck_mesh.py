"""skin of queen's baked clouds (shared/tex/clouds/*.npy) with the scattered light of a volume stored on it. python ck_mesh.py shape step dx dy dz out.npz   (plain python, no Blender, one thread)"""
import sys, time, numpy as np, ctypes
from scipy import ndimage as ni; from skimage.measure import marching_cubes
ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(), 0x4000); KT = .20; t0 = time.time()
shape, step, d, out = sys.argv[1], int(sys.argv[2]), np.array([float(x) for x in sys.argv[3:6]]), sys.argv[6]; d /= np.linalg.norm(d); D = np.load(r"{{FOLDER}}\shared\tex\clouds\%s.npy" % shape).astype(np.float32)/255; sea = shape == "sea"
if sea: h = np.clip((np.arange(D.shape[2])/D.shape[2]-.72)/.28, 0, 1); D = np.clip(D-.95*h*h, 0, 1).astype(np.float32)           # no cloud may be cut flat by the lid of the box
def slide(a, s, ax, z=False):
    if abs(s) < 1e-4: return a
    r = np.roll(a, -1 if s > 0 else 1, ax)
    if z:                                                                          # above the cloud is free air, not the bottom of the next one
        if s > 0: r[:, -1] = 0
        else: r[:, 0] = r[:, 1]
    return a*(1-abs(s))+r*abs(s)
def depth(D, d):
    a = int(np.argmax(np.abs(d))); A = np.moveaxis(D, a, 0); b = [i for i in range(3) if i != a]; s = [d[i]/abs(d[a]) for i in b]; L = 1/abs(d[a]); T = np.empty_like(A); n = len(A); idx = range(n-1, -1, -1) if d[a] > 0 else range(n); p = np.zeros(A.shape[1:], np.float32); q = p
    if sea and a != 2:                                                             # the sea has no end: one lap first
        for i in idx: p = slide(slide(p+q*.5*L*KT, s[0], 0), s[1], 1, a != 2)+A[i]*.5*L*KT; q = A[i]
    for i in idx: p = slide(slide(p+q*.5*L*KT, s[0], 0), s[1], 1, a != 2)+A[i]*.5*L*KT; T[i] = p; q = A[i]
    return np.moveaxis(T, 0, a)
t = depth(D, d); up = depth(D, np.array([0, 0, 1.])); dn = depth(D, np.array([0, 0, -1.])); mode = ["wrap", "wrap", "nearest"] if sea else "nearest"; bl = lambda a, s: ni.gaussian_filter(a, s, mode=mode)
F = dict(l_sun=np.exp(-t), l_ms=bl(.52*np.exp(-t*.30)+.32*np.exp(-t*.085)+.16*np.exp(-t*.022), 1.4), l_sky=bl(.55*np.exp(-up*.16)+.45*np.exp(-up*.035), 1.7), l_low=np.exp(-dn*.09)); print("light %.0fs" % (time.time()-t0), flush=True); del t, up, dn
G = bl(D, .8 if step > 1 else .6); pad = 2*step
if sea: G = np.pad(G, ((0, step), (0, step), (0, 0)), mode="wrap")                 # closes exactly on the next tile
G = np.pad(G, ((0, 0), (0, 0), (0, pad))) if sea else np.pad(G, pad); off = 0 if sea else pad
V, T, N, _ = marching_cubes(G[::step, ::step, ::step], .20); V = V*step-off; g = np.stack([ni.map_coordinates(ni.sobel(bl(D, 1.6), k, mode="wrap" if sea else "nearest"), V.T, order=1, mode="grid-wrap" if sea else "nearest") for k in range(3)], -1); g /= np.linalg.norm(g, axis=1)[:, None]+1e-6          # points into the cloud
A = {}
for k, a in F.items():
    s = 0.; w = 0.
    for q, e in ((.8, 1.), (2.5, .75), (5., .5), (9., .24)): s = s+e*ni.map_coordinates(a, (V+g*q).T, order=1, mode="grid-wrap" if sea else "nearest"); w += e
    A[k] = (s/w).astype(np.float32)
    W = np.exp(-((D-.30)/.22)**2); m = ni.map_coordinates(bl(a*W, 9.)/(bl(W, 9.)+1e-3), V.T, order=1, mode="grid-wrap" if sea else "nearest"); A[k] = (.42*A[k]+.58*m).astype(np.float32)          # no dark crease round every lump: 58 % is the light of the neighbourhood
BG = np.stack([ni.map_coordinates(ni.sobel(bl(D, 11.), k, mode="wrap" if sea else "nearest"), V.T, order=1, mode="grid-wrap" if sea else "nearest") for k in range(3)], -1); BG /= np.linalg.norm(BG, axis=1)[:, None]+1e-6; u = np.clip((-(BG@d)+.55)/1.35, 0, 1); A["l_big"] = (u*u*(3-2*u)).astype(np.float32)          # the big form: one side in the sun, one in the shade
B = .5*bl(D, 5.)+.5*bl(bl(D, 9.), 9.); q = ni.map_coordinates(B, (V-g*2.).T, order=1, mode="grid-wrap" if sea else "nearest"); q = .5*q+.5*ni.map_coordinates(bl(B, 8.), V.T, order=1, mode="grid-wrap" if sea else "nearest"); A["l_ao"] = np.clip((.74-q)/.52, 0, 1).astype(np.float32)          # heads are open, valleys are closed
n = D.shape; P = np.stack([V[:, 0]/n[0]-.5, V[:, 1]/n[0]-.5*n[1]/n[0], V[:, 2]/n[0]], -1).astype(np.float32); np.savez(out, P=P, T=T[:, ::-1].astype(np.int32), N=(-g).astype(np.float32), **A); print("CLOUDSKIN", shape, len(P), "points", len(T), "faces %.0fs" % (time.time()-t0), {k: round(float(a.mean()), 3) for k, a in A.items()})
