def ed(p, L):
    s = open(p, encoding="utf-8").read()
    for a, b in L: assert s.count(a) == 1, (s.count(a), a[:70]); s = s.replace(a, b)
    open(p, "w", encoding="utf-8").write(s)
ed("work/WORLD/build_props.py", [("def fence(seed):", '''def cart():          # hand cart that broke down: one wheel off, bed on the ground, shafts in the air. Bed centre = origin
    g = np.random.default_rng(77); b = B()
    def wheel(c, ax, up, R=.56):
        c, ax, up = (np.array(q, float) for q in (c, ax, up)); ax /= np.linalg.norm(ax); up -= ax * (up @ ax); up /= np.linalg.norm(up); sd = np.cross(ax, up); a = np.linspace(0, 2 * np.pi, 29); rim = c + np.cos(a)[:, None] * up * R + np.sin(a)[:, None] * sd * R
        for r0, t in ((R, .036), (R - .055, .030)): b.tube(c + (np.cos(a)[:, None] * up + np.sin(a)[:, None] * sd) * r0, t, "oak", 6, False)
        b.tube([c - ax * .13, c - ax * .06, c + ax * .06, c + ax * .13], (.055, .085, .085, .055), "oak", 12)
        for k in range(11):
            if k in (4, 7): continue
            t = k * 2 * np.pi / 11; d = np.cos(t) * up + np.sin(t) * sd; b.tube([c + d * .06, c + d * (R - .06) * (1 if k != 2 else .55)], .021, "oak", 6)
    tl = lambda x, y, z: np.array((x, y, z + .20 + .20 * y - .11 * x))          # the bed leans on its broken side
    for y in (-.42, .42): b.tube([tl(-1.0, y, 0), tl(1.9, y * .82, .02), tl(2.5, y * .7, .05)], (.046, .040, .030), "oak", 8)
    for x in (-.9, -.35, .3, .85): b.tube([tl(x, -.50, .03), tl(x, .50, .03)], .030, "oak", 6)
    for i, y in enumerate(np.linspace(-.40, .40, 7)):
        if i == 2: continue
        x1 = .95 - (.7 if i == 5 else 0) + g.normal(0, .03); q = np.array([[tl(-1.0, y - .054, .075), tl(-1.0, y + .054, .075)], [tl(x1, y - .054, .078 + g.normal(0, .012)), tl(x1, y + .054, .078)]]); b.grid(q, "board"); lo = q.copy(); lo[..., 2] -= .022; b.grid(np.stack([q[:, 0], lo[:, 0]]), "board"); b.grid(np.stack([q[1], lo[1]]), "board"); b.grid(np.stack([q[0], lo[0]]), "board")
    for x in (-.95, .9): b.tube([tl(x, -.45, .06), tl(x, -.45, .42)], .022, "oak", 6); b.tube([tl(x, .45, .06), tl(x, .45, .36)], .022, "oak", 6)
    b.tube([tl(-1.0, .45, .36), tl(.95, .45, .34)], .020, "bamboo", 8); b.tube([tl(0, -.75, -.02), tl(0, .72, -.02)], .032, "oak", 8); wheel(tl(0, .66, -.02), (0.05, 1, .20), (0, 0, 1)); wheel((-.15, -1.05, .19), (.25, -.42, 1), (1, 0, 0)); return b
cart().out("WP_cart", "pcart")
def bundle(seed):          # straw rope bale beside the cart
    g = np.random.default_rng(seed); b = B(); n, k = 22, 26; x = np.linspace(-.38, .38, n); a = np.linspace(0, 2 * np.pi, k); R = .21 * (1 - np.abs(x / .38) ** 6 * .5)[:, None] * (1 + .05 * fbm(x[:, None] * 14, a[None] * 3, seed, 3)) - .022 * sum(np.exp(-((x - q) / .02) ** 2) for q in (-.2, 0, .2))[:, None]; b.grid(np.stack([np.repeat(x[:, None], k, 1), R * np.cos(a), R * np.sin(a) * .86 + .14], -1), "straw")
    for q in (-.2, 0, .2): b.tube(np.stack([0 * a + q, .195 * np.cos(a), .168 * np.sin(a) + .14], 1), .011, "bamboo", 6, False)
    for _ in range(150): e = g.choice((-1, 1)); p = np.array((e * .36, *(g.normal(0, .09, 2) + (0, .14)))); b.tube([p, p + (e * g.uniform(.02, .16), *g.normal(0, .05, 2))], .0016, "straw", 3, False)
    return b
for i in range(2): bundle(80 + i).out("WP_bale", f"pbale{i}")
def banner(seed, L=2.5, W=.42):          # fallen war banner: plain cloth, no crest; half under the snow, torn at the free end
    g = np.random.default_rng(seed); b = B(); n, k = 90, 26; u = np.linspace(0, L, n)[:, None]; v = np.linspace(-W / 2, W / 2, k)[None]; f = .065 * np.abs(fbm(u * 2.2 + seed + v * 1.5, v * 3 + u * .6, seed, 3)) ** .8 * 2 + .012 * fbm(u * 9, v * 12, seed + 3, 3); f = f - .055 * np.clip(fbm(u * 1.1, v * 1.4 + seed, seed + 8, 2) * 3 - .1, 0, 1); bend = .22 * np.sin(u * .9 + seed); Q = np.stack([u + 0 * v + .03 * fbm(u * 3, v * 5, seed + 4, 2), v * (1 - .16 * np.sin(u * 2.3) ** 2) + bend, f + .012], -1); keep = (fbm(u * 3.4, v * 7, seed + 6, 3) * .5 + (u / L) ** 5) < .62; b.grid(Q, "cloth"); ok = keep.ravel(); m = [i for i, q in enumerate(b.f) if all(ok[j] for j in q)]; b.f = [b.f[i] for i in m]; b.m = [b.m[i] for i in m]
    b.tube([(-.05, bend[0, 0] - W / 2 - .06, .03), (L * .5, bend[45, 0] - W / 2 - .05, .035), (L + .9, bend[-1, 0] - W / 2 - .02, .02)], (.017, .016, .012), "bamboo", 8); b.tube([(0, bend[0, 0] - W / 2 - .10, .045), (0, bend[0, 0] + W / 2 + .03, .04)], .010, "bamboo", 6); return b
for i in range(2): banner(90 + i, (2.5, 1.9)[i]).out("WP_banner", f"pbanner{i}")
def fence(seed):'''),
 ('rag=mat("rag",', 'cloth=mat("cloth", (.17, .020, .016), (.085, .012, .011), 6, (.75, .95), (1, 1, 1), 0, .25), rag=mat("rag",'),
 ('"WP_fence": (.85, .6, .1)}', '"WP_fence": (.85, .6, .1), "WP_cart": (.80, .7, .25), "WP_bale": (.8, .5, .3), "WP_banner": (.42, .5, .35)}')])
ed("work/WORLD/ground_sim.py", [
 ("lone(87, -2.2, 80.4, -.4, .55, seed=14)])", "lone(87, -2.2, 80.4, -.4, .55, seed=14), lone(53, 7.4, 80, 2.4, .92, 1, .17, 21), lone(53.6, 6.9, 80.6, 1.9, .92, 1, .15, 22), lone(56, -1.5, 63.5, -3.6, .5, seed=23)])"),
 ("+ .018 * fbm(a / .55, b / 2.1, 69, 3)", "+ .018 * fbm(a / .55, b / 2.1, 69, 3) + .085 * np.clip(1 - np.abs(((w * .27 + .12 * fbm(b / 3.1, a / 9., 62, 2)) % 1.) - .62) / np.where(((w * .27 + .12 * fbm(b / 3.1, a / 9., 62, 2)) % 1.) < .62, .60, .20), 0, 1) ** 1.8 * ss(-.15, .45, fbm(x / 5.5, y / 7.5, 67, 3))"),
 ("G -= .050 * hol;", "\n    for px, py, r0, hh0 in ((67.6, 4.9, 1.05, .15), (66.7, 3.9, .55, .10), (61.2, -3.5, .8, .05), (70.6, -4.4, .7, .06)):          # snow drifted against what lies there\n        dd = np.hypot((XX - px - .5) / 1.5, (Y[None] - py - .3)) / r0; H += (hh0 * np.exp(-dd ** 2)).astype(np.float32)\n    G -= .050 * hol;")])
ed("core/world.py", [
 ('    # field fence along the empty snow', '''    # stories in the empty field: a cart that broke down, two fallen banners, bales, a volley that fell short
    def put(k, P):
        P = np.array(P, float); scatter(S, "s_" + k, L(k), np.column_stack([P[:, :2], ground_z(P[:, 0], P[:, 1]) + P[:, 2]]), P[:, 3], P[:, 4], P[:, 5].astype(int), P[:, 6:8])
    put("cart", [(67.6, 4.9, -.10, 2.75, 1.05, 0, .05, -.04)]); put("bale", [(66.4, 3.7, -.05, .7, 1., 0, .1, .05), (69.3, 5.9, -.09, 2.1, 1., 1, .0, .3)]); put("banner", [(61.0, -3.7, .012, .35, 1., 0, 0, 0), (70.9, -4.4, .012, 2.5, 1., 1, 0, 0)])
    q = np.concatenate([np.random.default_rng(5).normal((64.4, 3.0), (1.5, .85), (13, 2)), np.random.default_rng(6).normal((72.6, -3.1), (1.7, .8), (11, 2))]); m = len(q); scatter(S, "volley", L("arrow"), np.column_stack([q, ground_z(q[:, 0], q[:, 1]) + .01]), g.normal(3.3, .22, m), g.uniform(.96, 1.04, m), g.integers(0, 5, m), np.stack([g.normal(0, .08, m), g.normal(.12, .08, m)], 1))
    # field fence along the empty snow'''),
 ("mx = n.node(\"ShaderNodeMixShader\", {0: n.math('MULTIPLY', on, .5), 1: out, 2: gl.outputs[0]}); out = mx.outputs[0]", "mx = n.node(\"ShaderNodeMixShader\", {0: n.math('MULTIPLY', on, .5), 1: out, 2: gl.outputs[0]}); out = mx.outputs[0]\n        # glitter of the crust farther off: bigger, rarer facets that flash and go out as we fly past\n        v = n.node(\"ShaderNodeTexVoronoi\", {\"Vector\": pos, \"Scale\": 210.}); r = n.sep(v.outputs[\"Color\"]); on = n.math('MULTIPLY', n.math('MULTIPLY', n.math('GREATER_THAN', r[1], .982), n.math('LESS_THAN', v.outputs[\"Distance\"], .30)), n.math('MULTIPLY', n.math('SUBTRACT', 1., slush), n.math('MULTIPLY', n.map(dist, 2., 4., 0., 1.), n.map(dist, 9., 20., 1., 0.)))); nn = n.vmath('NORMALIZE', n.vmath('ADD', n.node(\"ShaderNodeNewGeometry\").outputs[\"Normal\"], n.vmath('SCALE', n.vmath('SUBTRACT', v.outputs[\"Color\"], (.5, .5, .5)), scale=1.5))); gl = n.node(\"ShaderNodeBsdfAnisotropic\", {\"Color\": (.95, .97, 1.), \"Roughness\": .06, \"Normal\": nn}); mx = n.node(\"ShaderNodeMixShader\", {0: n.math('MULTIPLY', on, .8), 1: out, 2: gl.outputs[0]}); out = mx.outputs[0]")])
