def _marble_net(n, Q, lod):
    """kintsugi: one network of long cracks that runs through the whole piece, side branches spring from it and taper to a hair.  -> (gold 0..1, dark lip 0..1, distance to the net)"""
    jag = n.v("SUBTRACT", n.noise(Q, 2.6, 6. if lod == 0 else 3., .60, col=True), (.5, .5, .5)); big = n.v("SUBTRACT", n.noise(Q, 1.15, 1., .5, col=True), (.5, .5, .5))
    K = n.v("ADD", n.v("MULTIPLY", Q, (1.05, 1.05, .62)), n.v("ADD", n.sc(jag, .17), n.sc(big, .50)))
    d1 = n.vor(K, 2.05, "DISTANCE_TO_EDGE"); th = n.noise(Q, 1.75, 2.)
    w1 = n.add(n.mr(th, .20, .30, 0., .0024), n.mr(th, .46, .74, .0, .0030, "SMOOTHERSTEP")); r1 = n.m("DIVIDE", d1, n.mx(w1, 1e-5)); g = n.mr(r1, 1.06, .84); lip = n.mr(r1, 1.55, 1.02)
    if lod == 0:                                                                    # branches: a finer net that only lives close to the main cracks
        d2 = n.vor(n.v("ADD", K, (3.1, 7.7, 1.9)), 6.3, "DISTANCE_TO_EDGE"); near = n.mul(n.mr(d1, .34, .0, it="LINEAR"), n.mr(n.noise(n.v("ADD", Q, (5., 1., 3.)), 3.1, 1.), .47, .60)); w2 = n.mul(near, near, .0085); r2 = n.m("DIVIDE", d2, n.mx(w2, 1e-5)); live = n.m("GREATER_THAN", w2, .0009)
        g = n.mx(g, n.mul(n.mr(r2, 1.08, .80), live)); lip = n.mx(lip, n.mul(n.mr(r2, 1.55, 1.02), live, .7))
    return g, lip, d1

def marble(lod=0, coords="object", crack_scale=4.2):
    """polished Carrara: grey veins in three sizes under the surface, warm and cool patches, dull hollows, hairline scratches; gold = kintsugi.  object property army_fine = 1 makes everything twice as fine (pieces seen as mountains)"""
    name = "ARMY_marble_%d%s" % (lod, "_rest" if coords == "rest" else ""); m, n = _begin(name)
    if n is None: return m
    P = _coords(n, coords); fine = n.add(1., n.prop("army_fine")); Q = _offset(n, n.sc(P, fine)); glow = n.prop("army_glow")
    if lod >= 2:                                                                    # far: two noises
        V = n("ShaderNodeMapping", Q, None, (.5, .35, .8), (1., 1., .45)); a = n.noise(V, 3.0, 3., .6, .9); r = n.m("ABSOLUTE", n.sub(a, .5)); ve = n.m("ABSOLUTE", n.sub(n.noise(n.v("ADD", Q, (3., 1., 7.)), 1.9, 2.5, .55, .6), .5)); g = n.mr(ve, .009, .003)
        col = n.mix(n.mul(n.mr(r, .07, .0), .55), n.mix(n.mr(a, .35, .65), (.80, .785, .76), (.70, .715, .735)), (.36, .385, .42)); col = n.mix(g, col, GOLD)
        _end(n, n("ShaderNodeBsdfPrincipled", Base_Color=col, Metallic=g, Roughness=.27, Emission_Color=(1., .42, .03, 1), Emission_Strength=n.mul(g, glow, 4.))); return m
    deep = Q
    if coords == "object":                                                          # the veins lie under the polish: look a little way into the stone
        I = n("ShaderNodeVectorTransform", n("ShaderNodeNewGeometry", out=None).outputs["Incoming"], vector_type="VECTOR", convert_from="WORLD", convert_to="OBJECT"); I = n.v("NORMALIZE", I); deep = n.v("SUBTRACT", Q, n.sc(I, .017))
    V = n("ShaderNodeMapping", deep, None, (.62, .42, .8), (1.25, 1.0, .34)); warp = n.v("SUBTRACT", n.noise(V, 1.9, 4. if lod == 0 else 2., .58, 0., col=True), (.5, .5, .5)); W = n.v("ADD", V, n.sc(warp, .40)); rid = lambda q, sc, d, r=.55: n.m("ABSOLUTE", n.sub(n.noise(q, sc, d, r), .5))
    patch = n.noise(Q, 1.35, 2.); big = n.noise(P, 1.9, 2.)
    v1 = rid(W, 1.55, 5. if lod == 0 else 3., .60); smoke = n.mul(n.m("POWER", n.mr(v1, .135, .0), 1.7), n.mr(patch, .33, .60, .25, 1.)); core = n.mul(n.m("POWER", n.mr(v1, .017, .0), 1.3), n.mr(patch, .36, .56))
    v2 = rid(n.v("ADD", W, (4.7, 1.3, 8.1)), 3.9, 4. if lod == 0 else 2.); mid = n.mul(n.m("POWER", n.mr(v2, .034, .0), 1.3), n.mr(n.noise(Q, 2.6, 1.), .44, .60))
    col = n.mix(n.mr(patch, .36, .64), (.86, .835, .79), (.775, .800, .825)); col = n.mix(n.mul(smoke, .62), col, (.50, .525, .565)); col = n.mix(n.mul(core, .70), col, (.235, .255, .29)); col = n.mix(n.mul(mid, .60), col, n.mix(n.mr(patch, .45, .56), (.42, .375, .32), (.31, .335, .375)))
    if lod == 0: v3 = rid(n.v("ADD", W, (1.7, 7.3, 2.1)), 10.5, 3.); hair = n.mul(n.mr(v3, .022, .0), n.mr(v2, .22, .03)); col = n.mix(n.mul(hair, .52), col, (.33, .35, .385)); col = n.mix(.30, col, n.mix(1., col, n.ramp(n.noise(Q, 55., 2.), (.30, .78), (.70, 1.12)), "MULTIPLY"))          # crystals: a faint sugar grain
    g, lip, d1 = _marble_net(n, Q, lod)
    foot = n.mr(_z(n, P), .10, .055); rn = n.noise(Q, 7.5, 4., .62); rough = n.add(n.mr(rn, .34, .68, .085, .27), n.mul(foot, .10), n.mul(core, .06))
    if lod == 0:
        pt = n("ShaderNodeNewGeometry", out=None).outputs["Pointiness"]; cav = n.mr(pt, .488, .425); edge = n.mr(pt, .525, .60); col = n.mix(n.mul(cav, .62), col, (.30, .25, .19)); col = n.mix(n.mul(edge, .50), col, (.93, .905, .865)); rough = n.add(rough, n.mul(cav, .34), n.mul(edge, .07))
        s1 = n.noise(n("ShaderNodeMapping", Q, None, (.9, .2, .5), (210., 7., 7.)), 1., 1.); s2 = n.noise(n("ShaderNodeMapping", Q, None, (.1, 1.1, 2.1), (7., 260., 7.)), 1., 1.); scr = n.mx(n.mr(s1, .66, .74), n.mr(s2, .67, .75)); rough = n.add(rough, n.mul(scr, .22))
    # cracks with golden light climb along the same net and widen
    clb, c = _climb(n, P, big); wd = n.add(n.mul(c, .030), n.mul(big, .022)); q = n.m("DIVIDE", d1, wd); ln = n.mul(n.mr(q, 1.1, .5), clb); halo = n.mul(n.m("POWER", n.m("SUBTRACT", 1., n.m("DIVIDE", d1, .36), clamp=True), 5.), clb)
    ec = n.ramp(n.add(n.mul(n.mr(q, 1.0, .05), .55), .42), *GOLDLIGHT); em = n.add(n.mul(ln, n.add(n.mul(glow, 4.6), .3)), n.mul(halo, glow, .55), n.mul(g, n.add(n.mul(glow, 1.1), .04)))
    col = n.mix(n.mul(lip, .55), col, (.16, .115, .07)); col = n.mix(g, col, n.mix(n.mr(rn, .38, .62), GOLD_DEEP, GOLD)); col = n.mix(ln, col, (.05, .03, .012)); rough = n.mix(g, rough, n.mr(rn, .3, .7, .14, .34))
    h = n.add(n.mul(g, .85), n.mul(ln, -2.2), n.mul(core, -.10))
    if lod == 0: h = n.add(h, n.mul(n.noise(Q, 26., 3., .6), n.add(n.mul(foot, .8), n.mul(cav, .5), .10)), n.mul(scr, -.09))
    nr = n.bump(h, .75 if lod == 0 else .6, .0045)
    k = dict(Subsurface_Weight=n.mul(n.sub(1., g), .30), Subsurface_Radius=(1., .60, .36), Subsurface_Scale=.16) if lod == 0 else {}
    _end(n, n("ShaderNodeBsdfPrincipled", Base_Color=col, Metallic=g, Roughness=rough, IOR=1.50, Normal=nr, Emission_Color=ec, Emission_Strength=em, **k)); return m
