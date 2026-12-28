"""WAVE materials, sky and air"""
from wv_lib import *
TX = HERE+r"\tex"; ALLF = np.arange(FP0-4, F1+6)
def T(n):
    """film seconds"""
    v = n("ShaderNodeValue"); n.last.name = n.last.label = "WV_T"; key(n.t, 'nodes["%s"].outputs[0].default_value' % n.last.name, [FP0-10, F1+10], [(FP0-10)/30., (F1+10)/30.]); return v
def geo(n, o): return n("ShaderNodeNewGeometry", out=None).outputs[o]
def at(n, name, o="Fac"): return n("ShaderNodeAttribute", attribute_name=name, out=None).outputs[o]
def noise(n, v, sc, det=4., ro=.55, dist=0., out=0, w=None):
    k = dict(Scale=sc, Detail=det, Roughness=ro, Distortion=dist); dim = "3D"
    if w is not None: k["W"] = w; dim = "4D"
    x = n("ShaderNodeTexNoise", out=None, noise_dimensions=dim, **k); n.put(x.inputs["Vector"], v); return x.outputs[out]
def bump(n, h, strength, dist, nrm_=None):
    b = n("ShaderNodeBump", out=None, Strength=strength, Distance=dist, Height=h)
    if nrm_ is not None: n.put(b.inputs["Normal"], nrm_)
    return b.outputs[0]
def xyz(n, v): return n("ShaderNodeSeparateXYZ", v, out=None).outputs
def vec(n, x, y, z=0.): return n("ShaderNodeCombineXYZ", x, y, z)
# ---------------------------------------------------------------- air
SKY = [(-.02, (.150, .152, .178)), (.0, (.155, .155, .178)), (.045, (.21, .195, .195)), (.11, (.56, .44, .275)), (.20, (1.02, .76, .42)), (.36, (1.20, .89, .48)), (.65, (1.10, .82, .45)), (1., (.90, .68, .40))]     # Hokusai's sky: dark bank at the horizon, cream above
HAZE = (.180, .180, .205)
SKY2 = [(-.02, (.30, .20, .20)), (.0, (.72, .42, .27)), (.030, (1.75, .92, .40)), (.085, (1.50, .88, .52)), (.17, (.90, .70, .60)), (.32, (.40, .47, .60)), (.60, (.20, .30, .48)), (1., (.12, .21, .38))]     # dawn: rose gold at the horizon, blue-grey above
SKYG = [(-.02, (.16, .18, .24)), (.0, (.34, .32, .36)), (.030, (.74, .52, .42)), (.085, (.70, .58, .54)), (.17, (.52, .54, .62)), (.32, (.32, .43, .61)), (.60, (.18, .30, .50)), (1., (.10, .20, .40))]      # the same dawn as the water mirrors it: less gold, so the sea stays blue
SKYT = [(-.02, (.62, .20, .09)), (.0, (.88, .32, .13)), (.06, (.98, .44, .20)), (.16, (.80, .50, .36)), (.30, (.44, .48, .58)), (.50, (.16, .34, .62)), (.75, (.06, .18, .44)), (1., (.03, .10, .30))]      # and as the drops show it: clear and strong
DAWN = [(FP0-3, 0.), (171, 0.), (204, 1.), (F1+5, 1.)]
def dawn(n):
    if getattr(n, "_dawn", None) is None: v = n("ShaderNodeValue"); n.last.name = n.last.label = "WV_dawn"; key(n.t, 'nodes["WV_dawn"].outputs[0].default_value', *zip(*DAWN)); n._dawn = v
    return n._dawn
def lean(n, full, flat=None, hole=None):
    """the same picture for less time: light that only bounces off this material diffusely sees one flat colour; shadow rays see only its holes (hole = colour that comes through), not the whole material"""
    L = n("ShaderNodeLightPath", out=None).outputs
    if flat is not None: full = n("ShaderNodeMixShader", L["Is Diffuse Ray"], full, n("ShaderNodeBsdfDiffuse", flat) if isinstance(flat, tuple) else flat)
    if hole is not None: full = n("ShaderNodeMixShader", L["Is Shadow Ray"], full, n("ShaderNodeBsdfTransparent", hole))
    return full
def fog(n, sh, lam=9000., mist=0.):
    """air between lens and thing: far things sink into the bank at the horizon, higher ones into cream, later into the gold of the dawn"""
    L = n("ShaderNodeLightPath", out=None).outputs["Ray Length"]; z = xyz(n, geo(n, "Position"))[2]; el = n.m("DIVIDE", z, n.m("ADD", L, 1.))
    d = n.m("DIVIDE", L, lam)
    if mist: d = n.m("ADD", d, n.m("MULTIPLY", n.m("DIVIDE", L, mist), n.m("EXPONENT", n.m("MULTIPLY", n.m("MAXIMUM", z, 0.), -1/18.))))
    f = n.m("SUBTRACT", 1., n.m("EXPONENT", n.m("MULTIPLY", d, -1.))); c = n.mix(n.mr(el, .02, .16), (*HAZE, 1), (.76, .57, .33, 1)); c2 = n.mix(n.mr(el, -.01, .05), (.24, .24, .33, 1), (1.05, .62, .36, 1)); c2 = n.mix(n.mr(f, .04, .55), (.13, .175, .28, 1), c2); c = n.mix(dawn(n), c, c2); e = n("ShaderNodeEmission", c, 1.); return n("ShaderNodeMixShader", f, sh, e)
def world(sun_dir=None):
    w = bpy.data.worlds.new("WV_world"); w.use_nodes = True; w.node_tree.nodes.clear(); n = N(w.node_tree); d = n.v("NORMALIZE", n("ShaderNodeTexCoord", out=None).outputs["Generated"]); s = xyz(n, d); z = s[2]
    pc = vec(n, n.m("DIVIDE", s[0], n.m("ADD", n.m("MAXIMUM", z, 0.), .16)), n.m("DIVIDE", s[1], n.m("ADD", n.m("MAXIMUM", z, 0.), .16))); n1 = noise(n, n.v("MULTIPLY", pc, (1., .8, 1.)), .85, 7., .58, .35); n2 = noise(n, n.v("MULTIPLY", pc, (.5, 1.2, 1.)), 1.7, 6., .6, .6)
    f = n.m("DIVIDE", n.m("ADD", n.m("ADD", z, n.m("MULTIPLY", n.m("SUBTRACT", n1, .5), n.mr(z, .0, .25, .02, .16))), .05), 1.05)
    def grad(S_, f):
        r = n("ShaderNodeValToRGB", f, out=None); e = r.color_ramp
        while len(e.elements) < len(S_): e.elements.new(.5)
        for i, (p, c) in enumerate(S_): e.elements[i].position = (p+.05)/1.05; e.elements[i].color = (*c, 1)
        return r.outputs[0]
    cl = n.m("MULTIPLY", n.mr(n1, .50, .68), n.mr(z, .10, .32)); c = n.mix(n.m("MULTIPLY", cl, .55), grad(SKY, f), (1.62, 1.36, .90, 1)); c = n.mix(n.m("MULTIPLY", n.m("MULTIPLY", n.mr(n2, .5, .72), n.mr(z, .08, .3)), .35), c, (.78, .60, .36, 1))
    # dawn: long banks of cloud, lit gold and rose from below, blue-grey on top
    qc = n.v("MULTIPLY", pc, (.34, .95, 1.)); k1 = noise(n, qc, 1.25, 9., .60, .55); k2 = noise(n, n.v("ADD", qc, (.05, .10, 0)), 1.25, 9., .60, .55); den = n.mr(k1, .50, .66); lit = n.mr(n.m("SUBTRACT", k1, k2), -.05, .07); band_ = n.m("MULTIPLY", n.mr(z, .035, .12), n.mr(z, .95, .45)); cc = n.mix(lit, n.mix(n.mr(z, .08, .45), (.62, .36, .30, 1), (.17, .22, .34, 1)), n.mix(n.mr(z, .06, .42), (2.1, 1.05, .50, 1), (.95, .78, .74, 1)))
    c2 = n.mix(n.m("MULTIPLY", n.m("MULTIPLY", den, band_), .92), grad(SKY2, n.m("DIVIDE", n.m("ADD", z, .05), 1.05)), cc); LP = n("ShaderNodeLightPath", out=None).outputs; fz = n.m("DIVIDE", n.m("ADD", z, .05), 1.05); c2 = n.mix(n.m("MULTIPLY", LP["Is Glossy Ray"], .85), c2, grad(SKYG, fz)); c2 = n.mix(n.m("MULTIPLY", n.m("MULTIPLY", LP["Is Transmission Ray"], LP["Is Singular Ray"]), .95), c2, grad(SKYT, fz)); c = n.mix(dawn(n), c, c2)
    if sun_dir is not None:
        g = n("ShaderNodeVectorMath", d, tuple(sun_dir), operation="DOT_PRODUCT", out=None).outputs["Value"]; c = n.v("ADD", c, n.sc((1., .86, .64), n.m("ADD", n.m("MULTIPLY", n.m("POWER", n.m("MAXIMUM", g, 0.), 18.), .22), n.m("MULTIPLY", n.m("POWER", n.m("MAXIMUM", g, 0.), 500.), 1.6))))
    b = n("ShaderNodeBackground", c, 1.)
    cs = n.mix(n.m("MULTIPLY", band_, .92*.42), grad(SKY2, fz), n.mix(.5, n.mix(n.mr(z, .08, .45), (.62, .36, .30, 1), (.17, .22, .34, 1)), n.mix(n.mr(z, .06, .42), (2.1, 1.05, .50, 1), (.95, .78, .74, 1)))); cs = n.mix(dawn(n), n.mix(n.m("MULTIPLY", n.mr(z, .10, .32), .22), grad(SKY, fz), (1.62, 1.36, .90, 1)), cs)
    b = n("ShaderNodeMixShader", n("ShaderNodeClamp", n.m("ADD", LP["Is Camera Ray"], n.m("ADD", LP["Is Glossy Ray"], LP["Is Transmission Ray"]))), n("ShaderNodeBackground", cs, 1.), b); o = n("ShaderNodeOutputWorld", out=None); n.put(o.inputs[0], b); bpy.context.scene.world = w; return w
# ---------------------------------------------------------------- foam and water
def foam_tex(n, p, k=1.):
    """p in metres. returns lace (0..1, foam where lace > 1-cover), bubbles, streak"""
    im = image(TX+r"\foam.png"); a = n("ShaderNodeSeparateColor", tex(n, im, n.sc(p, 1/(64.*k))), out=None).outputs; b = n("ShaderNodeSeparateColor", tex(n, im, n.v("ADD", n.sc(p, 1/(15.*k)), (.37, .11, 0))), out=None).outputs; c = n("ShaderNodeSeparateColor", tex(n, im, n.v("ADD", n.sc(p, 1/(3.6*k)), (.17, .61, 0))), out=None).outputs
    lace = n.m("ADD", n.m("ADD", n.m("MULTIPLY", a[0], .60), n.m("MULTIPLY", b[0], .28)), n.m("MULTIPLY", c[0], .12)); n._net = n.mr(n.m("ADD", n.m("MULTIPLY", c[0], .65), n.m("MULTIPLY", b[0], .35)), .24, .50); bub = n.m("ADD", n.m("ADD", n.m("MULTIPLY", a[1], .40), n.m("MULTIPLY", b[1], .35)), n.m("MULTIPLY", c[1], .25)); return lace, bub, a[2]
def foam_bsdf(n, bub, lace, tint=(.90, .925, .93), nrm_=None, bd=.5, trans=.22):
    col = n.mix(n.mr(bub, .22, .66), (.30, .43, .52, 1), (*tint, 1)); nb = bump(n, n.m("ADD", n.m("MULTIPLY", bub, .7), n.m("MULTIPLY", lace, .6)), .9, bd, nrm_); d = n("ShaderNodeBsdfDiffuse", col, .9, nb); t = n("ShaderNodeBsdfTranslucent", col, nb); m = n("ShaderNodeMixShader", trans, d, t)
    return n("ShaderNodeMixShader", .05, m, n("ShaderNodeBsdfGlossy", (1, 1, 1, 1), .35, out=0, Normal=nb))
def band_cover(n, cov, fc, big=1.):
    """white stripes along the flow like Hokusai's: attributes bc = which stripe, ba = how strong. main stripes and thin ones between them, uneven, frayed by the lace"""
    bc = at(n, "bc"); ba = at(n, "ba"); w1 = noise(n, n.v("MULTIPLY", fc, (.045/big, .016/big, 1.)), 1., 4., .6); saw = lambda k, o, nz: n.m("ABSOLUTE", n.m("SUBTRACT", n.m("MULTIPLY", n.m("FRACT", n.m("ADD", n.m("MULTIPLY", bc, k), n.m("ADD", o, n.m("MULTIPLY", w1, nz)))), 2.), 1.))
    st = n.m("MAXIMUM", n.mr(saw(1., 0., 1.6), .50, 1., 0., .90), n.mr(saw(3., .3, 4.2), .66, 1., 0., .62)); return n.m("MAXIMUM", cov, n.m("ADD", n.m("MULTIPLY", st, ba), n.m("MULTIPLY", cov, .35)))
def water(name="WV_water", tear=None, flow=0., deep=(.0020, .0200, .064), mid=(.007, .078, .165), thin=(.018, .22, .38), stripes=1., lam=9000., mist=0., rip=1., covkeys=None, fk=1., whale=None, spec=.5, bands=False, ftrans=.22, ftint=(.90, .925, .93)):
    """attributes: fc = flow coordinates in metres (x along the crest, y along the flow), foam = cover 0..1, thin = 0..1 how much light comes through. flow = metres per second along y"""
    m, n = mat(name); t = T(n); fc = at(n, "fc", "Vector"); cov = at(n, "foam"); th = at(n, "thin")
    if covkeys: ck = n("ShaderNodeValue"); n.last.name = "WV_cov"; key(m.node_tree, 'nodes["WV_cov"].outputs[0].default_value', *zip(*covkeys)); cov = cov if bands else n.m("MULTIPLY", cov, ck)
    if whale:                                   # a whale's shadow in the lit wall: (keys of its place along fc x, middle on fc y, length)
        kx, sy, ln = whale; wx = n("ShaderNodeValue"); n.last.name = "WV_whale"; key(m.node_tree, 'nodes["WV_whale"].outputs[0].default_value', *zip(*kx)); q = xyz(n, fc); u_ = n.m("ADD", n.m("DIVIDE", n.m("SUBTRACT", q[0], wx), ln*1.75), .5); bend_ = n.m("MULTIPLY", n.m("SINE", n.m("ADD", n.m("MULTIPLY", t, 3.4), n.m("MULTIPLY", u_, 2.6))), n.m("MULTIPLY", n.m("POWER", n.m("SUBTRACT", 1., n("ShaderNodeClamp", u_)), 2.), .13))
        wm_ = tex(n, image(TX+r"\whale.png"), vec(n, u_, n.m("ADD", n.m("ADD", n.m("DIVIDE", n.m("SUBTRACT", q[1], sy), ln*.78), .5), bend_)), extension="CLIP"); th = n.m("MULTIPLY", th, n.m("SUBTRACT", 1., n.m("MULTIPLY", wm_, .95))); cov = n.m("MULTIPLY", cov, n.m("SUBTRACT", 1., n.m("MULTIPLY", wm_, .75)))
    if bands: cov = band_cover(n, cov, fc)
    if covkeys and bands: cov = n.m("MULTIPLY", cov, n.mr(ck, 0., 1., .45, 1., "LINEAR"))
    L = n("ShaderNodeLightPath", out=None).outputs["Ray Length"]
    p = n.v("ADD", fc, vec(n, 0., n.m("MULTIPLY", t, -flow))); lace, bub, st = foam_tex(n, p, fk); im = image(TX+r"\ripple2.png")
    st2 = n("ShaderNodeSeparateColor", tex(n, image(TX+r"\foam.png"), n.v("MULTIPLY", p, (1/90., 1/420., 0))), out=None).outputs[2] if stripes else 0.
    r1 = tex(n, im, n.v("ADD", n.sc(p, 1/47.), vec(n, n.m("MULTIPLY", t, .021), n.m("MULTIPLY", t, -.034)))); r2 = tex(n, im, n.v("ADD", n.sc(p, 1/13.), vec(n, n.m("MULTIPLY", t, -.05), n.m("MULTIPLY", t, .06)))); r3 = tex(n, im, n.v("ADD", n.sc(p, 1/3.1), vec(n, n.m("MULTIPLY", t, .11), n.m("MULTIPLY", t, .13))))
    hh = n.m("ADD", n.m("ADD", n.m("MULTIPLY", r1, .80*rip), n.m("MULTIPLY", r2, .22*rip)), n.m("MULTIPLY", r3, .050*rip)); hh = n.m("ADD", hh, n.m("MULTIPLY", st2, 2.2*stripes)) if stripes else hh; wn = bump(n, hh, 1., 1.)
    stripe = n.mr(st2, .56, .80) if stripes else 0.; body = n.mix(n.m("MULTIPLY", stripe, .75*stripes) if stripes else 0., (*deep, 1), (*mid, 1)); body = n.mix(n.m("MULTIPLY", th, .55), body, (*thin, 1))
    lw = n("ShaderNodeLayerWeight", out=None, Blend=.4); n.put(lw.inputs["Normal"], wn)
    w = n("ShaderNodeBsdfPrincipled", Base_Color=body, Roughness=n.mr(L, 25., 1200., .05, .30, "LINEAR"), IOR=1.333, Specular_IOR_Level=spec, Normal=wn); tr = n("ShaderNodeBsdfTranslucent", (*thin, 1), wn); w = n("ShaderNodeMixShader", n.m("MULTIPLY", th, .55), w, tr)
    cg = n.m("SUBTRACT", 1.02, n.m("MULTIPLY", cov, 1.04)); fm = n.mr(lace, n.m("SUBTRACT", cg, .055), n.m("ADD", cg, .075)); fm = n.m("MULTIPLY", fm, n.m("ADD", n._net, n.m("MULTIPLY", n.m("SUBTRACT", 1., n._net), n.mr(n.m("SUBTRACT", lace, cg), .03, .42)))); veil = n.m("MULTIPLY", n.mr(lace, n.m("SUBTRACT", cg, .24), n.m("ADD", cg, .02)), .16); fm = n.m("MAXIMUM", fm, n.m("MULTIPLY", veil, n.mr(cov, .02, .15)))
    s = n("ShaderNodeMixShader", fm, w, foam_bsdf(n, bub, lace, ftint, nrm_=wn, trans=ftrans)); s = fog(n, s, lam, mist)
    if tear:                                    # the body tears up into lace, from the tip (attribute s = 1) to the root
        tk = n("ShaderNodeValue"); n.last.name = "WV_tear"; key(m.node_tree, 'nodes["WV_tear"].outputs[0].default_value', *zip(*tear)); s_ = at(n, "s"); cut = n.m("ADD", n.m("SUBTRACT", tk, n.m("MULTIPLY", n.m("SUBTRACT", 1., s_), .7)), n.m("MULTIPLY", n.mr(s_, .84, 1.), .50)); s = n("ShaderNodeMixShader", n.mr(n.m("SUBTRACT", lace, cut), .0, .03), n("ShaderNodeBsdfTransparent", (1, 1, 1, 1)), s); s = lean(n, s, hole=n.mix(n.mr(n.m("SUBTRACT", lace, cut), .0, .03), (1, 1, 1, 1), (0, 0, 0, 1)))
    c_ = n("ShaderNodeClamp", cov); flat = n("ShaderNodeMixShader", n.m("ADD", n.m("MULTIPLY", n.m("MULTIPLY", th, .55), n.m("SUBTRACT", 1., c_)), n.m("MULTIPLY", c_, ftrans)), n("ShaderNodeBsdfDiffuse", n.mix(c_, body, (.74*ftint[0]/.9, .79*ftint[1]/.925, .82*ftint[2]/.93, 1))), n("ShaderNodeBsdfTranslucent", n.mix(c_, (*thin, 1), (.74*ftint[0]/.9, .79*ftint[1]/.925, .82*ftint[2]/.93, 1))))
    mout(n, lean(n, s, flat)); return m
def claw(name="WV_claw", lam=9000.):
    """thrown water: white torn foam drawn out along the flow, blue-green water shining through between the strands. attributes: fc (x round, y along), s 0..1, lv"""
    m, n = mat(name); fc = at(n, "fc", "Vector"); s_ = at(n, "s"); im = image(TX+r"\foam.png"); a = n("ShaderNodeSeparateColor", tex(n, im, n.v("MULTIPLY", fc, (1/9., 1/34., 0))), out=None).outputs; b = n("ShaderNodeSeparateColor", tex(n, im, n.v("MULTIPLY", fc, (1/2.6, 1/7., 0))), out=None).outputs
    lace = n.m("ADD", n.m("MULTIPLY", a[0], .5), n.m("MULTIPLY", b[0], .5)); bub = n.m("ADD", n.m("MULTIPLY", a[1], .45), n.m("MULTIPLY", b[1], .55)); h = n.m("ADD", n.m("MULTIPLY", a[2], .5), n.m("ADD", n.m("MULTIPLY", lace, .45), n.m("MULTIPLY", bub, .45))); nb = bump(n, h, .8, .28)
    col = n.mix(n.mr(h, .34, .86), (.42, .60, .70, 1), (.95, .96, .96, 1)); foam = n("ShaderNodeMixShader", .38, n("ShaderNodeBsdfDiffuse", col, .9, nb), n("ShaderNodeBsdfTranslucent", col, nb)); foam = n("ShaderNodeMixShader", .05, foam, n("ShaderNodeBsdfGlossy", (1, 1, 1, 1), .12, Normal=nb))
    mout(n, fog(n, foam, lam)); return m
def torn(name="WV_torn", lam=9000., dense=0., flow=0., sc=1., edge=1., tip=1., body=.30, sy=1., fo=0., fade=None):
    """a thin torn sheet of thrown water: white lace of foam, clear blue-green water between, holes and ragged edges. attributes fc, s 0..1, w -1..1 (edge)"""
    m, n = mat(name); fc = at(n, "fc", "Vector"); s_ = at(n, "s"); w_ = n.m("ABSOLUTE", at(n, "w")); im = image(TX+r"\foam.png")
    if flow: fc = n.v("ADD", fc, vec(n, 0., n.m("MULTIPLY", T(n), -flow)))
    f = lambda a, b, o=(0, 0, 0): n("ShaderNodeSeparateColor", tex(n, im, n.v("ADD", n.v("MULTIPLY", fc, (sc/a, sc/b/sy, 0)), o)), out=None).outputs
    a, b, c = f(22., 48.), f(7.1, 13., (.3, .1, 0)), f(2.3, 3.4, (.7, .4, 0)); lace = n.m("ADD", n.m("MULTIPLY", a[0], .45), n.m("ADD", n.m("MULTIPLY", b[0], .33), n.m("MULTIPLY", c[0], .22))); bub = n.m("ADD", n.m("MULTIPLY", b[1], .5), n.m("MULTIPLY", c[1], .5)); nb = bump(n, n.m("ADD", n.m("MULTIPLY", lace, .8), n.m("MULTIPLY", bub, .6)), .9, .22)
    col = n.mix(n.mr(bub, .20, .62), (.50, .64, .72, 1), (.95, .96, .96, 1)); foam = n("ShaderNodeMixShader", .42, n("ShaderNodeBsdfDiffuse", col, .9, nb), n("ShaderNodeBsdfTranslucent", col, nb))
    lw = n("ShaderNodeLayerWeight", out=None, Blend=.25); n.put(lw.inputs["Normal"], nb); wat = n("ShaderNodeMixShader", body, n("ShaderNodeBsdfTransparent", (.55, .84, .93, 1)), n("ShaderNodeBsdfTranslucent", (.05, .40, .60, 1), nb)); wat = n("ShaderNodeMixShader", n.m("ADD", n.m("MULTIPLY", lw.outputs["Fresnel"], .7), .03), wat, n("ShaderNodeBsdfGlossy", (1, 1, 1, 1), .06, Normal=nb))
    q = n.m("SUBTRACT", n.m("ADD", lace, dense), n.m("ADD", n.m("MULTIPLY", n.mr(w_, .35, 1.), .55*edge), n.m("MULTIPLY", n.mr(s_, .45, 1.), .42*tip)))      # what is left of the sheet
    if fade: tk = n("ShaderNodeValue"); n.last.name = "WV_tear"; key(m.node_tree, 'nodes["WV_tear"].outputs[0].default_value', *zip(*fade)); q = n.m("SUBTRACT", q, tk)
    sh = n("ShaderNodeMixShader", n.mr(q, .36+fo, .47+fo), wat, foam); sh = fog(n, sh, lam); on = n.mr(q, .24, .28); hole = n.mix(on, (1, 1, 1, 1), n.mix(n.mr(q, .36+fo, .47+fo), (.30, .48, .54, 1), (.06, .07, .07, 1))); sh = lean(n, sh, n("ShaderNodeMixShader", .42, n("ShaderNodeBsdfDiffuse", (.66, .76, .81, 1)), n("ShaderNodeBsdfTranslucent", (.60, .76, .84, 1)))); mout(n, lean(n, n("ShaderNodeMixShader", on, n("ShaderNodeBsdfTransparent", (1, 1, 1, 1)), sh), hole=hole)); return m
def passage(name="WV_passage", lam=9000., flow=16.):
    """the sheet of falling water the lens goes through: clear, bends the light of the barrel behind it, bright, thin foam. attributes fc, s, w"""
    m, n = mat(name); fc = at(n, "fc", "Vector"); s_ = at(n, "s"); w_ = n.m("ABSOLUTE", at(n, "w")); p = n.v("ADD", fc, vec(n, 0., n.m("MULTIPLY", T(n), -flow))); im = image(TX+r"\ripple2.png"); f = lambda k, sy, o: tex(n, im, n.v("ADD", n.v("MULTIPLY", p, (1/k, 1/k/sy, 0)), o))
    h = n.m("ADD", n.m("MULTIPLY", f(21., 1.3, (0, 0, 0)), .62), n.m("ADD", n.m("MULTIPLY", f(6., 1.2, (.3, .6, 0)), .13), n.m("MULTIPLY", f(1.5, 1.2, (.7, .2, 0)), .018))); nb = bump(n, h, 1., 1.); lace, bub, st = foam_tex(n, n.v("MULTIPLY", p, (1., .72, 1.)), .26)
    glow = n.m("POWER", n.mr(f(9., 1.6, (.1, .4, 0)), .30, .80), 2.); cl = n("ShaderNodeBsdfRefraction", (.80, .965, .985, 1), 0., 1.16, nb); cl = n("ShaderNodeMixShader", .26, cl, n("ShaderNodeBsdfTranslucent", (.22, .80, .95, 1), nb)); cl = n("ShaderNodeAddShader", cl, n("ShaderNodeEmission", (.20, .74, .86, 1), n.m("ADD", .10, n.m("MULTIPLY", glow, .55))))
    fr = n("ShaderNodeFresnel", out=None, IOR=1.33); n.put(fr.inputs["Normal"], nb); cl = n("ShaderNodeMixShader", n.m("MULTIPLY", fr.outputs[0], .8), cl, n("ShaderNodeBsdfGlossy", (1, 1, 1, 1), .02, Normal=nb))
    cov = n.m("ADD", .15, n.m("ADD", n.m("MULTIPLY", n.mr(s_, .75, 1.), .30), n.m("MULTIPLY", n.mr(s_, .16, .0), .34))); cg = n.m("SUBTRACT", 1.02, cov); fm = n.m("MULTIPLY", n.mr(lace, n.m("SUBTRACT", cg, .05), n.m("ADD", cg, .09)), n.m("ADD", n._net, n.m("MULTIPLY", n.m("SUBTRACT", 1., n._net), n.mr(n.m("SUBTRACT", lace, cg), .03, .42)))); sh = n("ShaderNodeMixShader", fm, cl, foam_bsdf(n, bub, lace, nrm_=nb, trans=.55)); sh = fog(n, sh, lam)
    q = n.m("SUBTRACT", lace, n.m("ADD", n.m("MULTIPLY", n.mr(w_, .35, 1.), .75), n.m("MULTIPLY", n.mr(s_, .80, 1.), .45))); mout(n, lean(n, n("ShaderNodeMixShader", n.mr(q, .05, .08), n("ShaderNodeBsdfTransparent", (1, 1, 1, 1)), lean(n, sh, (.40, .72, .80, 1))), hole=(.55, .80, .86, 1))); return m
def bubble(name="WV_bubble"):
    """air in water: clear in the middle, a bright mirror at the rim"""
    m, n = mat(name); f = n("ShaderNodeLayerWeight", out=None, Blend=.5).outputs["Facing"]; mout(n, n("ShaderNodeMixShader", n.m("ADD", .05, n.m("MULTIPLY", n.m("POWER", f, 3.), .95)), n("ShaderNodeBsdfTransparent", (.93, .985, 1., 1)), n("ShaderNodeAddShader", n("ShaderNodeBsdfGlossy", (.95, 1., 1., 1), .03), n("ShaderNodeEmission", (.55, .90, 1., 1), .30)))); return m
def spray(name="WV_spray", lam=9000., clear=True):
    """thrown water: fine drops are white mist, drops large enough to be seen as drops are clear water"""
    m, n = mat(name); d = n("ShaderNodeBsdfDiffuse", (.93, .95, .95, 1), 1.); t = n("ShaderNodeBsdfTranslucent", (.95, .97, .97, 1)); s = n("ShaderNodeMixShader", .42, d, t); s = n("ShaderNodeMixShader", .07, s, n("ShaderNodeBsdfGlossy", (1, 1, 1, 1), .15))
    if clear: px = n.m("MULTIPLY", n.m("DIVIDE", n("ShaderNodePointInfo", out=None).outputs["Radius"], n.m("ADD", n("ShaderNodeLightPath", out=None).outputs["Ray Length"], .01)), 1200.); s = n("ShaderNodeMixShader", n.mr(px, 2.2, 6., 0., .80), s, n("ShaderNodeBsdfGlass", (.97, .995, 1., 1), 0., 1.33))
    mout(n, fog(n, s, lam)); return m
