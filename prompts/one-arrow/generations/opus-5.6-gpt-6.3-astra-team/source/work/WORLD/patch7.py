p="work/WORLD/flakes.py"; s=open(p,encoding="utf-8").read()
a=s.index("PAR = ["); b=s.index("def rot(r):")
s=s[:a]+'''def fern(seed, rich=1., k3=True):
    """stellar dendrite, 1 wide, thin ridged ribbons: 6 arms, side branches at 60 deg, small ones on those. No two arms quite alike, as in nature"""
    g = np.random.default_rng(seed); V, F = [], []; n = [0]; nb = int(g.integers(5, 10) * rich); pos = np.sort(g.uniform(.16, .93, nb)); ln = g.uniform(.10, .30, nb) * (1.15 - pos) * 1.6; tip = g.uniform(.6, 1.6); wid = g.uniform(.010, .019)
    def rib(p, d, L, w0, w1, z=0.):
        s = np.array((-d[1], d[0])); m = 4; u = np.linspace(0, 1, m)
        for q in u: c = p + d * L * q; w = (w0 + (w1 - w0) * q) * (1 + .25 * g.normal()); V.extend([(*(c - s * w), z), (*c, z + w * .55), (*(c + s * w), z)])
        for i in range(m - 1): k = n[0] + i * 3; F.extend([(k, k + 3, k + 4), (k, k + 4, k + 1), (k + 1, k + 4, k + 5), (k + 1, k + 5, k + 2)])
        n[0] += m * 3
    for a in range(6):
        t = a * np.pi / 3 + g.normal(0, .015); d = np.array((np.cos(t), np.sin(t))); L = .5 * g.uniform(.82, 1.); rib(np.zeros(2), d, L, wid * 1.25, wid * .35 * tip)
        for q, l in zip(pos, ln):
            for sg in (-1, 1):
                if g.random() < .08: continue
                e = t + sg * np.pi / 3 + g.normal(0, .03); d2 = np.array((np.cos(e), np.sin(e))); l2 = l * g.uniform(.75, 1.1) * .62; b = d * L * q; rib(b, d2, l2, wid * .8, wid * .22, .002 * sg)
                if k3 and l2 > .055:
                    for r in np.linspace(.35, .85, 3):
                        for s3 in (-1, 1): e3 = e + s3 * np.pi / 3; rib(b + d2 * l2 * r, np.array((np.cos(e3), np.sin(e3))), l2 * .34 * (1.2 - r) * g.uniform(.6, 1.1), wid * .5, wid * .15, .003)
    r0 = g.uniform(.03, .10); k = n[0]; V.append((0, 0, .006)); V.extend([(r0 * np.cos(i * np.pi / 3), r0 * np.sin(i * np.pi / 3), .001) for i in range(6)]); F.extend([(k, k + 1 + i, k + 1 + (i + 1) % 6) for i in range(6)]); n[0] += 7; return np.array(V, float), np.array(F, int)
CR = [fern(200 + i) for i in range(10)]; LO = [fern(300 + i, .55, False) for i in range(8)]; print([len(f) for _, f in CR], [len(f) for _, f in LO], round(time.time() - t0, 1), "s", flush=True)
'''+s[b:]
s=s.replace("(1, 1, 4, 7, 12, 18, 26, 34)","(1, 2, 5, 9, 15, 24, 34, 46)").replace("broken=0 if k == 1 else .35","broken=0 if k == 1 else .55").replace("(1, 3, 5, 8, 11, 14)","(3, 5, 8, 12, 16, 20)").replace("t = max(0, (P @ d).max()) + .16 * size; c = d * t * r.uniform(.62, .95)","t = max(0, (P @ d).max()) + .12 * size; c = d * t * r.uniform(.5, .95)")
open(p,"w",encoding="utf-8").write(s)
p="work/WORLD/build_flakes.py"; s=open(p,encoding="utf-8").read()
s=s.replace('bg.inputs[0].default_value = (.05, .07, .10, 1)','bg.inputs[0].default_value = (.09, .12, .16, 1)').replace("3, 900, (1, .7, .45)","3, 2600, (1, .7, .45)").replace("4, 250, (.6, .75, 1)","4, 900, (.6, .75, 1)")
open(p,"w",encoding="utf-8").write(s)
