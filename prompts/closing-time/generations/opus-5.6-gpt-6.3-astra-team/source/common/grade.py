"""CLOSING TIME grade. Owner: LIGHT. RENDER runs this on every final frame. Input: half-float EXR in scene linear (drive.py exr=PIZ), exposure NOT applied.

    import grade
    img8 = grade.grade(grade.read(path), frame)          # uint8 RGB, 1080p, about 0.35 s on 2 threads
    python common/grade.py out_dir in1.exr in2.exr ...   # frame number is taken from the file name f0793.exr
Order: lens (corner softness, a hair of lateral colour) -> exposure ride -> bloom + halation in linear -> AgX (Blender's own table) -> trim -> vignette -> grain + dither.
All numbers come from common/look.json "grade". Late changes of exposure or colour need NO re-render."""
import os, sys, re
os.environ.setdefault("OPENCV_IO_ENABLE_OPENEXR", "1")
sys.path.insert(0, r"{{FOLDER}}/common")
import numpy as np, cv2
import ct, power
cv2.setNumThreads(2)
LUT = np.load(ct.COMMON + "/agx_lut.npy").astype(np.float32); LN = LUT.shape[0]; LO, HI = -11.0, 5.0
_S = LUT.transpose(1, 0, 2, 3)          # [g][r][b] -> strip image: rows g, columns r*N+b is slower to wrap; we use rows r*N+g, columns b
_FLAT = LUT.reshape(LN * LN, LN, 3)     # rows = r*N+g, columns = b
D = dict(bloom=.045, halation=.022, hal_thr=3.0, vignette=.16, soft=1.1, ca=.35, grain=.015, sat=1.06, shadow=[-.004, .000, .006], high=[.006, .001, -.008], contrast=.05, black=.0, lift_hi=.09)
def params(): return {**D, **(ct.load("look.json") or {}).get("grade", {})}
class Lin(np.ndarray):
    """a linear RGB picture that remembers its distance channel (alpha of the EXR, 0..1 = 3..63 m) through ordinary arithmetic"""
    def __array_finalize__(self, o): self.mist = getattr(o, "mist", None)
def read(p):
    a = cv2.imread(p, cv2.IMREAD_UNCHANGED); r = cv2.cvtColor(a[..., :3], cv2.COLOR_BGR2RGB).astype(np.float32)
    if a.shape[2] < 4 or a[..., 3].min() > .999: return r                 # plain RGB file: no mist
    r = r.view(Lin); r.mist = np.clip(a[..., 3], 0, 1).astype(np.float32); return r
_MIST = None
def add_mist(im, d, frame):
    """im in scene linear AFTER exposure. Far things lose a little contrast and gain a trace of light: 30 m of damp dust"""
    global _MIST
    if _MIST is None: k = np.array((ct.load("look.json") or {}).get("mist", [[0, 0]]), float); _MIST = np.interp((power.F - 1) / ct.FPS, k[:, 0], k[:, 1])
    A = np.float32(_MIST[frame - 1])
    if A <= 0: return im
    m = (1 - np.exp(-np.maximum(d * np.float32(60) - 1, 0) / 26)).astype(np.float32)[..., None]; return im * (1 - np.float32(.08) * m) + m * A * _f(.93, 1.0, 1.04)

def agx(lin):
    """scene linear -> display (0..1) through Blender's AgX + look, trilinear"""
    x = np.clip((np.log2(np.maximum(lin, 2.0 ** LO)) - LO) * ((LN - 1) / (HI - LO)), 0, LN - 1.0001).astype(np.float32); r, g, b = x[..., 0], x[..., 1], x[..., 2]; r0 = np.floor(r); fr = (r - r0)[..., None]
    a = cv2.remap(_FLAT, b, r0 * LN + g, cv2.INTER_LINEAR); c = cv2.remap(_FLAT, b, (r0 + 1) * LN + g, cv2.INTER_LINEAR); return a + (c - a) * fr

def _blur(im, s):
    """wide gaussian, computed small"""
    k = max(int(s // 3), 1)
    if k == 1: return cv2.GaussianBlur(im, (0, 0), s)
    h, w = im.shape[:2]; q = cv2.resize(im, (max(w // k, 8), max(h // k, 8)), interpolation=cv2.INTER_AREA); return cv2.resize(cv2.GaussianBlur(q, (0, 0), s / k), (w, h), interpolation=cv2.INTER_CUBIC)
_cache = {}
def _radial(h, w):
    if (h, w) not in _cache:
        y, x = np.mgrid[0:h, 0:w].astype(np.float32); _cache[h, w] = np.sqrt(((x - w / 2) / (w / 2)) ** 2 + ((y - h / 2) / (w / 2)) ** 2) / np.sqrt(1 + (h / w) ** 2)
    return _cache[h, w]
def _grain(h, w, frame):
    """film-like: soft clumps, luminance mostly, a new piece of a big plate per frame"""
    if "plate" not in _cache:
        g = np.random.default_rng(7); n = g.normal(size=(1400, 2300, 3)).astype(np.float32); m = cv2.GaussianBlur(n, (0, 0), .62); m2 = cv2.GaussianBlur(n[::-1], (0, 0), 1.25); m = m / m.std() * .8 + m2 / m2.std() * .45; l = m.mean(2, keepdims=True); _cache["plate"] = (l / l.std() * .92 + m / m.std() * .32)
    P = _cache["plate"]; g = np.random.default_rng(1000 + frame); y, x = int(g.integers(0, P.shape[0] - h + 1)) if P.shape[0] > h else 0, int(g.integers(0, P.shape[1] - w + 1)); q = P[y:y + h, x:x + w]
    return q[:, ::-1] if g.random() < .5 else q
_EV = None
def _f(*v): return np.float32(v)
def _masks(h, w, p):
    key = ("m", h, w, p["vignette"])
    if key not in _cache:
        R = _radial(h, w); _cache[key] = ((np.clip((R - .55) / .45, 0, 1)[..., None] ** 1.5).astype(np.float32), (1 - p["vignette"] * np.clip(R, 0, 1) ** 2.4)[..., None].astype(np.float32))
    return _cache[key]
_AIR = None
def air_gain(frame):
    """amount of haze: clouds over the moon, and less of it while the eye is wide open. look.json 'air' = [[seconds, gain],...]"""
    global _AIR
    if _AIR is None:
        n = power._smooth(np.random.default_rng(5).random(power.N + 400), 260)[200:200 + power.N]; n = (n - n.min()) / np.ptp(n); k = np.array((ct.load("look.json") or {}).get("air", [[0, 1]]), float)
        _AIR = (.72 + .38 * n) * np.interp((power.F - 1) / ct.FPS, k[:, 0], k[:, 1])
    return float(_AIR[frame - 1])
def add_air(lin, path, frame):
    """lin + moon shafts from the half-size air pass"""
    if not path or not os.path.exists(path): return lin
    a = cv2.GaussianBlur(np.asarray(read(path)).view(np.ndarray), (0, 0), 1.6 * lin.shape[1] / 1920); return lin + cv2.resize(a, (lin.shape[1], lin.shape[0]), interpolation=cv2.INTER_CUBIC) * np.float32(air_gain(frame))
def grade(lin, frame, linear=True, ev=None):
    global _EV
    p = params(); h, w = lin.shape[:2]; k = w / 1920.0; soft, vig = _masks(h, w, p)
    if _EV is None: _EV = power.exposure_curve()
    dist = getattr(lin, "mist", None); lin = np.asarray(lin).view(np.ndarray)
    if linear:
        im = np.nan_to_num(lin, nan=0, posinf=64, neginf=0).astype(np.float32) * np.float32(2.0 ** (float(_EV[frame - 1]) if ev is None else ev)); im = np.clip(im, 0, 48, out=im); im = im if dist is None else add_mist(im, dist, frame)
        if p["ca"] > 0:                                   # lateral colour, fractions of a pixel in the corners
            ch = list(cv2.split(im))
            for c, sg in ((0, 1), (2, -1)):
                z = 1 + sg * p["ca"] * k / (w / 2); ch[c] = cv2.warpAffine(ch[c], _f([z, 0, (1 - z) * w / 2], [0, z, (1 - z) * h / 2]), (w, h), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
            im = cv2.merge(ch)
        if p["soft"] > 0: im += (cv2.GaussianBlur(im, (0, 0), p["soft"] * k) - im) * soft
        c = np.minimum(im, np.float32(14)); q = cv2.resize(c, (w // 2, h // 2), interpolation=cv2.INTER_AREA); b = np.float32(.55) * _blur(q, 2.5 * k) + np.float32(.28) * _blur(q, 13 * k) + np.float32(.17) * _blur(q, 55 * k)
        e = np.maximum(q.max(2) - np.float32(p["hal_thr"]), 0); e = np.float32(.6) * _blur(e, 4.5 * k) + np.float32(.4) * _blur(e, 15 * k); b = b * np.float32(p["bloom"]) + e[..., None] * _f(1.0, .26, .07) * np.float32(p["halation"])
        im = im * np.float32(1 - p["bloom"]) + cv2.resize(b.astype(np.float32), (w, h), interpolation=cv2.INTER_LINEAR); d = agx(im)
    else: d = lin.astype(np.float32)
    l = cv2.transform(d, _f([.2126, .7152, .0722])).reshape(h, w, 1); d = l + (d - l) * np.float32(p["sat"]); u = 1 - l; mid = np.clip(4 * l * u, 0, 1)
    d += (u * u * u * np.clip(l * 8, 0, 1)) * _f(*p["shadow"]) + (l * l) * _f(*p["high"])
    d += np.float32(p["contrast"]) * (l - np.float32(.42)) * mid                                                       # on luminance: no colour shift
    if p["black"]: d -= np.float32(p["black"]) * u
    if p["lift_hi"]:                                      # lamps, screens and wet glints open up to white like in a photograph; below 60% nothing changes
        q = np.clip((l - np.float32(.64)) * np.float32(1 / .24), 0, 1); d *= 1 + np.float32(p["lift_hi"]) * q * q * (3 - 2 * q)
    d *= vig; amp = np.float32(p["grain"] * min(k, 1)) * (np.float32(.30) + np.float32(.70) * np.sqrt(mid)) * np.clip(np.float32(.25) + l * 7, 0, 1); d += _grain(h, w, frame) * amp
    if "dither" not in _cache or _cache["dither"].shape[:2] != (h, w): _cache["dither"] = np.random.default_rng(3).random((h, w, 1), np.float32)
    return np.clip(d * 255 + np.roll(_cache["dither"], frame * 37 % w, 1), 0, 255).astype(np.uint8)
def write(p, rgb): cv2.imwrite(p, cv2.cvtColor(rgb, cv2.COLOR_RGB2BGR), [cv2.IMWRITE_PNG_COMPRESSION, 2])
if __name__ == "__main__":
    import time; o = sys.argv[1]; os.makedirs(o, exist_ok=True)
    for q in sys.argv[2:]:
        f = int(re.findall(r"f(\d{4})", q)[-1]); a = add_air(read(q), re.sub(r"[^/\\]+$", "", q) + f"air/f{f:04d}.exr", f); t0 = time.time(); g = grade(a, f); write(f"{o}/f{f:04d}.png", g); print(f, a.shape, "lin max %.1f" % a.max(), "median %.4f" % np.median(a), "%.2fs" % (time.time() - t0))
