"""Shop-window mannequins as signed distance fields -> meshes (surface nets), numpy only. Front = -y, z up, metres."""
import numpy as np
def nets(f, lo, hi, h):
    lo, hi = np.array(lo, float), np.array(hi, float); n = np.ceil((hi - lo) / h).astype(int) + 1; ax = [lo[i] + np.arange(n[i]) * h for i in range(3)]; X, Y, Z = np.meshgrid(*ax, indexing="ij"); F = f(np.stack([X, Y, Z], -1)).astype(np.float32)
    P = np.zeros((*(n - 1), 3), np.float64); C = np.zeros(n - 1); E = []
    for a in range(3):
        s0 = [slice(None)] * 3; s1 = [slice(None)] * 3; s0[a] = slice(0, -1); s1[a] = slice(1, None); A, B = F[tuple(s0)], F[tuple(s1)]; m = (A < 0) != (B < 0); idx = np.argwhere(m); t = A[m] / (A[m] - B[m]); p = idx.astype(float); p[:, a] += t; E.append((a, idx, A[m] < 0)); u, w = [k for k in range(3) if k != a]
        for du in (-1, 0):
            for dw in (-1, 0):
                c = idx.copy(); c[:, u] += du; c[:, w] += dw; ok = np.all((c >= 0) & (c < n - 1), 1); np.add.at(P, tuple(c[ok].T), p[ok]); np.add.at(C, tuple(c[ok].T), 1)
    act = C > 0; ids = -np.ones(n - 1, int); ids[act] = np.arange(act.sum()); V = P[act] / C[act][:, None] * h + lo; Q = []
    for a, idx, neg in E:
        u, w = [k for k in range(3) if k != a]; q = []
        for du, dw in ((-1, -1), (0, -1), (0, 0), (-1, 0)): c = idx.copy(); c[:, u] += du; c[:, w] += dw; ok = np.all((c >= 0) & (c < n - 1), 1); r = -np.ones(len(c), int); r[ok] = ids[tuple(c[ok].T)]; q.append(r)
        q = np.stack(q, 1); fl = neg if a != 1 else ~neg; q[~fl] = q[~fl][:, ::-1]; Q.append(q[(q >= 0).all(1)])
    return V, np.vstack(Q)
def smin(a, b, k): h = np.clip(.5 + .5 * (b - a) / k, 0, 1); return b * (1 - h) + a * h - k * h * (1 - h)
def cone(p, a, b, ra, rb):
    a, b = np.array(a, float), np.array(b, float); ba = b - a; t = np.clip(((p - a) @ ba) / (ba @ ba), 0, 1); return np.linalg.norm(p - a - t[..., None] * ba, axis=-1) - (ra + (rb - ra) * t)
def ell(p, c, r): r = np.array(r, float); q = (p - np.array(c)) / r; k = np.linalg.norm(q, axis=-1); return (k - 1) * r.min() * np.where(k < 1, 1, np.minimum(1.4, 1 + .2 * k))
FEM = np.array([(.76, .070, .050, 0), (.80, .118, .082, .004), (.86, .158, .106, .012), (.93, .172, .118, .014), (1.0, .160, .105, .006), (1.06, .134, .090, 0), (1.12, .119, .082, -.004), (1.19, .127, .088, -.008), (1.28, .143, .100, -.008), (1.36, .152, .096, 0), (1.42, .150, .078, .006), (1.47, .110, .062, .012), (1.51, .058, .052, .012), (1.55, .046, .048, .008), (1.60, .046, .048, .002)])
MAL = np.array([(.78, .080, .06, 0), (.82, .140, .098, .004), (.88, .165, .112, .010), (.95, .166, .112, .010), (1.02, .158, .104, .004), (1.10, .150, .098, 0), (1.18, .156, .102, -.004), (1.28, .172, .114, -.006), (1.38, .186, .116, 0), (1.45, .184, .092, .006), (1.50, .130, .072, .012), (1.54, .066, .060, .012), (1.59, .056, .056, .008), (1.64, .055, .056, .002)])
def torso(p, tab, bend=0.0):
    z = p[..., 2]; rx = np.interp(z, tab[:, 0], tab[:, 1]); ry = np.interp(z, tab[:, 0], tab[:, 2]); cy = np.interp(z, tab[:, 0], tab[:, 3]); cx = bend * np.sin(np.clip((z - .85) / .7, 0, 1) * np.pi)
    k = (np.abs((p[..., 0] - cx) / rx) ** 2.25 + np.abs((p[..., 1] - cy) / ry) ** 2.25) ** (1 / 2.25); d = (k - 1) * np.minimum(rx, ry); return np.maximum(np.maximum(d, tab[0, 0] - z), z - tab[-1, 0])
def skeleton(male, pose):
    s = 1.03 if male else 1.0; w = .180 if male else .150; J = {}
    for sd, k in ((-1, "L"), (1, "R")):
        P = dict(pose.get(k, {})); J["hip" + k] = np.array([sd * .088, .005, .90 * s]); J["knee" + k] = J["hip" + k] + np.array(P.get("knee", (sd * .012, -.02, -.42 * s))); J["ank" + k] = J["knee" + k] + np.array(P.get("ank", (0, .02, -.40 * s)))
        J["sho" + k] = np.array([sd * w, .010, 1.425 * s]); J["elb" + k] = J["sho" + k] + np.array(P.get("elb", (sd * .075, .02, -.265))); J["wri" + k] = J["elb" + k] + np.array(P.get("wri", (sd * .02, -.075, -.225)))
    return J
def body(male=False, pose={}, arms=("L", "R"), hands=True):
    tab = MAL if male else FEM; J = skeleton(male, pose); q = 1.18 if male else 1.0
    def f(p):
        d = torso(p, tab, pose.get("bend", 0))
        if not male:
            for s in (-1, 1): d = smin(d, ell(p, (s * .068 + pose.get("bend", 0), -.078, 1.285), (.058, .058, .060)), .035)
        for s in (-1, 1): d = smin(d, ell(p, (s * .072, .062, .885), (.085, .080, .095)), .05)
        for k in "LR":
            d = smin(d, cone(p, J["hip" + k], J["knee" + k], .082 * q, .050 * q), .035); c = J["knee" + k]; a = J["ank" + k]; d = smin(d, cone(p, c, a, .046 * q, .029 * q), .02); m = c * .70 + a * .30 + np.array([0, .022, 0]); d = smin(d, ell(p, m, (.047 * q, .047 * q, .12)), .03)
            toe = a + np.array([0, -.125, -.055 if not male else -.045]); d = smin(d, cone(p, a + np.array([0, .012, -.03]), toe, .032 * q, .022 * q), .02)
            if k in arms:
                S, E, W = J["sho" + k], J["elb" + k], J["wri" + k]; d = smin(d, ell(p, S - np.array([(-1 if k == 'L' else 1) * .012, 0, .004]), (.042 * q, .041 * q, .048 * q)), .070); d = smin(d, cone(p, S, E, .0355 * q, .0285 * q), .025); d = smin(d, cone(p, E, W, .0290 * q, .0185 * q), .012)
                if hands:
                    u = (W - E) / np.linalg.norm(W - E); sd = -1 if k == "L" else 1; side = np.cross(u, [sd, 0, 0]); side /= np.linalg.norm(side) + 1e-9; pal = W + u * .055; d = smin(d, cone(p, W, pal, .021 * q, .024 * q), .012); nrm = np.cross(u, side)
                    for i in range(4): a0 = pal + side * (i - 1.5) * .0165; a1 = a0 + u * .038 + nrm * .004 * sd; a2 = a1 + u * .038 + nrm * .016 * sd; d = smin(d, cone(p, a0, a1, .0088, .008), .005); d = smin(d, cone(p, a1, a2, .008, .0062), .003)
                    t0 = W + u * .02 - side * .02; t1 = t0 + u * .05 - side * .028 + nrm * .01 * sd; d = smin(d, cone(p, t0, t1, .0105, .0075), .006)
        return d
    return f, J, tab
def head(p):
    """p relative to the chin-to-crown centre. 0.232 tall"""
    x, y, z = p[..., 0], p[..., 1], p[..., 2]; q = np.stack([np.abs(x), y, z], -1); d = ell(p, (0, .010, .030), (.074, .092, .086)); d = smin(d, ell(p, (0, -.026, -.045), (.055, .056, .070)), .035); d = smin(d, ell(p, (0, -.055, -.095), (.020, .018, .016)), .02)
    d = smin(d, ell(q, (.038, -.058, -.018), (.018, .013, .015)), .03); d = -smin(-d, ell(q, (.031, -.094, .012), (.019, .016, .011)), .014); d = smin(d, ell(q, (.031, -.0715, .011), (.0145, .012, .0085)), .003); d = smin(d, ell(q, (.030, -.078, .031), (.022, .008, .005)), .010)
    d = smin(d, cone(p, (0, -.080, .018), (0, -.103, -.024), .0055, .0085), .010); d = smin(d, ell(q, (.008, -.094, -.028), (.0065, .009, .006)), .005); d = smin(d, ell(p, (0, -.084, -.053), (.019, .0055, .0048)), .005); d = smin(d, ell(p, (0, -.083, -.064), (.015, .0062, .0056)), .004); d = smin(d, ell(q, (.075, .012, -.004), (.007, .016, .028)), .006)
    return smin(d, cone(p, (0, .012, -.07), (0, .018, -.18), .041, .044), .02)
def paint(V, eye=(.16, .22, .28), lid=(.25, .33, .42), lip=(.42, .12, .13), hair=(.10, .06, .04)):
    """vertex colours for a painted face"""
    x, y, z = np.abs(V[:, 0]), V[:, 1], V[:, 2]; C = np.tile(np.array([.56, .38, .29]), (len(V), 1)); fr = y < -.045
    def put(m, c, k=1.0): C[m] = C[m] * (1 - k) + np.array(c) * k
    E = lambda cx, cz, rx, rz: ((x - cx) / rx) ** 2 + ((z - cz) / rz) ** 2
    put(fr & (E(.044, -.028, .022, .017) < 1), (.62, .28, .25), .35); put(fr & (E(.031, .019, .021, .012) < 1), lid, .55); put(fr & (E(.031, .011, .0150, .0062) < 1), (.74, .72, .66)); put(fr & (E(.030, .011, .0058, .0060) < 1), eye); put(fr & (E(.030, .011, .0028, .003) < 1), (.01, .01, .01)); put(fr & (np.abs(E(.031, .012, .0165, .0076) - 1) < .20) & (z > .011), (.03, .02, .02)); put(fr & (E(.032, .0375 , .021, .0036) < 1), hair, .8); put(fr & (E(0, -.0585, .0205, .0098) < 1), lip)
    return C
