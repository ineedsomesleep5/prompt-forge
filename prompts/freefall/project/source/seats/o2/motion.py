"""O2: where every row is at physical time t. Reads the cache on disk, so any time stands alone.
state(t) -> pos (N,3), quat (N,4 wxyz), scale (N; 0 = hidden), world. shards(t) -> the same for broken pieces. lamp_level(t) -> brightness per lamp."""
import numpy as np
from table import *
T = load(); _c = {}


def _open():
    if "fall" not in _c:
        for k in ("fall", "burst"):
            if k in cur():
                d = cdir(k); t = np.load(d / (k + ".npz"))["t"]; _c[k] = (t, np.load(d / (k + "_p.npy"), mmap_mode="r"), np.load(d / (k + "_q.npy"), mmap_mode="r"))
    return _c


def _mix(tab, t, cubic):
    tk, P, Q = tab; i = int(np.clip(np.searchsorted(tk, t, side="right") - 1, 0, len(tk) - 2)); h = tk[i + 1] - tk[i]; u = float(np.clip((t - tk[i]) / h, 0, 1)); a, b = np.asarray(P[i], float), np.asarray(P[i + 1], float)
    if cubic:
        va = (b - np.asarray(P[i - 1], float)) / (tk[i + 1] - tk[i - 1]) if i > 0 else (b - a) / h; vb = (np.asarray(P[i + 2], float) - a) / (tk[i + 2] - tk[i]) if i + 2 < len(tk) else (b - a) / h
        p = (2 * u ** 3 - 3 * u * u + 1) * a + (u ** 3 - 2 * u * u + u) * h * va + (3 * u * u - 2 * u ** 3) * b + (u ** 3 - u * u) * h * vb
    else: p = a + (b - a) * u
    qa, qb = np.asarray(Q[i], float), np.asarray(Q[i + 1], float); qb = np.where((qa * qb).sum(1, keepdims=True) < 0, -qb, qb); return p, unit(qa + (qb - qa) * u)


def _extra():
    if "x" not in _c:
        d = cdir("burst"); b = np.load(d / "burst.npz"); _c["x"] = {k: b[k] for k in b.files}; z = np.load(d / "shards.npz"); _c["s"] = {k: z[k] for k in z.files}; _c["sh"] = (z["t"], np.load(d / "shards_p.npy", mmap_mode="r"), np.load(d / "shards_q.npy", mmap_mode="r"))
    return _c


def _fx():                           # the touch in the fall: a drop without its corner, the corner, splinters
    if "fx" not in _c:
        d = cdir("fall"); z = np.load(d / "fall.npz"); _c["fx"] = {k[3:]: z[k] for k in z.files if k.startswith("fx_")} if "fx_t" in z.files else {}
        if _c["fx"]: _c["fxt"] = (z["t"], np.load(d / "fx_p.npy"), np.load(d / "fx_q.npy"))
    return _c["fx"]


def has_burst(): return "burst" in cur()


def state(t, visible_at=None):
    """visible_at: the time that decides which pieces are whole or broken (the middle of the shutter)"""
    c = _open(); t = float(t); s = T["scale"].copy()
    if t < fc.T_HIT or "burst" not in c: p, q = _mix(c["fall"], min(t, fc.T_HIT), True); p[:, 2] += fc.HUNG_Z - float(fc.drop(min(t, fc.T_HIT)))
    else: p, q = _mix(c["burst"], t, False)
    fx = _fx(); vt = t if visible_at is None else visible_at
    if fx and float(fx["t"]) <= vt < fc.T_HIT: s[int(fx["row"])] = 0.
    if vt >= fc.T_HIT and T["N"] > 31050: s[31050] = 0.                   # was the touched crystal when the burst was approved
    if has_burst(): s = np.where(_extra()["x"]["toff"] <= (t if visible_at is None else visible_at), 0., s)
    return p, q, s


def shard_info():
    if not has_burst(): return None
    S = _extra()["s"]; fx = _fx(); names = [str(n) for n in S["names"]] if "names" in S else [d["name"] for d in json.loads((H / "shards.json").read_text())]
    if not fx: return dict(kind=S["kind"], names=names, half=S["half"], scale=S["scale"])
    return dict(kind=np.r_[S["kind"], fx["kind"]], names=names, half=np.vstack([S["half"], fx["half"]]), scale=np.r_[S["scale"], fx["scale"]])


def shards(t, visible_at=None):
    c = _extra(); S = c["s"]; v = float(t if visible_at is None else visible_at); t = float(t); p, q = _mix(c["sh"], max(t, fc.T_HIT), False); s = np.where(S["ton"] <= v, S["scale"], 0.); h = np.sort(S["half"], 1)[:, 1]; fx = _fx()
    if fx:
        a, b = _mix(c["fxt"], min(t, fc.T_HIT), True); a[:, 2] += fc.HUNG_Z - float(fc.drop(min(t, fc.T_HIT))); p = np.vstack([p, a]); q = np.vstack([q, b]); s = np.r_[s, np.where((v >= float(fx["t"])) & (v < fc.T_HIT), fx["scale"], 0.)]; h = np.r_[h, np.sort(fx["half"], 1)[:, 1]]
    return p, q, s, h


_B0, _B1 = float(fc.phys(232)), float(fc.phys(258))
def _breath(t): return float(np.sin(np.pi * np.clip((t - _B0) / (_B1 - _B0), 0, 1)) ** 1.5)          # frames 232 to 258: real time for a moment, the lamps shudder


def lamp_level(t):
    """60 lamps: a small dip at each parting wire, steady in the fall, then each one flares and dies"""
    t = float(t); n = max(int(T["lamp"].max()) + 1, 60); k = np.arange(n); a = np.full(n, 9.)
    if has_burst(): a = _extra()["x"]["lamp_t"]
    d = t - a; e = _breath(t); dip = 1 - e * (.10 + .30 * np.maximum(np.sin(t * (95 + 17 * np.sin(k * 5.3)) + k * 2.4), 0) ** 2 * (.4 + .6 * (np.sin(k * 12.9898) * 43758.5453 % 1)))
    fl = np.where((d > -.012) & (d <= 0), .72 + .28 * np.sin(k * 2.1 + t * 2600), 1.); return (T["lamp_gain"][:n] if "lamp_gain" in T else 1.) * np.clip(np.where(d <= 0, .86 * fl + .14 * (d > -.0035), np.exp(-np.maximum(d, 0) / .007)), 0, 1) * dip


def power_cable(t):
    """centre line(s) of the cloth-covered cable, world: one line until it tears at frame 418, then [upper part, lower part]"""
    if "pc" not in _c: z = np.load(cdir("power") / "power.npz"); _c["pc"] = {k: z[k] for k in z.files}
    z = _c["pc"]; tk, P, c = z["t"], z["p"], int(z["cut"]); t = float(np.clip(t, tk[0], tk[-1])); i = int(np.clip(np.searchsorted(tk, t, side="right") - 1, 0, len(tk) - 2)); u = (t - tk[i]) / (tk[i + 1] - tk[i]); p = P[i] * (1 - u) + P[i + 1] * u
    return [p] if t < float(z["tear"]) else [p[:c], p[c:]]
