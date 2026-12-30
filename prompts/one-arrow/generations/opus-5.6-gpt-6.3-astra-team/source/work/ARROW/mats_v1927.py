import bpy
from ntree import NT as _NT
REST = False        # True: texture coordinates from the attribute 'rest' (deforming caches)
class NT(_NT):
    def obj(s): return s.n('ShaderNodeAttribute', dict(attribute_name='rest')).outputs['Vector'] if REST else _NT.obj(s)
def st(t, name):
    n = t.n('ShaderNodeAttribute', dict(attribute_type='OBJECT', attribute_name=name)); return n.outputs['Fac']
def inv(t, x): return t.math('SUBTRACT', 1., x, clamp=True)
def mx(t, f, a, b): return t.n('ShaderNodeMixShader', i0=f, i1=a, i2=b).outputs[0]
def hoar(t, o, scale=1.):
    """crystal height 0..1: fine feathery frost"""
    w = t.n('ShaderNodeVectorMath', dict(operation='ADD'), i0=o, i1=t.vmul(t.n('ShaderNodeTexNoise', Vector=o, Scale=900. * scale, Detail=2.).outputs[1], (.0016 / scale,) * 3)).outputs[0]
    v = t.n('ShaderNodeTexVoronoi', dict(feature='F1'), Vector=w, Scale=3800. * scale).outputs[0]; n = t.noise(o, 5200. * scale, 3., .7)
    return t.add(t.mul(t.ramp(v, .75, .05), .7), t.mul(n, .5))
def frost_sh(t, h, n0=None):
    n = t.bump(h, 9e-5) if n0 is None else t.bump(h, 9e-5, 1., n0)
    return t.bsdf(Base_Color=(.80, .86, .92), Roughness=.38, Specular_IOR_Level=.6, Subsurface_Weight=.35, Subsurface_Radius=(.0006, .0008, .001), Subsurface_Scale=1., Normal=n)
def mirror_mix(t, a, n, col):
    """B1 only: the battlefield picture seen by the true reflection vector. Group inputs live in nodes ARROW_MX/MY/MD (axes), ARROW_MP (u0,v0,zoom x,zoom y), ARROW_MG gain"""
    import json, os; J = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'mirror.json')))
    g = t.n('ShaderNodeNewGeometry'); r = t.n('ShaderNodeVectorMath', dict(operation='REFLECT'), i0=t.vmul(g.outputs['Incoming'], (-1., -1., -1.)), i1=n).outputs[0]
    dot = lambda v: t.n('ShaderNodeVectorMath', dict(operation='DOT_PRODUCT'), i0=r, i1=tuple(v)).outputs['Value']
    d = t.math('MAXIMUM', dot(J['ed']), .15); u = t.mul(t.math('DIVIDE', dot(J['ex']), d), J['zu']); u.node.name = 'MIR_ZU'; u = t.add(u, J['u0']); u.node.name = 'MIR_U0'; v = t.mul(t.math('DIVIDE', dot(J['ey']), d), J['zv']); v.node.name = 'MIR_ZV'; v = t.add(v, J['v0']); v.node.name = 'MIR_V0'; h_ = t.mul(t.attr('half'), J.get('vup', 0.)); h_.node.name = 'MIR_UP'; v = t.add(v, h_); h_ = t.mul(t.attr('half'), J.get('uup', 0.)); h_.node.name = 'MIR_UPU'; u = t.add(u, h_)
    uv = t.n('ShaderNodeCombineXYZ', X=u, Y=v).outputs[0]; im = bpy.data.images.load(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'publish', 'tex', 'ARROW', J['image']), check_existing=True)
    k = t.n('ShaderNodeTexImage', dict(image=im, interpolation='Cubic', extension='EXTEND'), Vector=uv); k.name = 'MIR_IMG'; c = t.n('ShaderNodeMix', dict(data_type='RGBA', blend_type='MULTIPLY')); t.set(c, 'i0', 1.); t.set(c, 'i6', k.outputs[0]); t.set(c, 'i7', t.mix(.5, col, (.95, .95, .95)))
    e = t.n('ShaderNodeEmission', Color=c.outputs[2], Strength=J['gain']).outputs[0]; e.node.name = 'MIR_GAIN'; return mx(t, t.mul(st(t, 'mir'), J.get('amount', .94)), a, e)
def steel(name, foe=False, mirror=False):
    t = NT(name); uv = t.n('ShaderNodeUVMap').outputs[0]; o = t.obj(); mm = t.vmul(uv, (1000., 1000., 1.))
    fo = t.attr('forge'); ed = t.attr('edge'); di = t.attr('dist'); fr = st(t, 'frost'); so = st(t, 'soot')
    big = t.noise(o, 60., 4., .6); fine = t.noise(o, 1400., 4., .65)
    # stones: long fine lines, two slightly different directions, plus a few real scratches
    def lines(rot, sx, sy, sc, d=2.): return t.noise(t.n('ShaderNodeMapping', Vector=mm, Rotation=(0, 0, rot), Scale=(sx, sy, 1.)).outputs[0], sc, d, .6)
    l1 = lines(.05, .05, 14., 1.); l2 = lines(-.16, .04, 9., 1.); l3 = lines(.30, .05, 7., 1.); scr = t.ramp(t.math('MAXIMUM', l2, l3), .76, .82); stone = t.add(t.mul(l1, .6), t.mul(l2, .4))
    pit = t.n('ShaderNodeTexVoronoi', dict(feature='F1'), Vector=t.n('ShaderNodeVectorMath', dict(operation='ADD'), i0=mm, i1=t.vmul(t.n('ShaderNodeTexNoise', Vector=mm, Scale=1.4).outputs[1], (.9, .9, .9))).outputs[0], Scale=.55); prnd = t.n('ShaderNodeSeparateColor', Color=pit.outputs['Color']).outputs[0]
    pits = t.mul(t.ramp(pit.outputs[0], .30, .12), t.ramp(prnd, .80, .84)); pits = t.mul(pits, t.ramp(t.add(t.attr('tt'), t.mul(big, .5)), .62, .95))
    mask = t.ramp(t.add(fo, t.mul(t.math('SUBTRACT', t.add(big, t.mul(fine, .5)), .72), 1.1)), .30, .62)     # ragged border of the forge skin
    stain = t.mul(t.ramp(t.noise(o, 170., 5., .65), .56, .72), t.ramp(t.attr('tt'), .25, .85))
    col = t.mix(stain, (.60, .61, .625), (.46, .43, .40)); col = t.mix(pits, col, (.10, .075, .06)); col = t.mix(t.mul(so, t.ramp(t.add(big, t.mul(t.attr('tt'), .5)), .45, 1.0, .1, .75)), col, (.075, .062, .055))
    wav = t.bump(t.noise(t.vmul(mm, (.055, .11, 1.)), 1., 1., .4), 2.6e-5); n = t.bump(t.add(t.mul(stone, .5), t.mul(scr, -.9)), 1.1e-6, 1., wav); n = t.bump(t.add(t.mul(pits, -1.), 0.), 2.2e-5, 1., n)
    ro = t.add(t.mul(t.math('SUBTRACT', stone, .35, clamp=True), .07), .022); ro = t.add(ro, t.mul(stain, .10)); ro = t.add(ro, t.mul(t.add(pits, t.mul(so, .5)), .32)); ro = t.add(ro, t.mul(ed, .10))
    n2 = t.bump(lines(1.35, .12, 7., 1.), 3.5e-6, 1., wav)
    a = t.bsdf(Base_Color=col, Metallic=1., Roughness=ro, Normal=n).outputs[0]
    if mirror: a = mirror_mix(t, a, t.bump(t.add(t.mul(stone, .5), t.mul(scr, -.9)), 1.0e-7, 1., t.bump(t.noise(t.vmul(mm, (.055, .11, 1.)), 1., 1., .4), 6e-6)), col)      # calmer normal than the steel: the picture must stay readable
    b = t.bsdf(Base_Color=col, Metallic=1., Roughness=.30, Normal=n2).outputs[0]
    s = mx(t, t.add(t.add(.055, t.mul(ed, .5)), t.mul(scr, .4)), a, b)
    # black forge skin with a little red rust, polished through on the high spots
    rust = t.ramp(t.add(t.noise(o, 260., 5., .7), t.mul(fine, .35)), .70, .90); sk = t.mix(t.noise(o, 420., 4., .6), (.030, .028, .028), (.075, .066, .06)); sk = t.mix(rust, sk, (.16, .062, .026)); cav = t.n('ShaderNodeNewGeometry').outputs['Pointiness']; hi = t.ramp(cav, .515, .56); sk = t.mix(t.mul(hi, .55), sk, (.34, .33, .32))
    hs = t.add(t.mul(fine, .6), t.mul(t.noise(o, 380., 3., .6), 1.)); f = t.bsdf(Base_Color=sk, Metallic=t.mul(inv(t, rust), .85), Roughness=t.add(.40, t.mul(fine, .25)), Normal=t.bump(hs, 1.1e-4)).outputs[0]
    s = mx(t, mask, s, f)
    # frost bloom: base, ridge flank and the hollow next to the neck; breath-thin veil further out
    h = hoar(t, o); fm = t.add(t.mul(t.attr('tt'), .62), t.mul(t.math('SUBTRACT', t.noise(o, 150., 6., .72), .5), 2.3)); lim = t.math('SUBTRACT', 1.78, t.mul(fr, .74)); m = t.mul(t.ramp(t.add(fm, t.mul(h, .42)), lim, t.add(lim, .20)), t.ramp(fr, .02, .12)); s = mx(t, t.mul(m, .80), s, frost_sh(t, h).outputs[0])
    return t.done(s)
def bamboo(name, foe=False):
    t = NT(name); uv = t.n('ShaderNodeUVMap').outputs[0]; sp = t.n('ShaderNodeSeparateXYZ', Vector=uv); o = t.obj(); s_ = sp.outputs[0]; fr = st(t, 'frost'); so = st(t, 'soot')
    yz = t.vmul(o, (14., 900., 900.)); fib = t.noise(yz, 1., 4., .6); fib2 = t.noise(t.vmul(o, (30., 3200., 3200.)), 1., 2., .5); big = t.noise(t.vmul(o, (16., 150., 150.)), 1., 4., .6); patch = t.noise(t.vmul(o, (9., 60., 60.)), 1., 5., .62)
    dash = t.ramp(t.noise(t.vmul(o, (75., 2300., 2300.)), 1., 1., .5), .70, .78); node = t.attr('node'); burn = t.attr('burn')
    if foe: c0, c1, c2, sc, coat = (.50, .245, .075), (.36, .155, .042), (.68, .42, .17), (.17, .068, .022), .95
    else: c0, c1, c2, sc, coat = (.185, .068, .024), (.092, .032, .013), (.42, .235, .092), (.020, .011, .007), .95
    c = t.mix(t.ramp(fib, .32, .7), c0, c1); c = t.mix(t.mul(t.ramp(big, .35, .75), .6), c, c1)
    wear = t.ramp(t.add(t.add(patch, t.mul(t.math('SUBTRACT', fib, .5), .55)), t.mul(node, .16)), .62, .74); c = t.mix(t.mul(wear, .62 if not foe else .5), c, c2)
    sco = t.ramp(t.add(t.mul(burn, .55), t.mul(t.math('SUBTRACT', patch, .4), 1.1)), .28, .74); c = t.mix(t.mul(sco, .80), c, sc); c = t.mix(t.mul(dash, .5), c, tuple(x * .3 for x in c1))
    sq = t.mul(so, t.ramp(t.noise(o, 90., 5., .7), .30, .62, .45, .97)); c = t.mix(sq, c, (.013, .011, .010))
    chip = t.ramp(t.add(t.noise(t.vmul(o, (300., 700., 700.)), 1., 4., .7), t.mul(wear, .12)), .70, .73); ct = t.mul(t.mul(inv(t, chip), coat), inv(t, t.mul(sq, .92)))
    n = t.bump(t.add(t.mul(fib, .7), t.mul(fib2, .3)), 2.4e-5); n = t.bump(chip, -1.5e-5, 1., n); mud = t.ramp(t.noise(o, 240., 5., .7), .66, .74); c = t.mix(t.mul(mud, .5), c, (.085, .06, .042))
    ro = t.add(t.add(.30, t.mul(fib, .18)), t.mul(t.math('MAXIMUM', mud, chip), .3)); ro = t.add(ro, t.mul(sq, .34))
    s = t.bsdf(Base_Color=c, Roughness=ro, Specular_IOR_Level=.5, Coat_Weight=ct, Coat_Roughness=t.add(.09, t.add(t.mul(fib2, .10), t.mul(so, .3))), Coat_Tint=(1., .86, .70) if not foe else (1., .95, .85), Normal=n, Coat_Normal=t.bump(t.add(fib, t.mul(big, 2.)), 1.0e-5)).outputs[0]
    up = t.n('ShaderNodeVectorMath', dict(operation='DOT_PRODUCT'), i0=t.n('ShaderNodeTexCoord').outputs['Normal'], i1=(0., .883, .469)).outputs['Value']
    if not REST:
        em = st(t, 'ember'); cb = t.add(t.noise(t.vmul(o, (55., 260., 260.)), 1., 6., .72), t.mul(node, .05)); rim = t.mul(t.ramp(t.math('ABSOLUTE', t.math('SUBTRACT', cb, .655)), .016, .0), t.ramp(t.noise(o, 1900., 3., .7), .40, .62)); core = t.mul(t.ramp(cb, .66, .74), t.ramp(t.noise(o, 2600., 3., .7), .52, .70)); gl = t.mul(t.math('MAXIMUM', rim, t.mul(core, .6)), em)
        s = t.n('ShaderNodeAddShader', i0=s, i1=t.n('ShaderNodeEmission', Color=t.mix(gl, (1., .085, .008), (1., .33, .06)), Strength=t.mul(t.ramp(gl, .04, .8), 20.)).outputs[0]).outputs[0]
    h = hoar(t, o, .9); fm = t.add(t.add(t.mul(t.noise(t.vmul(o, (40., 190., 190.)), 1., 5., .7), 1.0), t.mul(up, .16)), t.mul(t.math('MAXIMUM', node, 0.), .16)); lim = t.math('SUBTRACT', 1.06, t.mul(fr, .32)); m = t.mul(t.ramp(t.add(fm, t.mul(t.math('SUBTRACT', h, .4), .45)), lim, t.add(lim, .13)), t.ramp(fr, .02, .12))
    return t.done(mx(t, t.mul(m, .9), s, frost_sh(t, h).outputs[0]))
def silk(name, c1, c2, worn=(.30, .22, .15), coat=.5):
    t = NT(name); uv = t.n('ShaderNodeSeparateXYZ', Vector=t.n('ShaderNodeUVMap').outputs[0]); o = t.obj(); fr = st(t, 'frost'); so = st(t, 'soot'); u, v = uv.outputs[0], uv.outputs[1]
    tw = t.math('SINE', t.mul(t.add(t.mul(v, 74.), t.mul(u, .55)), 6.2832)); big = t.noise(o, 170., 4., .6); fz = t.noise(o, 5200., 2., .7); rid = t.attr('ridge')
    c = t.mix(t.ramp(big, .35, .7), c1, c2); c = t.mix(t.mul(t.ramp(t.add(t.mul(rid, .4), big), .82, 1.0), .7), c, worn); c = t.mix(t.ramp(rid, .45, .0), c, tuple(x * .2 for x in c1)); c = t.mix(t.mul(so, .6), c, (.014, .011, .010)); wear = t.ramp(t.noise(o, 330., 3., .6), .52, .64)
    s = t.bsdf(Base_Color=c, Roughness=.48, Sheen_Weight=.3, Sheen_Roughness=.4, Coat_Weight=t.mul(t.mul(inv(t, wear), coat), inv(t, t.mul(so, .5))), Coat_Roughness=.16, Normal=t.bump(t.add(t.mul(tw, .5), t.mul(fz, .5)), 2.2e-5)).outputs[0]
    h = hoar(t, o); fm = t.add(t.noise(o, 210., 4., .7), t.mul(rid, .10)); lim = t.math('SUBTRACT', 1.08, t.mul(fr, .36)); m = t.mul(t.ramp(t.add(fm, t.mul(t.math('SUBTRACT', h, .4), .45)), lim, t.add(lim, .13)), t.ramp(fr, .02, .12))
    return t.done(mx(t, t.mul(m, .9), s, frost_sh(t, h).outputs[0]))
def horn(name, c1=(.035, .022, .014), c2=(.16, .10, .055)):
    t = NT(name); o = t.obj(); a = t.noise(t.vmul(o, (60., 420., 420.)), 1., 4., .6); b = t.noise(o, 1500., 3., .6); fr = st(t, 'frost')
    s = t.bsdf(Base_Color=t.mix(t.ramp(a, .4, .72), c1, c2), Roughness=t.add(.24, t.mul(b, .22)), Subsurface_Weight=.12, Subsurface_Radius=(.002, .001, .0005), Subsurface_Scale=1., Normal=t.bump(b, 1.2e-5)).outputs[0]
    h = hoar(t, o); m = t.mul(t.ramp(t.add(t.noise(o, 300., 4., .7), t.mul(h, .3)), .85, .96), fr); return t.done(mx(t, m, s, frost_sh(t, h).outputs[0]))
def feather(name, foe=False):
    t = NT(name); fu, ft, frr, tip = t.attr('fu'), t.attr('ft'), t.attr('fr'), t.attr('tipt'); o = t.obj(); fr = st(t, 'frost'); so = st(t, 'soot'); em = st(t, 'ember')
    big = t.noise(o, 90., 4., .6); mot = t.noise(o, 420., 4., .7)
    if not foe:
        w = t.add(t.mul(fu, 5.4), t.add(t.mul(big, .55), t.mul(frr, .07))); band = t.math('ABSOLUTE', t.math('SUBTRACT', t.math('FRACT', w), .5)); bar = t.ramp(t.add(band, t.mul(t.math('SUBTRACT', mot, .5), .16)), .20, .28)
        light = t.mix(t.ramp(mot, .35, .72), (.68, .58, .43), (.48, .37, .24)); dark = t.mix(mot, (.052, .030, .018), (.105, .064, .036)); c = t.mix(bar, dark, light); c = t.mix(t.ramp(ft, .80, 1.), c, (.055, .034, .022))
    else: c = t.mix(t.ramp(mot, .35, .75), (.80, .78, .73), (.62, .58, .50)); c = t.mix(t.mul(t.ramp(big, .55, .7), .5), c, (.38, .32, .25))
    c = t.mix(t.mul(frr, .22), c, (.02, .015, .01)); q = t.ramp(ft, .10, .02); c = t.mix(t.mul(q, .5), c, (.62, .56, .46) if foe else (.30, .22, .14))
    # scorched by the burning banner: ragged black tips, a brown border behind
    bn = t.add(t.add(ft, t.mul(t.math('SUBTRACT', t.noise(o, 260., 5., .7), .5), 1.1)), t.mul(t.math('SUBTRACT', big, .5), 1.0)); lim = t.math('SUBTRACT', 1.75, t.mul(so, 1.0)); ch = t.ramp(bn, lim, t.add(lim, .10)); br = t.ramp(bn, t.math('SUBTRACT', lim, .30), lim); c = t.mix(t.mul(br, .7), c, (.10, .042, .014)); c = t.mix(ch, c, (.010, .008, .007))
    uvv = t.n('ShaderNodeSeparateXYZ', Vector=t.n('ShaderNodeUVMap').outputs[0]).outputs[1]; bl = t.math('SINE', t.mul(t.add(t.mul(t.n('ShaderNodeSeparateXYZ', Vector=o).outputs[0], 9000.), t.mul(uvv, 1.4)), 6.2832)); ng = t.bump(t.add(t.mul(bl, .5), t.mul(uvv, 1.)), 3e-5)
    b = t.bsdf(Base_Color=c, Roughness=.52, Sheen_Weight=.25, Sheen_Roughness=.35, Specular_IOR_Level=.35, Normal=ng).outputs[0]; tl = t.n('ShaderNodeBsdfTranslucent', Color=t.mix(.25, c, (.9, .62, .38) if not foe else (.95, .93, .88))).outputs[0]; s = mx(t, .42 if foe else .34, b, tl)
    glow = t.mul(t.mul(t.ramp(t.math('ABSOLUTE', t.math('SUBTRACT', bn, t.add(lim, .03))), .055, .0), t.ramp(t.noise(o, 520., 3., .7), .46, .64)), em); e = t.n('ShaderNodeEmission', Color=t.mix(glow, (1., .10, .012), (1., .36, .07)), Strength=t.mul(t.ramp(glow, .05, .8), 26.)).outputs[0]; s = t.n('ShaderNodeAddShader', i0=s, i1=e).outputs[0]
    h = hoar(t, o); fm = t.add(t.mul(tip, .55), t.mul(t.noise(o, 260., 4., .7), .9)); lim2 = t.math('SUBTRACT', 1.36, t.mul(fr, .40)); m = t.mul(t.ramp(t.add(fm, t.mul(t.math('SUBTRACT', h, .4), .4)), lim2, t.add(lim2, .14)), t.ramp(fr, .02, .12)); s = mx(t, t.mul(m, .85), s, frost_sh(t, h).outputs[0])
    return t.done(s)
def quill(name, foe=False):
    t = NT(name); o = t.obj(); n = t.noise(t.vmul(o, (40., 600., 600.)), 1., 3., .6); c = t.mix(n, (.52, .42, .28), (.70, .62, .48)) if foe else t.mix(n, (.13, .075, .04), (.36, .25, .14)); so = st(t, 'soot'); c = t.mix(t.mul(so, .7), c, (.015, .011, .009))
    return t.done(t.bsdf(Base_Color=c, Roughness=.35, Subsurface_Weight=.15, Subsurface_Radius=(.001, .0007, .0004), Subsurface_Scale=1., Normal=t.bump(n, 2e-5)))
def water(name):
    t = NT(name); return t.done(t.bsdf(Base_Color=(1., 1., 1.), Roughness=.0, IOR=1.333, Transmission_Weight=1.))

def raw_bamboo(name, thin=.42):
    """fresh split wood: pale straw, long glossy fibres, brown vessel lines"""
    t = NT(name); o = t.obj(); fib = t.noise(t.vmul(o, (22., 2600., 2600.)), 1., 4., .65); ves = t.ramp(t.noise(t.vmul(o, (9., 1500., 1500.)), 1., 3., .6), .56, .66); big = t.noise(t.vmul(o, (30., 400., 400.)), 1., 4., .6)
    c = t.mix(t.ramp(fib, .30, .72), (.80, .66, .42), (.90, .80, .60)); c = t.mix(t.mul(ves, .8), c, (.36, .21, .10)); c = t.mix(t.mul(t.ramp(big, .55, .8), .3), c, (.58, .40, .21))
    b = t.bsdf(Base_Color=c, Roughness=t.add(.62, t.mul(fib, .25)), Specular_IOR_Level=.28, Normal=t.bump(t.add(t.mul(fib, .8), t.mul(ves, -.8)), 1.3e-4)).outputs[0]; tl = t.n('ShaderNodeBsdfTranslucent', Color=t.mix(.3, c, (1., .70, .36))).outputs[0]; return t.done(mx(t, thin, b, tl))
def fibre(name):
    t = NT(name); f = t.attr('frr'); c = t.mix(f, (.80, .62, .37), (.90, .78, .56)); c = t.mix(t.ramp(f, .86, .9), c, (.40, .22, .09)); b = t.bsdf(Base_Color=c, Roughness=.38, Specular_IOR_Level=.5).outputs[0]; return t.done(mx(t, .42, b, t.n('ShaderNodeBsdfTranslucent', Color=t.mix(.4, c, (1., .8, .5))).outputs[0]))
def thread(name, c1, c2):
    t = NT(name); u = t.attr('u'); r = t.attr('ridge'); n = t.math('SINE', t.mul(t.add(u, t.mul(r, .02)), 6.2832 * 30)); c = t.mix(t.attr('seedp'), c1, c2); return t.done(t.bsdf(Base_Color=c, Roughness=.42, Sheen_Weight=.5, Sheen_Roughness=.35, Normal=t.bump(n, 1.5e-5)))
def spark(name):
    t = NT(name); h = t.attr('heat'); return t.done(t.n('ShaderNodeEmission', Color=t.mix(t.ramp(h, .4, 2.), (1., .38, .08), (1., .78, .45)), Strength=t.mul(t.add(t.mul(h, 24.), 6.), st(t, 'glow'))))
def dust_steel(name):
    t = NT(name); return t.done(t.bsdf(Base_Color=(.42, .43, .45), Metallic=.7, Roughness=.35))
