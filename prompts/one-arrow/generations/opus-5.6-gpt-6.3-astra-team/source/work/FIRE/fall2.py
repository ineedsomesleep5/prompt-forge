"""the caving roof of TURRET2, second version: embers carried in three twisting columns and clumps, power law sizes, cooling with age; same event clock and rafters as fall.py.
-> cache/FIRE/fall2/fall2.npz + .pc2 (f498..756).  venv/Scripts/python.exe work/FIRE/fall2.py"""
import sys, os, math, struct, json, numpy as np; sys.path[:0] = ["core", "work/FIRE"]
from fall import te, X, Y, Z0
F0, F1 = 498, 756; SEG = 5; OUT = "cache/FIRE/fall2"
def make(n=900, seed=411):
    r = np.random.default_rng(seed); g = {}
    # clumps: every puff of the collapse throws one swarm into one of the columns
    np_ = 34; pc = r.choice(3, np_, p=[.27, .47, .26]); pt = np.sort(np.r_[r.uniform(.0, .16, 9), r.uniform(.12, .92, 25)]); pv = r.uniform(11., 25., np_) * np.where(pt < .16, 1.15, .85); pa = r.uniform(0, math.tau, np_); pw = r.gamma(1.3, 1., np_) + .15
    k = r.choice(np_, n, p=pw / pw.sum()); kind = r.choice(3, n, p=[.80, .13, .07])          # 0 in the column, 1 carried off by the wind, 2 heavy pieces that fall in an arc
    g["kind"] = kind; g["col"] = pc[k]; g["born"] = pt[k] + r.exponential(.045, n) * r.uniform(.3, 1.6, n); g["v"] = pv[k] * (1 + r.normal(0, .16, n)) * np.where(kind == 1, .8, 1); g["tau"] = r.uniform(.32, .60, n)
    g["ang"] = pa[k] + r.normal(0, .75, n); g["rad"] = np.abs(r.normal(0, .62, n)) + .05; g["om"] = r.uniform(3.2, 6.0, n) * np.array([1, -1, 1])[g["col"]]; g["jit"] = r.normal(0, 1, (n, 3)); g["fl"] = np.c_[r.uniform(.02, .07, n), r.uniform(6, 13, n), r.uniform(0, math.tau, n)]
    # width: power law, very many hair fine, a few real pieces
    u = r.uniform(0, 1, n); a, lo, hi = 1.75, .008, .075; g["w"] = (lo ** -a + u * (hi ** -a - lo ** -a)) ** (-1 / a); g["len"] = r.uniform(.010, .024, n) * np.where(kind == 2, 1.4, 1)
    g["gain"] = (g["w"] / .012) ** -.45
    g["hot"] = np.clip(r.normal(.86, .13, n), .45, 1.08); g["life"] = np.clip(r.lognormal(math.log(.42), .40, n), .16, 1.1) * (g["w"] / .012) ** .22
    return g, r
def coc(f, FC={}):
    """disc the lens makes of a far point, px at 1920"""
    if not FC: FC.update({int(e["n"]): e for e in json.load(open("core/cams/FILM.json"))["f"]})
    e = FC[f]; l = e["lens"] / 1000; return l * l / (e["fstop"] * (e["focus"] - l)) / .036 * 1920
def wmin(f):
    """narrowest width that is still hit by enough rays: a quarter of the lens disc; what is widened is dimmed by the same factor in the shader"""
    return .24 * min(coc(f), 22.) / (FC_[f]["lens"] / 36 * 1920 / max(40., 134.5 - FC_[f]["loc"][0]))
FC_ = {int(e["n"]): e for e in json.load(open("core/cams/FILM.json"))["f"]}
C = dict(y=np.array([-1.55, .15, 1.85]), lean=np.array([.17, .21, .27]), amp=np.array([.075, .095, .085]), kz=np.array([.62, .50, .70]), ph=np.array([.4, 2.3, 4.4]))
def swirl_field(seed=5):
    r = np.random.default_rng(seed); W = []
    for L in (5.2, 4., 2.9, 2.1, 1.5, 1.1, .8):
        d = r.normal(0, 1, 3); d /= np.linalg.norm(d); a = np.cross(d, r.normal(0, 1, 3)); a /= np.linalg.norm(a); W.append((d * math.tau / L, a * L * .055, r.uniform(0, 6.28), r.uniform(-3, 3)))
    return W
WV = swirl_field()
def pos(g, t):
    """place of every ember at event time t (n, or n x 1) : columns lean with the wind (+y), twist and widen"""
    a = np.maximum(t - g["born"], 0); c = g["col"]; h = g["v"] * g["tau"] * (1 - np.exp(-a / g["tau"])) + 3.4 * a; cy, le, am, kz, ph = (C[k][c] for k in ("y", "lean", "amp", "kz", "ph"))
    R = g["rad"] * (.42 + .115 * h) * np.where(g["kind"] == 1, 1.5, 1); th = g["ang"] + g["om"] * a; w = ph + kz * h - 2.1 * t
    x = X + g["jit"][:, 0] * .5 + am * h * np.sin(w) + R * np.cos(th); y = Y + cy + g["jit"][:, 1] * .22 + le * h + am * h * np.cos(w) + R * np.sin(th); z = Z0 + 6.5 + .35 * g["jit"][:, 2] * .5 + h
    wi = g["kind"] == 1; y = y + np.where(wi, 7.5 * a ** 1.5 * (1 + .4 * g["jit"][:, 1]), 0); z = z - np.where(wi, 3. * a * a, 0)
    he = g["kind"] == 2; s = np.sign(g["jit"][:, 1]) ; y = np.where(he, Y + cy + s * (1.8 + 1.3 * np.abs(g["jit"][:, 0])) * a * 2.2, y); z = np.where(he, Z0 + 6.6 + (4.6 + 1.6 * g["jit"][:, 2]) * a - 4.9 * a * a, z)
    P = np.stack((x, y, z), 1); q = P - (0, 0, 0); gr = np.minimum(a * 3.5, 1.)[:, None]; D = np.zeros_like(P)
    for k, v, p, om in WV: D += v * np.sin(q @ k + p + om * t)[:, None]
    f = g["fl"]; fl = (f[:, 0] * np.minimum(1, a * 6))[:, None] * np.stack((np.cos(f[:, 1] * math.tau * a + f[:, 2]), np.sin(f[:, 1] * math.tau * a + f[:, 2]), .5 * np.cos(f[:, 1] * 5 * a)), 1)
    return P + D * gr * 2.4 + fl
if __name__ == "__main__":
    g, r = make(); n = len(g["w"]); fr = range(F0, F1 + 1); old = np.load("cache/FIRE/fall/fall.npz"); no = int(old["nsp"]) * 4; raw = np.memmap("cache/FIRE/fall/fall.pc2", np.uint8, "r"); nv = struct.unpack("<iiffi", raw[12:32].tobytes()); OA = np.frombuffer(raw[32:].tobytes(), np.float32).reshape(nv[4], nv[1], 3); raf = OA[:, no:]; m = raf.shape[1]
    nvs = n * (SEG + 1) * 2; A = np.zeros((len(fr), nvs + m, 3), np.float32); C0 = np.array((60., 0., 1.7)); prof = np.array([.18, .62, .92, 1., .85, .30]); U = np.linspace(1, 0, SEG + 1)          # tail ... head
    for i, f in enumerate(fr):
        T = te(f); L = [pos(g, np.maximum(T - g["len"] * u * np.clip((T - g["born"]) / .06, .15, 1), g["born"])) for u in U]; on = np.clip((T - g["born"]) / .03, 0, 1)
        P = np.stack(L, 1); d = np.gradient(P, axis=1); d /= np.linalg.norm(d, axis=2, keepdims=True) + 1e-7; s = np.cross(d, np.array((1., 0, 0))); s /= np.linalg.norm(s, axis=2, keepdims=True) + 1e-6
        # never thinner than long: young ones are short, so give each at least its own width as length
        P = P + d * (np.linspace(-.5, .5, SEG + 1)[None, :, None] * g["w"][:, None, None] * 1.2); W = (np.sqrt(g["w"] ** 2 + wmin(f) ** 2) * .5 * on)[:, None, None] * prof[None, :, None]; V = np.stack((P - s * W, P + s * W), 2).reshape(-1, 3); V = np.where(np.repeat(on > 0, (SEG + 1) * 2)[:, None], V, V[:1] * 0 + (X, Y, Z0 + 5.)); A[i, :nvs] = C0 + (V - C0) * .92; A[i, nvs:] = raf[min(f - F0, len(raf) - 1)]
    b = np.arange(n)[:, None, None] * (SEG + 1) * 2 + np.arange(SEG)[None, :, None] * 2; Q = (b + np.array([0, 1, 3, 2])[None, None]).reshape(-1, 4); of = old["faces"]; of = of[of.min(1) >= no] - no + nvs; rep = lambda a: np.repeat(a, (SEG + 1) * 2).astype(np.float32); os.makedirs(OUT, exist_ok=True)
    np.savez(OUT + "/fall2.npz", faces=np.concatenate((Q, of)).astype(np.int32), rest=A[-1], born=np.r_[rep(g["born"]), np.zeros(m)].astype(np.float32), life=np.r_[rep(g["life"]), np.ones(m)].astype(np.float32), hot=np.r_[rep(g["hot"]), np.zeros(m)].astype(np.float32), gain=np.r_[rep(g["gain"]), np.ones(m)].astype(np.float32), heat=np.r_[np.zeros(nvs), old["heat"][no:] * np.repeat(np.random.default_rng(3).uniform(.42, .95, m // 8), 8)].astype(np.float32), rim=np.r_[np.ones(nvs), old["rim"][no:]].astype(np.float32), lco=np.r_[np.zeros((nvs, 3)), old["lco"][no:]].astype(np.float32), F0=F0, nsp=n * SEG, w=np.r_[rep(g["w"]), np.ones(m)].astype(np.float32), wmin=np.array([wmin(f) for f in fr], np.float32))
    with open(OUT + "/fall2.pc2", "wb") as fh: fh.write(b"POINTCACHE2\0" + struct.pack("<iiffi", 1, A.shape[1], float(F0), 1., len(A))); fh.write(A.tobytes())
    print("embers", n, "verts", A.shape, "MB", A.nbytes >> 20, "nan", int(np.isnan(A).sum()), "top", [round(float(A[f - F0, :nvs, 2].max() - Z0), 1) for f in (520, 540, 560, 585, 650, 680, 711)], "w cm pct", (np.percentile(g["w"], [10, 50, 90, 98]) * 100).round(2))
