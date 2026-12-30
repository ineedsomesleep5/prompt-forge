"""glint_fix_b.py src dst first last : like glint_fix.py, for frames where real lamps flicker on the same floor. Only spots that are SMALL (about 10 to 45 px) and brighter than the floor around them, compared with the neighbours, are scaled down. A change of the whole floor stays"""
import os, sys; sys.path.insert(0, "{{FOLDER}}/seats/LIGHT"); import glint_fix as g; import cv2, numpy as np
W = 8; MINF = 97
def fix(src, f):
    a, l = g.region(src, f); h, w = l.shape; X = int(sys.argv[5]) if len(sys.argv) > 5 else g.XR; win = cv2.createHanningWindow((400, h), cv2.CV_32F); G, S = [], []; L = lambda q, s: np.log(cv2.GaussianBlur(np.maximum(q @ g.Y, 0), (0, 0), s) + 2e-4)
    for k in range(max(MINF, f - W), f + W + 1):
        n = g.region(src, k) if k != f else None
        if n is None: continue
        (dx, dy), c = cv2.phaseCorrelate(n[1][:, :400], l[:, :400], win); M = np.float32([[1, 0, dx], [0, 1, dy]]); S.append(cv2.warpAffine(n[0], M, (w, h), borderMode=cv2.BORDER_REPLICATE)); G.append(L(S[-1], 2.5))
    if len(G) < 5: return None
    N = np.stack(G); lev = np.median(N[:, 330:460, 60:400], (1, 2)); S = [q * np.exp(np.median(lev) - v) for q, v in zip(S, lev)]; med = g.mid(S)       # neighbours brought to one level first, because the tubes flicker
    r = L(a, 2.5) - L(med, 2.5); ok = np.ones((h, w), np.float32); ok[:, X:] = 0; low = r * 0; nb = lambda q: cv2.GaussianBlur(q, (0, 0), 30)
    for _ in range(4): low = nb(r * ok) / (nb(ok) + 1e-3); e = r - low; ok = ((e < .06) & (np.arange(w) < X)).astype(np.float32)                         # level of the floor around the spots, spots left out
    s = ((e > .08) & (np.maximum(a @ g.Y, med @ g.Y) > .012)).astype(np.uint8); s = cv2.dilate(cv2.morphologyEx(s, cv2.MORPH_OPEN, np.ones((5, 5), np.uint8)), np.ones((21, 21), np.uint8)).astype(np.float32); m = np.zeros((h, w), np.float32); m[34:, :X] = 1; s = cv2.GaussianBlur(s, (0, 0), 5) * cv2.GaussianBlur(m, (0, 0), 5)
    return a + (med * np.exp(low)[..., None] - a) * s[..., None], float((s > .5).mean())
if __name__ == "__main__":
    src, dst, a, b = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4]); os.makedirs(dst, exist_ok=True); sh = []
    for f in range(a, b + 1):
        if not os.path.exists(g.path(src, f)): print("missing", f); continue
        q = fix(src, f)
        if q is None: print("too few neighbours", f); continue
        im = cv2.imread(g.path(src, f), cv2.IMREAD_UNCHANGED); x0, y0, x1, y1 = g.BOX; im[y0:y1, x0:x1, :3] = q[0].astype(im.dtype); t = g.path(dst, f) + ".tmp.exr"; sh.append((f, round(100 * q[1], 1)))
        cv2.imwrite(t, im, [cv2.IMWRITE_EXR_TYPE, cv2.IMWRITE_EXR_TYPE_HALF, cv2.IMWRITE_EXR_COMPRESSION, cv2.IMWRITE_EXR_COMPRESSION_PIZ]); os.replace(t, g.path(dst, f))
    print("fixed", len(sh), "share scaled in %:", sh)
