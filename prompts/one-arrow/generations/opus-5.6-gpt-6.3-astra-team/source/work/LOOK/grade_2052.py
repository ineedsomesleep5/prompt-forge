"""LOOK grade for ONE ARROW: scene-linear EXR (Combined + Mist) -> final display PNG. Pure function of (pixels, film frame): nothing automatic, nothing per section.
  python post/grade.py --shot FILM --frames 1,40 --in a.exr b.exr --out a.png b.png [--set grain=0,exposure=.3]
  python post/grade.py --in-dir render/X/exr --out-dir render/X/png [--jobs 4] [--missing] [--16]       (frame number = last number in the file name)
Settings: post/grade.json: "base" = constants, "tracks" = {name: [[frame, value], ..]} smooth curves over film frames, multiplied/added as noted in settings().
Order: air (post/haze.py) > exposure, white balance > lens (one warp: breathing, slight barrel, red/blue edge, gate weave; soft corners; glare; veil; halation; vignette) > film curve > colour > grain.
Radii are in 1080p pixels and scale with the picture width."""
import os, sys, json, argparse, re, glob, time, math
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
import numpy as np, cv2
from numba import set_num_threads
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); import haze
from kernels import finish, despeckle, calm

def curve(P, f):
    """monotone cubic through (frame, value): no overshoot, no kinks"""
    x = [p[0] for p in P]; y = [p[1] for p in P]; n = len(x)
    if f <= x[0]: return y[0]
    if f >= x[-1]: return y[-1]
    h = [x[i + 1] - x[i] for i in range(n - 1)]; d = [(y[i + 1] - y[i]) / h[i] for i in range(n - 1)]; m = [0.] * n
    for i in range(1, n - 1):
        if d[i - 1] * d[i] > 0: a, b = 2 * h[i] + h[i - 1], h[i] + 2 * h[i - 1]; m[i] = (a + b) / (a / d[i - 1] + b / d[i])
    i = 0
    while f > x[i + 1]: i += 1
    t = (f - x[i]) / h[i]; return y[i] * (1 + 2 * t) * (1 - t) ** 2 + m[i] * h[i] * t * (1 - t) ** 2 + y[i + 1] * t * t * (3 - 2 * t) + m[i + 1] * h[i] * t * t * (t - 1)
_J = {}
def settings(frame, extra=None):
    """base values; a track of the same name replaces the base value at this frame ("exposure", "temp", "haze_vis", "veil", "sat" ..)"""
    p = os.path.join(HERE, "grade.json"); t = os.path.getmtime(p)
    if _J.get("t") != t: _J.update(t=t, d=json.load(open(p, encoding="utf-8")))
    d = _J["d"]; S = dict(d["base"])
    for k, P in d.get("tracks", {}).items(): S[k] = curve(P, frame)
    S.update(extra or {}); return S

DEPTH = {}
class Incomplete(ValueError): pass
def read(path):
    """-> rgb float32 HxWx3, mist HxW (or HxWx2: mist, depth) or None"""
    if not path.lower().endswith(".exr"):
        a = cv2.imread(path, cv2.IMREAD_UNCHANGED); s = 65535. if a.dtype == np.uint16 else 255.; a = a[..., 2::-1].astype(np.float32) / s
        return np.where(a <= .04045, a / 12.92, ((a + .055) / 1.055) ** 2.4).astype(np.float32), None
    import OpenEXR
    with open(path, "rb") as f: want = max(1, f.read(65536).count(b"chunkCount\0int\0"))
    with OpenEXR.File(path, separate_channels=True) as f:      # a cut-off or half-written file loses its parts silently: count them
        ch = {}; have = len(f.parts)
        for p in f.parts:
            for k, c in p.channels.items(): ch[k] = np.asarray(c.pixels)
    if have < want or not any(k == "R" or k.endswith(".R") for k in ch): raise Incomplete(f"{path}: {have} of {want} parts readable")
    def pick(s):
        ks = [k for k in ch if k == s or k.endswith("." + s)]; q = [k for k in ks if "Combined" in k] or [k for k in ks if "." not in k] or ks; return ch[q[0]]
    rgb = np.stack([pick(c) for c in "RGB"], -1).astype(np.float32); mk = [k for k in ch if "mist" in k.lower()]; dk = [k for k in ch if "depth" in k.lower()]
    if mk and dk: return np.nan_to_num(rgb, nan=0., posinf=60., neginf=0.), np.stack([np.asarray(ch[mk[0]], np.float32), np.nan_to_num(np.asarray(ch[dk[0]], np.float32), nan=1e10, posinf=1e10)], -1)
    return np.nan_to_num(rgb, nan=0., posinf=60., neginf=0.), (np.asarray(ch[mk[0]], np.float32) if mk else None)

def blur(a, s):
    if s < .3: return a
    k = max(1, int(s / 2.5)); h, w = a.shape[:2]
    if k > 1:
        b = cv2.resize(a, (max(8, w // k), max(8, h // k)), interpolation=cv2.INTER_AREA)
        return cv2.resize(cv2.GaussianBlur(b, (0, 0), s / k, borderType=cv2.BORDER_REPLICATE), (w, h), interpolation=cv2.INTER_CUBIC if k < 12 else cv2.INTER_LINEAR)
    return cv2.GaussianBlur(a, (0, 0), s, borderType=cv2.BORDER_REPLICATE)

def mats(x):
    """cross talk of the film layers: 0 = none (video, neon), 1 = full ACES (flames go cream too early)"""
    A = (1 - x) * np.eye(3) + x * np.array([[.59719, .35458, .04823], [.07600, .90834, .01566], [.02840, .13383, .83777]]); B = np.linalg.inv(A); return A, B / B.sum(1, keepdims=True)
def noise(h, w, frame, px, k):
    rng = np.random.Generator(np.random.SFC64(90001 + int(frame))); a = rng.standard_normal((h, w, 4), dtype=np.float32); s = px * k * .62
    if s > .25: a = cv2.GaussianBlur(a, (0, 0), s); a /= a[::7, ::7].std()
    return a
def weave(f, amp):
    """gate weave in pixels: slow drift plus a little pin jitter, pure function of the frame"""
    s = lambda p, q: math.sin(f * p + q); return amp * (.6 * s(.131, 1.1) + .4 * s(.317, 4.2) + .22 * s(1.93, .3)), amp * (.6 * s(.113, 2.7) + .4 * s(.271, .8) + .22 * s(2.37, 5.1))

def lens(a, S, frame, k):
    """one resample for everything the glass and the gate do to the geometry"""
    h, w = a.shape[:2]; wx, wy = weave(frame, S["weave"] * k); c = haze.cams().get(int(frame)); foc = c["focus"] if c else 3.
    br = S["breath"] * (1 / max(foc, .12)) / (1 / .12); z = 1 + S["overscan"] + br; k1 = S["barrel"]
    Y, X = np.mgrid[0:h, 0:w].astype(np.float32); nx = (X + .5 - w / 2) / (w / 2); ny = (Y + .5 - h / 2) / (w / 2); r2 = nx * nx + ny * ny; o = np.empty_like(a)
    for i, ca in ((0, -S["ca"]), (1, 0.), (2, S["ca"])):
        q = (1 + (k1 + ca) * r2) / z; o[..., i] = cv2.remap(a[..., i], nx * q * (w / 2) + w / 2 - .5 + wx, ny * q * (w / 2) + h / 2 - .5 + wy, cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
    return np.maximum(o, 0), r2

def grade(rgb, mist, frame, extra=None, deep=False):
    S = settings(frame, extra); h, w = rgb.shape[:2]; k = w / 1920.
    a = np.clip(rgb, 0, S["clip"]).astype(np.float32)
    if S["despeckle"]: b = np.empty_like(a); despeckle(a, float(S["despeckle"]), b); a = b
    if S["haze"] and mist is not None and mist.shape[:2] == a.shape[:2]:
        z = mist[..., 1] if mist.ndim == 3 else None; mi = mist if z is None else mist[..., 0]; a = haze.add(a, calm(mi, a, k), frame, {q[5:]: v for q, v in S.items() if q.startswith("haze_")}, z)
    a *= np.float32([2 ** (S["exposure"] + S["temp"]), 2 ** (S["exposure"] + S["tint"]), 2 ** (S["exposure"] - S["temp"])])
    if S["shade"]:                                   # opens the deep shadows by so many stops (a fill light), everything above the knee stays
        Y = cv2.GaussianBlur(a.max(-1), (0, 0), 2.5 * k); a = a * (2 ** (S["shade"] / (1 + (Y / S["shade_knee"]) ** 2)))[..., None]
    a, r2 = lens(a, S, frame, k)
    if S["corner"]:                                  # the edge of the image circle: softer, never the middle
        m = np.clip((r2 - .30) / .95, 0, 1)[..., None] ** 1.3 * min(1., S["corner"]); a = a * (1 - m) + cv2.GaussianBlur(a, (0, 0), 2.6 * k) * m
    if S["soft"]: a = cv2.GaussianBlur(a, (0, 0), max(.2, S["soft"] * k))
    hl = a / (1 + a.max(-1, keepdims=True) / 24)     # what the glass throws around: very hot things count, but not without limit
    if S["glare"]:
        ws = np.array([.50, .28, .15, .07]); gl = sum(float(q) * blur(hl, s * k) for q, s in zip(ws, (3.5, 13, 48, 150))); a = a * (1 - S["glare"]) + gl * S["glare"]
    if S["veil"]:                                    # veiling glare: the whole lens lights up when fire fills it
        a = a + S["veil"] * (.6 * blur(hl, 420 * k) + .4 * hl.mean((0, 1))) * np.float32([1.0, .86, .74])
    if S["streak"]:                                  # faint horizontal smear of the hottest points
        e = np.maximum(a.max(-1) - 6, 0); e = cv2.GaussianBlur(cv2.resize(e, (w // 4, h // 2), interpolation=cv2.INTER_AREA), (0, 0), sigmaX=60 * k, sigmaY=.6); a = a + (cv2.resize(e, (w, h)) * S["streak"])[..., None] * np.float32([.85, .8, 1.])
    if S["halation"]:                                # light through the film base: red first, a little orange
        Y = a.max(-1); e = np.maximum(Y - S["hal_knee"], 0); e = e / (1 + e / 9); hh = .6 * blur(e, S["hal_px"] * k) + .4 * blur(e, S["hal_px"] * 3.2 * k); a = a + (hh * S["halation"])[..., None] * np.float32([1.0, .26, .06])
    if S.get("crisp"):                               # acutance of a good film scan: fine edges and a little local contrast, softly limited so nothing gets a halo
        Y = cv2.log(a @ np.float32([.25, .65, .10]) + np.float32(.006)) * np.float32(1.4427); d = S["crisp"] * (Y - cv2.GaussianBlur(Y, (0, 0), 1.15 * k + .15)) + .25 * S["crisp"] * (Y - cv2.GaussianBlur(Y, (0, 0), 4.5 * k)); a = a * cv2.exp(.20 * np.tanh(d / .20) * np.float32(.693147))[..., None]
    out = np.empty((h, w, 3), np.uint16 if deep else np.uint8)
    finish(np.ascontiguousarray(a, np.float32), noise(h, w, frame, S["grain_px"], k), *mats(S["crosstalk"]), S["vignette"], 1.0, S["contrast"], np.float64(S["toe"]), S["hue"], S["sat"], S["blue_calm"], S["warm_sat"], np.float64(S["shadow_rgb"]), np.float64(S["high_rgb"]), S["grain"], S["grain_chroma"], deep, out)
    return out

_C = {}
def frame_of(path):
    """(rgb, mist, prep for steady) of one EXR, the last few are kept: neighbours are needed five times"""
    import steady; key = (path, os.path.getmtime(path))
    if key not in _C:
        while len(_C) >= 6: _C.pop(next(iter(_C)))
        rgb, m = read(path); rgb = np.minimum(rgb, 60); _C[key] = (rgb, m, steady.prep(rgb))
    return _C[key]
def neighbours(path, r):
    """the same file name with the frame number +-1 .. +-r, as far as the files exist"""
    q = re.search(r"(\d+)(\.exr)$", path, re.I); out = []
    if not q: return out
    for d in [x for i in range(1, r + 1) for x in (-i, i)]:
        n = path[:q.start()] + str(int(q.group(1)) + d).zfill(len(q.group(1))) + q.group(2)
        if os.path.exists(n):
            try: out.append(frame_of(n)[2])
            except (Incomplete, OSError, RuntimeError): pass
    return out

def job(t):
    src, dst, frame, extra, deep, one = t
    if one: cv2.setNumThreads(2); set_num_threads(2)
    for i in range(4):
        try:
            r = int(settings(frame, extra).get("steady", 0))
            if r and src.lower().endswith(".exr"):
                import steady; N = neighbours(src, r); rgb, m, c = frame_of(src); rgb = steady.steady(c, N) if N else rgb
            else: rgb, m = read(src)
            break
        except (Incomplete, OSError, RuntimeError) as e:      # still being written? wait a little; really broken: no picture, and say so
            if i == 3: print("!! BROKEN EXR, not graded:", str(e)[:160], flush=True); return "!!" + src
            time.sleep(1.5)
    o = grade(rgb, m, frame, extra, deep)
    os.makedirs(os.path.dirname(os.path.abspath(dst)), exist_ok=True); tmp = dst + f".{os.getpid()}.png"; cv2.imwrite(tmp, o, [cv2.IMWRITE_PNG_COMPRESSION, 2])
    for i in range(40):
        try: os.replace(tmp, dst); return dst
        except PermissionError:
            if i == 39: os.remove(tmp); raise
            time.sleep(.25)

def main():
    p = argparse.ArgumentParser(); p.add_argument("--shot", default="FILM"); p.add_argument("--frames"); p.add_argument("--in", dest="i", nargs="*"); p.add_argument("--out", nargs="*")
    p.add_argument("--in-dir"); p.add_argument("--out-dir"); p.add_argument("--jobs", type=int, default=4); p.add_argument("--missing", action="store_true"); p.add_argument("--set", default=""); p.add_argument("--16", dest="deep", action="store_true")
    z = p.parse_args(); ex = {k: float(v) for k, v in (q.split("=") for q in z.set.split(",") if q)}
    src = z.i or sorted(glob.glob(os.path.join(z.in_dir, "*.exr"))); num = lambda f: int((re.findall(r"\d+", os.path.splitext(os.path.basename(f))[0]) or [0])[-1])
    fr = [int(float(f)) for f in z.frames.split(",")] if z.frames else [num(f) for f in src]
    dst = z.out or [os.path.join(z.out_dir, os.path.splitext(os.path.basename(f))[0] + ".png") for f in src]
    if not len(src) == len(dst) == len(fr): sys.exit(f"grade: {len(src)} inputs, {len(dst)} outputs, {len(fr)} frames do not match")
    n = min(z.jobs, 4, len(src)); T = [(s, d, f, ex, z.deep, n > 2) for s, d, f in zip(src, dst, fr) if not (z.missing and os.path.exists(d) and os.path.getmtime(d) > os.path.getmtime(s))]; t = time.time()
    if n > 1 and len(T) > 6:
        import multiprocessing as mp
        R = [job(T[0])]
        with mp.Pool(n) as P: R += list(P.imap_unordered(job, T[1:], chunksize=max(1, min(24, len(T) // (3 * n)))))
    else: R = [job((*q[:5], False)) for q in T]
    bad = [r for r in R if r and r.startswith("!!")]; print(f"GRADED {len(T)-len(bad)} frames in {time.time()-t:.1f}s" + (f", {len(bad)} BROKEN: render again" if bad else ""))
    if bad: sys.exit(3)
if __name__ == "__main__": main()
