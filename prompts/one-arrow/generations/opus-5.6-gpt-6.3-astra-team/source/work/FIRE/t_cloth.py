"""quick look (no Blender): points of the cloth from the film camera and from the side"""
import numpy as np, cv2, json, sys, math; sys.path[:0] = ["core"]; import path
D = np.load("cache/FIRE/banner2/cloth.npz"); P = np.load("cache/FIRE/banner2/pos.npy", mmap_mode="r"); F0 = int(D["F0"]); g = ~D["gone"].ravel(); ny, nz = D["yy"].shape; idx = np.arange(ny * nz).reshape(ny, nz); Q = np.stack((idx[:-1, :-1], idx[1:, :-1], idx[1:, 1:], idx[:-1, 1:]), -1).reshape(-1, 4); Q = Q[g[Q].all(1)]
key = {}; E, K, b = D["E"], D["K"], D["brk"]; bt = np.full((2, ny * nz), 1e9); 
for d in (0, 1): m = K == d; bt[d, E[m, 0]] = np.where(b[m] > 0, b[m], 1e9)
tf = np.minimum.reduce((bt[0][Q[:, 0]], bt[0][Q[:, 3]], bt[1][Q[:, 0]], bt[1][Q[:, 1]])); CAM = {int(e["n"]): e for e in json.load(open("core/cams/FILM.json"))["f"]}; rows = []
def R(q): w, x, y, z = q; return np.array([[1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)], [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)], [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]])
sc = np.clip(D["scorch"].ravel(), 0, 1); disc = np.hypot(D["yy"].ravel(), D["zz"].ravel() - 1.70) < .27
def draw(c, f, x, wid=640, hei=360):
    im = np.full((hei, wid, 3), 60, np.uint8); z = -c[:, 2]; q = Q[tf > f]; q = q[(z[q] > .02).all(1)]; q = q[np.argsort(-z[q].mean(1))]; s = np.stack((wid / 2 + x * c[:, 0] / np.maximum(z, .02), hei / 2 - x * c[:, 1] / np.maximum(z, .02)), 1); a, b2 = c[q[:, 1]] - c[q[:, 0]], c[q[:, 3]] - c[q[:, 0]]; n = np.cross(a, b2); n /= np.linalg.norm(n, axis=1, keepdims=True) + 1e-12; sh = .25 + .75 * np.abs(n @ np.array([.5, .5, .7]))
    pts = np.clip(s[q], -3000, 4000).astype(np.int32)
    for k in range(len(q)): i = q[k, 0]; base = np.array((200, 215, 225) if disc[i] else (110, 70, 60)) * (1 - .8 * sc[i]) + np.array((20, 60, 150)) * .8 * sc[i]; cv2.fillConvexPoly(im, pts[k], (base * sh[k]).tolist())
    return im
for f in [int(a) for a in sys.argv[1:]]:
    p = np.asarray(P[f - F0]); e = CAM[f]; c = (p - np.array(e["loc"])) @ R(e["quat"]); A = draw(c, f, e["lens"] / 36 * 640); s = np.array([51.9, -1.9, 1.9]); fw = np.array([.1, 1, -.08]); fw /= np.linalg.norm(fw); r = np.cross(fw, (0, 0, 1)); r /= np.linalg.norm(r); u = np.cross(r, fw); c = np.stack(((p - s) @ r, (p - s) @ u, -(p - s) @ fw), 1); B = draw(c, f, 620); t = np.array(path.tip(f)); 
    for im, cc in ((B, [((t + np.array((-l, 0, 0)) - s) @ r, (t + np.array((-l, 0, 0)) - s) @ u, (t + np.array((-l, 0, 0)) - s) @ fw) for l in (0, .9)]),): cv2.line(im, *[(int(320 + 620 * a / d), int(180 - 620 * b / d)) for a, b, d in cc], (0, 255, 255), 1)
    cv2.putText(A, str(f), (8, 24), 0, .7, (255, 255, 255), 2); rows.append(np.hstack((A, B)))
h = (len(rows) + 1) // 2; rows += [rows[-1] * 0] * (2 * h - len(rows)); cv2.imwrite("stills/FIRE/t_cloth.png", np.vstack([np.hstack((rows[i], rows[i + h])) for i in range(h)]))
