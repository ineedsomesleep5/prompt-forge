def ed(p, L):
    s = open(p, encoding="utf-8").read()
    for a, b in L: assert s.count(a) == 1, (s.count(a), a[:70]); s = s.replace(a, b)
    open(p, "w", encoding="utf-8").write(s)
ed("work/WORLD/build_fort.py", [
 ("board=.42, win=True, cell=.30):", "board=.42, win=True, cell=.15):"),
 ("gone = no + .10 * g.normal(size=no.shape) > .60 - .98 * ruin;", "no = no + .22 * fbm(um / .38 + seed, wm / .5, 66, 3); gone = no > .62 - .98 * ruin;"),
 ("for k, f in dict(stone=f_stone,", "def f_drift(n): p, nz, c = geo(n); a = n.noise(p, 1.7, 4); b = n.noise(p, 24., 4); return P_(n, n.mix(n.map(a, .3, .7), (.70, .72, .74), (.60, .63, .67)), .7, n.math('ADD', n.math('MULTIPLY', a, .05), n.math('MULTIPLY', b, .008)))\nfor k, f in dict(drift=f_drift, stone=f_stone,"),
])
s = open("work/WORLD/build_fort.py", encoding="utf-8").read(); i = s.index("def logs(a, c):"); j = s.index("for P in parts(fort.PALISADE)")
s = s[:i] + '''def logs(a, c):          # stakes in families: leaning together, sunk, burnt short, thrown down; rails only where stakes still carry them
    a, c = Vector((*a, 0)), Vector((*c, 0)); n = int((c - a).length / .23); run = []; f1 = lambda i, k, s: float(fbm(np.array([a.y / 3 + i * k]), np.array([.3 + s]), 95 + s, 3)[0])
    def rails():
        if len(run) > 9:
            for zz in (.75, 1.55):
                if R.random() < .75: p, q = run[1], run[-2]; m = run[len(run) // 2]; bp.beam(p + Vector((.14, 0, zz)), m + Vector((.15, 0, zz + R.gauss(0, .06))), .09, "wood"); bp.beam(m + Vector((.15, 0, zz)), q + Vector((.14, 0, zz + R.gauss(0, .08))), .09, "wood")
        run.clear()
    for i in range(n):
        gap = f1(i, .06, 0); p = a.lerp(c, i / n); p.x += .10 * f1(i, .4, 2); z = ground_z(p.x, p.y); p.z = z
        if gap > .22:
            rails()
            if R.random() < .10: an = R.uniform(0, 6.28); L = R.uniform(1.2, 2.3); q = p + Vector((R.uniform(-1.4, .4), 0, .10)); e = q + Vector((math.cos(an) * L, math.sin(an) * L, 0)); e.z = ground_z(e.x, e.y) + R.uniform(.05, .3); bp.beam(q, e, R.uniform(.14, .19), "char")
            continue
        if R.random() < .05: continue
        hh = (R.gauss(2.05, .20)) * (R.uniform(.22, .75) if gap > .08 and R.random() < .6 else 1); le = Vector((.55 * f1(i, .07, 4) + R.gauss(0, .05), .50 * f1(i, .09, 6) + R.gauss(0, .06), 0)); t = R.uniform(.13, .23); m = "char" if gap > .0 or R.random() < .25 else "wood"; k = "char" if m == "char" else "wood"; bp.beam((p.x, p.y, z - .4), (p.x + le.x, p.y + le.y, z + hh), t, k, None, (.25 if m == "char" else 0, 0, 0)); e = Vector((p.x + le.x, p.y + le.y, z + hh)); q = [tuple(e + Vector((x * t / 2, y * t / 2, 0))) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; top = tuple(e + Vector((R.gauss(0, .03), R.gauss(0, .03), R.uniform(.12, .38)))); bp.add(q + [top], [(u, (u + 1) % 4, 4, 4) for u in range(4)], k); run.append(p.copy())
    rails()
def drift(P, side, hmax, wid, seed):          # snow blown against it
    u, Q, o = resample(P, .22); v = np.linspace(-2.6, 2.2, 25); H = hmax * np.clip(.35 + .9 * fbm(u / 3.2, u * 0 + seed, 97, 3), .05, 1)[:, None]; w = wid * (.8 + .5 * fbm(u / 2.1, u * 0 + seed, 98, 2))[:, None]; off = side + .35 * fbm(u / 2.6, u * 0 + seed, 99, 2)[:, None]; d = (v[None] - off) / w; pr = np.exp(-np.where(d > 0, d, d * 1.9) ** 2); XY = Q[:, None] + o[:, None] * v[None, :, None]; end = np.minimum(1, np.minimum(np.arange(len(u)), np.arange(len(u))[::-1]) / 9.)[:, None]; Z = ground.terrain(XY[..., 0], XY[..., 1]) + H * pr * end * (1 + .18 * fbm(XY[..., 0] / .5, XY[..., 1] / .5, 96, 3)) - .05 * (1 - pr) + .02; bp.grid(np.concatenate([XY, Z[..., None]], -1), "drift")
''' + s[j:]
s = s.replace('for P in parts(fort.PALISADE): [logs(a, c) for a, c in zip(P, P[1:])]\n', 'for k, P in enumerate(parts(fort.PALISADE)): [logs(a, c) for a, c in zip(P, P[1:])]; drift(P, .25, .95, .75, 3 + k)\nfor k, P in enumerate(parts(fort.WALL)): drift(P, 1.75, .85, .7, 8 + k)\n'); assert "drift(P, 1.75" in s
open("work/WORLD/build_fort.py", "w", encoding="utf-8").write(s)
ed("work/WORLD/build_ground.py", [('publish("WORLD_GROUND")', '''X = np.arange(116.05, 147, .16); Y = np.arange(-7.5, 12.5, .16); XX, YY = np.meshgrid(X, Y, indexing="ij"); yc = 2.5 * ground.ss(114, 132, XX) + .5 * np.sin(XX * .35); hw = 3.4 + .9 * ground.fbm(XX / 4, XX * 0, 45, 2) + 5 * ground.ss(140, 146, XX); d = np.abs(YY - yc) / hw + .55 * ground.fbm(XX / 2.2, YY / 1.6, 46, 4); h = 1 - ground.ss(.45, 1.15, d); ed = np.clip(np.minimum(YY - Y[0], Y[-1] - YY) / 1.5, 0, 1) * np.clip((X[-1] - XX) / 1.5, 0, 1)          # the way up to the gate, trodden to mud
h = h * ed; col = np.zeros((*XX.shape, 4)); col[..., 0] = np.clip(h * (.62 + .9 * ground.fbm(XX / 1.7, YY / 1.2, 47, 4)), 0, 1); col[..., 3] = h; col[..., 1] = 1 - .7 * h; mesh("WG_h", X, Y, ground.terrain(XX, YY) + .035 + .03 * ed - .10 * (1 - ed) + h * (.055 * ground.fbm(XX / .55, YY / .4, 49, 4) - .02), col)
publish("WORLD_GROUND")''')])
ed("core/snow.py", [("V = (D[\"far_p\"][q][:, None] + oc[None] * J[q] * D[\"far_s\"][q][:, None, None]).reshape(-1, 3)", "V = (D[\"far_p\"][q][:, None] + np.einsum('nij,njk->nik', oc[None] * J[q] * D[\"far_s\"][q][:, None, None], RQ[q])).reshape(-1, 3)"),
 ("J = g.uniform(.35, 1.25, (n, 6, 1)).astype(np.float32)", "J = g.uniform(.30, 1.25, (n, 6, 1)).astype(np.float32); RQ = np.linalg.qr(np.random.default_rng(31).normal(size=(n, 3, 3)))[0].astype(np.float32)")])
