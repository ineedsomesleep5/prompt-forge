"""metal only, straight from metal.npz: truss drawn as lines"""
import sys, numpy as np, cv2, table, metal
from view import cam, floor
M = np.load(table.cdir("metal") / "metal.npz"); n = M["nodes"]; t = M["t"]; E = M["edges"]; ims = []
for f in [float(a) for a in sys.argv[2:]]:
    C, R, l = cam(f); W, H = 960, 540; im = np.ascontiguousarray((np.clip(floor(C, R, l), 0, 1) ** .7 * 255).astype(np.uint8)); tt = float(table.fc.phys(f)); i = min(np.searchsorted(t, tt), len(t) - 1)
    def pr(P): q = (P - C) @ R; z = np.maximum(-q[:, 2], .05); k = l / 36 * W; return np.stack([W / 2 + k * q[:, 0] / z, H / 2 - k * q[:, 1] / z], 1), -q[:, 2]
    u, z = pr(n[i])
    for a, b in E[::2]:
        if z[a] > .1 and z[b] > .1: cv2.line(im, tuple(int(np.clip(x, -5000, 5000)) for x in u[a]), tuple(int(np.clip(x, -5000, 5000)) for x in u[b]), [(60, 160, 240), (90, 220, 160), (240, 180, 90), (200, 120, 240)][M["tier"][a]], 1, cv2.LINE_AA)
    S, _ = metal.stem(np.linspace(.25, 4.6, 40), tt); u, z = pr(S)
    for a in range(39):
        if z[a] > .1 and z[a + 1] > .1: cv2.line(im, tuple(int(np.clip(x, -5000, 5000)) for x in u[a]), tuple(int(np.clip(x, -5000, 5000)) for x in u[a + 1]), (255, 255, 255), 4, cv2.LINE_AA)
    cv2.putText(im, str(int(f)), (8, 22), 0, .6, (255, 255, 255), 1); ims.append(im)
c = 3; ims += [ims[0] * 0] * (-len(ims) % c); cv2.imwrite(sys.argv[1], np.vstack([np.hstack(ims[k:k + c]) for k in range(0, len(ims), c)]))
