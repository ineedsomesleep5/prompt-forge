"""O2: loads the table of pieces and puts it into the order the physics uses (loose strands first, bead after bead, then everything on the metal)."""
import json, sys, os, time
from pathlib import Path
import numpy as np
H = Path(__file__).resolve().parent; ROOT = H.parents[1]
sys.path[:0] = [p for p in (str(ROOT / "common"),) if p not in sys.path]
import freefall_common as fc
CACHE = H / "cache"; CACHE.mkdir(exist_ok=True)


def qmul(a, b):
    w, x, y, z = np.moveaxis(a, -1, 0); W, X, Y, Z = np.moveaxis(b, -1, 0)
    return np.stack([w * W - x * X - y * Y - z * Z, w * X + x * W + y * Z - z * Y, w * Y - x * Z + y * W + z * X, w * Z + x * Y - y * X + z * W], -1)


def qrot(q, v):
    u = q[..., 1:]; t = 2 * np.cross(u, v); return v + q[..., :1] * t + np.cross(u, t)


def qaa(axis, ang):                  # axis must be unit
    h = np.asarray(ang)[..., None] * .5; return np.concatenate([np.cos(h), np.sin(h) * axis], -1)


def qvec(w):                         # rotation vector to quaternion
    a = np.linalg.norm(w, axis=-1, keepdims=True); s = np.where(a > 1e-9, np.sin(a / 2) / np.maximum(a, 1e-9), .5); return np.concatenate([np.cos(a / 2), s * w], -1)


def qmin(a, b):                      # smallest rotation taking unit a to unit b
    q = np.concatenate([1 + (a * b).sum(-1, keepdims=True), np.cross(a, b)], -1); n = np.linalg.norm(q, axis=-1, keepdims=True)
    return np.where(n > 1e-6, q / np.maximum(n, 1e-9), np.array([0., 1, 0, 0]))


def unit(v): return v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-12)


def sync():                          # take O3's newest table; the physics and the scene both use this copy, so they can never disagree
    import shutil
    d = newdir("fall")
    for a in ("pieces.npz", "kinds.json"): shutil.copyfile(ROOT / "layout" / a, d / a)
    return d


def load(d=None):
    d = d or cdir("fall"); p, k = d / "pieces.npz", d / "kinds.json"
    z = np.load(p); K = json.loads(Path(k).read_text()); K = K.get("kinds", K) if isinstance(K, dict) else K
    if isinstance(K, dict): K = list(K.values())
    get = lambda d, *n: next((d[x] for x in n if x in d), None)
    names = [d["name"] for d in K]; mass = np.array([float(get(d, "mass", "mass_kg")) for d in K]); half = np.array([np.broadcast_to(get(d, "half", "half_size", "half_size_m"), 3) for d in K], float); cls = [get(d, "material", "material_class", "class") for d in K]
    T = {n: z[n] for n in z.files}; T["pos"] = T["pos"].astype(float); T["quat"] = unit(T["quat"].astype(float)); kd = T["kind"].astype(int); N = len(kd)
    sc = T.get("scale", np.ones(N)).astype(float); sc = sc if sc.ndim == 1 else sc.mean(1); T["scale"] = sc
    loose = np.flatnonzero(T["strand"] >= 0); loose = loose[np.lexsort((T["idx"][loose], T["strand"][loose]))]; T["loose"] = loose; T["fixed"] = np.flatnonzero(T["strand"] < 0)
    T.update(N=N, names=names, cls=np.array(cls)[kd], name=np.array(names)[kd], mass=mass[kd] * sc ** 3, half=half[kd] * sc[:, None], kinds=K, src=str(p))
    return T


PTR = CACHE / ("staged.json" if os.environ.get("O2_STAGE") else "current.json")       # while I bake, only my own scripts see the new parts; all.sh hands over fall, brass and burst together


def cur():                           # which version of each cache is the good one (others may have the old files open)
    p = PTR; c = json.loads(p.read_text()) if p.exists() else {}
    if os.environ.get("O2_QUICK") and "burstq" in c: c["burst"] = c["burstq"]        # my own quick trials; everybody else keeps the last full bake
    return c


def newdir(kind):
    d = CACHE / (kind + time.strftime("_%H%M%S")); d.mkdir(exist_ok=True); return d


def publish(kind, d):
    import shutil
    p = PTR; c = json.loads(p.read_text()) if p.exists() else {}; c[kind] = d.name; p.with_suffix(".tmp").write_text(json.dumps(c)); os.replace(p.with_suffix(".tmp"), p)
    for o in sorted(x for x in CACHE.glob(kind + "_[0-9]*") if x.is_dir())[:-2]:
        if o.name not in c.values() and o.name not in json.loads((CACHE / "current.json").read_text()).values(): shutil.rmtree(o, ignore_errors=True)


def cdir(kind): return CACHE / cur()[kind]
