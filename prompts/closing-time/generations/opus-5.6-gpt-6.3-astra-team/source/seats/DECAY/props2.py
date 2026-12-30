"""Second round of the bigger props: umbrella with ribs, stroller seat with folds and straps. Used by props.py"""
from soup import *
from mathutils import noise as mn, Vector


def umbrella(P, S, x, y, rot, r):
    """eight ribs, cloth hanging between them, one panel torn, one rib bent, lying on its rim and handle. P = props module"""
    cl, st, wd = P.paint("umbrella", (.045, .040, .060), .75, 0, .55), P.paint("umb_steel", (.38, .37, .35), .38, .9, .45), P.paint("umb_wood", (.17, .085, .035), .45, 0, .4)
    R0, nr, sub = .50, 9, 8

    def pt(k, u):                                   # k 0..1 from tip to rim, u = angle in panels
        f = u - math.floor(u); sag = 4 * f * (1 - f); th = k * 1.12
        rad = R0 * math.sin(th) / math.sin(1.12) * (1 - .115 * sag * k ** 1.5)
        z = -.30 * (1 - math.cos(th)) / (1 - math.cos(1.12)) + .045 * sag * k * k * (1 if int(u) % 3 else .3) - .012 * sag * math.sin(k * 9) + .010 * mn.noise(Vector((u * 2.3, k * 4, 5)))
        a = u * math.pi / 4; return np.array([rad * math.cos(a), rad * math.sin(a), z])

    n = 8 * sub; v = [pt(i / nr, j / sub) for i in range(nr + 1) for j in range(n)]; f = []
    for i in range(nr):
        for j in range(n):
            pn, jj = j // sub, j % sub
            if pn == 5 and i > 2 and not (jj < 2 + (i * 7 % 3 == 0) or jj >= sub - 1 - (i % 2)): continue
            f.append((i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j))
    parts = [(np.array(v), f, cl)]
    for q in range(8):
        L = [pt(k, q) - np.array([0, 0, .004]) for k in np.linspace(.02, 1.035, 9)]
        if q == 5: L = L[:6] + [L[5] + np.array([.03, -.05, .05]), L[5] + np.array([.05, -.10, .13])]
        parts.append((*tube(L, .0019, 5), st)); parts.append((*tube([[0, 0, -.30], pt(.52, q)], .0016, 4), st))
    parts.append((*tube([(0, 0, .055), (0, 0, 0), (.002, 0, -.35), (.010, .004, -.60), (.012, .004, -.68)], [.003, .005, .005, .005, .005], 8), st))
    ring = [(.020 * math.cos(t), .020 * math.sin(t), z) for z in (-.29, -.32) for t in np.arange(8) * math.pi / 4]
    parts.append((np.array(ring), [(j, (j + 1) % 8, 8 + (j + 1) % 8, 8 + j) for j in range(8)], st))
    hook = P.smooth_path([(.012, .004, -.66), (.013, .004, -.76), (.026, .004, -.815), (.055, .004, -.825), (.076, .004, -.80), (.078, .004, -.775)], 4)
    parts.append((*tube(hook, .0095, 9), wd))
    lowest = lambda pts, t: (pts @ rotx(np.array([t]))[0].T)[:, 2].min()
    best = min(np.linspace(1.6, 2.5, 60), key=lambda t: abs(lowest(parts[0][0], t) - lowest(parts[-1][0], t)))
    M = rotz(np.array([rot]))[0] @ rotx(np.array([best]))[0]; low = min((p[0] @ M.T)[:, 2].min() for p in parts)
    for v, f, m in parts: S.add(v, f, m, M[None], [(x, y, -low + .001)])
    P.reg("an umbrella with one torn panel and a bent rib", (x, y, .35), 1.0, "it was raining that night too")


def seat(P, S, w, rot, cl, bk):
    """stroller seat: hammock with folds, piping, seams, two webbing straps, one torn. w(a, b, z) = stroller space to world"""
    prof = P.smooth_path([(-.24, .47, 0), (-.16, .41, 0), (-.05, .355, 0), (.04, .345, 0), (.09, .42, 0), (.13, .55, 0), (.17, .68, 0), (.20, .80, 0), (.225, .86, 0)], 3)[:, :2]
    m, nu = len(prof), 16

    def at(i, u, lift=0.0):
        a, z = prof[i]; t = i / (m - 1); lap = math.exp(-((t - .38) / .16) ** 2)
        fold = .010 * mn.noise(Vector((u * 3.1 + z * 5, t * 5.0, 3.3))) + .007 * math.sin(u * 9 + t * 21) * lap + .009 * abs(mn.noise(Vector((u * 7, t * 11, 1.7)))) + .018 * math.cos(abs(u) * 26) * max(0, abs(u) - .7)
        up = z > .42
        return w(a + .038 * (1 - u * u) * (.7 if z > .4 else 0) + fold * up, .187 * u, z - .060 * (1 - u * u) * (1 if z < .5 else .35) + fold * (not up) + .012 * (abs(u) > .97) + lift)

    v = [at(i, 2 * j / nu - 1) for i in range(m) for j in range(nu + 1)]; k = nu + 1
    S.add(v, [(i * k + j, i * k + j + 1, (i + 1) * k + j + 1, (i + 1) * k + j) for i in range(m - 1) for j in range(nu)], cl)
    pip, web = P.paint("strl_piping", (.22, .20, .17), .9, 0, .5), P.paint("strl_web", (.05, .05, .055), .9, 0, .6)
    for u in (-1, 1): P.pipe(S, [at(i, u, .003) for i in range(m)], .0045, pip, 5)
    for u in (-.62, .62): P.pipe(S, [at(i, u, .0012) for i in range(m)], .0018, pip, 4)
    for i in (0, 9, m - 1): P.pipe(S, [at(i, u, .002) for u in np.linspace(-1, 1, 15)], .0035, pip, 5)

    def strap(L, wd=.011):
        L = P.smooth_path(L, 5); d = np.gradient(L, axis=0); s = np.cross(d, [0, 0, 1.0]); s /= np.linalg.norm(s, axis=1)[:, None] + 1e-9; c = len(L)
        S.add(np.concatenate([L - s * wd, L + s * wd]), [(i, i + 1, c + i + 1, c + i) for i in range(c - 1)], web)
    strap([at(18, -.35, .006), at(14, -.34, .02), at(10, -.25, .02), at(8, -.05, .012)])
    strap([at(18, .35, .006), at(16, .40, .015), at(15, .55, .03), w(.10, .20, .50), w(.09, .225, .36), w(.10, .22, .25)])
    P.box(S, tuple(at(8, 0, .008)), (.035, .025, .012), bk, rot)
