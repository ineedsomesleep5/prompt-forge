"""glint_fix.py src dst first last : takes the twinkling spots (single bright samples, smeared by the denoiser) out of the moonlit wet floor behind the clock, f0001 to f0127.
The floor there is out of focus and nearly still. Up to 25 neighbouring frames are shifted onto this one (floor only, not the clock) and the mean of their middle half is the clean floor. Slow brightness is scaled to it; where a spot sticks out, the pixels come from the median.
Changes only region BOX with a soft edge, alpha (distance) untouched. Reads src, writes corrected linear EXR to dst, never overwrites src"""
import os, sys; os.environ["OPENCV_IO_ENABLE_OPENEXR"] = "1"; import cv2, numpy as np; cv2.setNumThreads(3)
BOX = (0, 560, 440, 1080); W = 12; Y = np.array([.0722, .7152, .2126], np.float32); XR = 416
def path(d, f): return f"{d}/f{f:04d}.exr"
_c = {}
def region(src, f):
    if f not in _c:
        p = path(src, f); _c[f] = None
        if os.path.exists(p): x0, y0, x1, y1 = BOX; a = cv2.imread(p, cv2.IMREAD_UNCHANGED)[y0:y1, x0:x1, :3].astype(np.float32); _c[f] = (a, np.log(cv2.GaussianBlur(np.maximum(a @ Y, 0), (0, 0), 4) + 2e-4))
    return _c[f]
def mid(S):
    """mean of the middle half: as robust as a median, but it does not flip between two levels"""
    S = np.sort(np.stack(S), 0); n = len(S); q = n // 4; return S[q:n - q].mean(0)
def fix(src, f, lo, hi):
    a, g = region(src, f); h, w = g.shape; win = cv2.createHanningWindow((400, h), cv2.CV_32F); S, G = [a], [g]
    for k in range(max(lo, f - W), min(hi, f + W) + 1):
        n = region(src, k) if k != f else None
        if n is None: continue
        (dx, dy), _ = cv2.phaseCorrelate(n[1][:, :400], g[:, :400], win); M = np.float32([[1, 0, dx], [0, 1, dy]]); S.append(cv2.warpAffine(n[0], M, (w, h), borderMode=cv2.BORDER_REPLICATE)); G.append(cv2.warpAffine(n[1], M, (w, h), borderMode=cv2.BORDER_REPLICATE))
    if len(S) < 5: return None
    m = np.zeros((h, w), np.float32); m[34:, :XR] = 1; m = np.maximum(cv2.GaussianBlur(m, (0, 0), 5), 0); m[:20] = 0; med = mid(S); r = cv2.GaussianBlur(np.clip(mid(G) - g, -1.6, .30), (0, 0), 2)
    d = np.log(cv2.GaussianBlur(a @ Y, (0, 0), 1.2) + 2e-4) - np.log(cv2.GaussianBlur(med @ Y, (0, 0), 1.2) + 2e-4); s = (np.abs(d) > .06) & (np.maximum(a @ Y, med @ Y) > .004); s = cv2.dilate(cv2.morphologyEx(s.astype(np.uint8), cv2.MORPH_OPEN, np.ones((5, 5), np.uint8)), np.ones((17, 17), np.uint8)).astype(np.float32); s = cv2.GaussianBlur(s, (0, 0), 5) * m
    o = a * np.exp(r * m)[..., None]; return o + (med - o) * s[..., None], float((s > .5).mean())
if __name__ == "__main__":
    src, dst, a, b = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4]); os.makedirs(dst, exist_ok=True); n = 0; sh = []
    for f in range(a, b + 1):
        if not os.path.exists(path(src, f)): continue
        q = fix(src, f, max(1, a - W), b + W)
        if q is None: print("too few neighbours", f); continue
        im = cv2.imread(path(src, f), cv2.IMREAD_UNCHANGED); x0, y0, x1, y1 = BOX; im[y0:y1, x0:x1, :3] = q[0].astype(im.dtype); t = path(dst, f) + ".tmp.exr"; sh.append((f, round(100 * q[1])))
        cv2.imwrite(t, im, [cv2.IMWRITE_EXR_TYPE, cv2.IMWRITE_EXR_TYPE_HALF, cv2.IMWRITE_EXR_COMPRESSION, cv2.IMWRITE_EXR_COMPRESSION_PIZ]); os.replace(t, path(dst, f)); n += 1
        for k in [k for k in _c if k < f - W]: del _c[k]
    print("glint fixed", n, "share replaced in %:", sh[::6])
