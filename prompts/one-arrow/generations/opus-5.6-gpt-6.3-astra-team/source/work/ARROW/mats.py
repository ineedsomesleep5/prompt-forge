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
def mirror_mix(t, a, n, col, k=1., ed=0.):
    """B1 only: the battlefield picture seen by the true reflection vector. Group inputs live in nodes ARROW_MX/MY/MD (axes), ARROW_MP (u0,v0,zoom x,zoom y), ARROW_MG gain"""
    import json, os; J = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'mirror.json')))
    g = t.n('ShaderNodeNewGeometry'); r = t.n('ShaderNodeVectorMath', dict(operation='REFLECT'), i0=lensray(t, g), i1=n).outputs[0]
    dot = lambda v: t.n('ShaderNodeVectorMath', dict(operation='DOT_PRODUCT'), i0=r, i1=tuple(v)).outputs['Value']
    d = t.math('MAXIMUM', dot(J['ed']), .15); u = t.mul(t.math('DIVIDE', dot(J['ex']), d), J['zu']); u.node.name = 'MIR_ZU'; u = t.add(u, J['u0']); u.node.name = 'MIR_U0'; v = t.mul(t.math('DIVIDE', dot(J['ey']), d), J['zv']); v.node.name = 'MIR_ZV'; v = t.add(v, J['v0']); v.node.name = 'MIR_V0'; h_ = t.mul(t.attr('half'), J.get('vup', 0.)); h_.node.name = 'MIR_UP'; v = t.add(v, h_); h_ = t.mul(t.attr('half'), J.get('uup', 0.)); h_.node.name = 'MIR_UPU'; u = t.add(u, h_)
    uv = t.n('ShaderNodeCombineXYZ', X=u, Y=v).outputs[0]; im = bpy.data.images.load(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'publish', 'tex', 'ARROW', J['image']), check_existing=True)
    k = t.n('ShaderNodeTexImage', dict(image=im, interpolation='Cubic', extension='EXTEND'), Vector=uv); k.name = 'MIR_IMG'; c = t.n('ShaderNodeMix', dict(data_type='RGBA', blend_type='MULTIPLY')); t.set(c, 'i0', 1.); t.set(c, 'i6', k.outputs[0]); t.set(c, 'i7', t.mix(.35, col, (.95, .95, .95)))
    e = t.n('ShaderNodeEmission', Color=c.outputs[2], Strength=t.mul(k, J['gain'])).outputs[0]; e.node.name = 'MIR_GAIN'; return mx(t, t.mul(t.mul(st(t, 'mir'), J.get('amount', .94)), inv(t, t.ramp(ed, .06, .42))), a, e)
def lensray(t, g):
    """from the lens centre (object properties cx cy cz, keyed by core/arrow.py) to the shaded point: the picture in the steel stays crisp when the background is out of focus"""
    c = t.n('ShaderNodeCombineXYZ', X=st(t, 'cx'), Y=st(t, 'cy'), Z=st(t, 'cz')).outputs[0]; return t.n('ShaderNodeVectorMath', dict(operation='NORMALIZE'), i0=t.n('ShaderNodeVectorMath', dict(operation='ADD'), i0=t.vmul(t.n('ShaderNodeVectorMath', dict(operation='NORMALIZE'), i0=t.n('ShaderNodeVectorMath', dict(operation='SUBTRACT'), i0=g.outputs['Position'], i1=c).outputs[0]).outputs[0], (.80, .80, .80)), i1=t.vmul(g.outputs['Incoming'], (-.20, -.20, -.20))).outputs[0]).outputs[0]
def flatn(t, z=1., real=.10):
    """normal of the ideal flat of this half (object space -> world): the mesh has hammer marks that would smear a zoomed picture"""
    c = t.n('ShaderNodeCombineXYZ', X=0., Y=t.mul(t.add(t.mul(t.attr('half'), 2.), -1.), .2), Z=z).outputs[0]; w = t.n('ShaderNodeVectorTransform', dict(vector_type='NORMAL', convert_from='OBJECT', convert_to='WORLD'), Vector=c).outputs[0]
    w = t.n('ShaderNodeVectorMath', dict(operation='NORMALIZE'), i0=w).outputs[0]
    return t.n('ShaderNodeVectorMath', dict(operation='NORMALIZE'), i0=t.n('ShaderNodeVectorMath', dict(operation='ADD'), i0=t.vmul(w, (1. - real,) * 3), i1=t.vmul(t.n('ShaderNodeNewGeometry').outputs['Normal'], (real,) * 3)).outputs[0]).outputs[0]
def mirror_mix2(t, a, k, dirt):
    """B7/B8, upper flat (state 'mir2'): his dark iron mask toward the point and the fires behind it, far out of focus (mirror_last.py; no figures).
    Laid out on the blade itself (U point..neck, V ridge..edge); it slides a little with the reflection vector and bends over the hammer waves"""
    import os; D = os.path.dirname(os.path.abspath(__file__)); g = t.n('ShaderNodeNewGeometry'); r = t.n('ShaderNodeVectorMath', dict(operation='REFLECT'), i0=lensray(t, g), i1=flatn(t, -1.)).outputs[0]; rs = t.n('ShaderNodeSeparateXYZ', Vector=r)
    q = t.n('ShaderNodeSeparateXYZ', Vector=t.n('ShaderNodeUVMap').outputs[0]); x, y = t.mul(q.outputs[0], 1000.), t.mul(q.outputs[1], 1000.); wy = t.math('ABSOLUTE', y); v = t.math('DIVIDE', wy, t.add(t.add(wy, t.attr('dist')), .001)); mm = t.n('ShaderNodeCombineXYZ', X=x, Y=y).outputs[0]
    w1 = t.math('SUBTRACT', t.noise(t.vmul(mm, (.075, .11, 1.)), 1., 2., .5), .5); w2 = t.math('SUBTRACT', t.noise(t.vmul(mm, (.21, .28, 1.)), 1., 2., .5), .5)
    u = t.add(t.add(t.mul(x, 1. / 62.), t.mul(t.add(rs.outputs[0], -.30), .25)), t.add(t.mul(w1, .26), t.mul(w2, .10))); v = t.add(v, t.add(t.mul(w1, .30), t.mul(w2, .16)))
    im = bpy.data.images.load(os.path.join(D, '..', '..', 'publish', 'tex', 'ARROW', 'mirror_last.exr'), check_existing=True); px = t.n('ShaderNodeTexImage', dict(image=im, interpolation='Cubic', extension='EXTEND'), Vector=t.n('ShaderNodeCombineXYZ', X=u, Y=v).outputs[0])
    e = t.n('ShaderNodeEmission', Color=px.outputs[0], Strength=t.mul(t.mul(k, dirt), .95)).outputs[0]; return mx(t, t.mul(t.mul(st(t, 'mir2'), inv(t, t.attr('half'))), .90), a, e)
def field(t, uv, o, ed, fo):
    """the flying blade as real steel: the panorama of our own world at that place (publish/tex/ARROW/env_a, _b, _c.exr, equirect, centre = +X) seen by the reflection vector of a ground, planished, whetted face.
    Twin of work/ARROW/steelnp.py (numpy preview: headnp.py).  states: env = how much, enva/envc = which panorama (rest = env_b)"""
    import os; D = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'publish', 'tex', 'ARROW'); q = t.n('ShaderNodeSeparateXYZ', Vector=uv); x, y = t.mul(q.outputs[0], 1000.), t.mul(q.outputs[1], 1000.); up = t.mul(t.math('GREATER_THAN', t.n('ShaderNodeSeparateXYZ', Vector=o).outputs[2], 0.), 7.3); m2 = st(t, 'mir2')      # mir2 = last shot: approved, keeps its own formula and panorama (env_d)
    def nz(ax, ay, seed, d, shear=0.):
        v = t.n('ShaderNodeCombineXYZ', X=t.add(t.add(t.mul(x, 1. / ax), t.mul(y, shear)), seed * 13.7), Y=t.add(t.mul(y, 1. / ay), seed * 5.1), Z=t.add(up, seed * 3.3)).outputs[0]; return t.add(t.mul(t.math('SUBTRACT', t.noise(v, 1., d, .5), .5), 1.6), .5)
    c_ = lambda a: t.math('SUBTRACT', a, .5); wy = t.math('ABSOLUTE', y); u = t.math('DIVIDE', wy, t.add(t.add(wy, t.attr('dist')), .001)); sd = t.add(t.mul(t.attr('half'), 2.), -1.); tt = t.attr('tt')
    wh = nz(.55, 9., 5, 3., .25); wl = nz(.16, 6., 6, 2., .1)
    ty = t.add(t.mul(sd, t.mul(t.add(u, -.45), .30)), t.add(t.mul(c_(nz(11., 9., 1, 2.)), .20), t.mul(c_(nz(4.2, 3.1, 3, 2.)), .07))); tx = t.add(t.add(t.mul(c_(nz(14., 7., 2, 2.)), .16), t.mul(c_(nz(3.4, 4.4, 4, 2.)), .06)), t.add(t.mul(c_(wh), t.mixf(m2, .11, .16)), t.mul(c_(wl), .07)))
    fl = inv(t, ed); T = t.n('ShaderNodeVectorTransform', dict(vector_type='VECTOR', convert_from='OBJECT', convert_to='WORLD'), Vector=t.n('ShaderNodeCombineXYZ', X=t.mul(tx, fl), Y=t.mul(ty, fl), Z=0.).outputs[0]).outputs[0]
    g = t.n('ShaderNodeNewGeometry'); vm = lambda op, a, b: t.n('ShaderNodeVectorMath', dict(operation=op), i0=a, i1=b).outputs[0]; n = vm('NORMALIZE', vm('ADD', g.outputs['Normal'], T), (0, 0, 0)); I = g.outputs['Incoming']      # Incoming looks from the face to the lens
    c = t.math('MAXIMUM', t.n('ShaderNodeVectorMath', dict(operation='DOT_PRODUCT'), i0=I, i1=n).outputs['Value'], .02); cv = t.n('ShaderNodeVectorMath', dict(operation='SCALE'), i0=n); t.set(cv, 'Scale', t.mul(c, 2.)); R = vm('NORMALIZE', vm('SUBTRACT', cv.outputs[0], I), (0, 0, 0))
    def world(R):
        r = t.n('ShaderNodeSeparateXYZ', Vector=R); az = t.math('ARCTAN2', r.outputs[1], r.outputs[0]); el = t.math('ARCSINE', t.math('MINIMUM', t.math('MAXIMUM', r.outputs[2], -.9999), .9999)); w = t.n('ShaderNodeCombineXYZ', X=t.add(t.mul(az, -.5 / 3.14159265), .5), Y=t.add(t.mul(el, 1. / 3.14159265), .5)).outputs[0]
        im = [t.n('ShaderNodeTexImage', dict(image=bpy.data.images.load(os.path.join(D, f'env_{k}.exr'), check_existing=True), interpolation='Linear', extension='REPEAT'), Vector=w).outputs[0] for k in 'abcd']; return t.mix(m2, t.mix(st(t, 'envc'), t.mix(st(t, 'enva'), im[1], im[0]), im[2]), im[3])
    def calm(e):      # on the flats the fires are only a satin sheen; the bevel alone shows them hot
        l = t.n('ShaderNodeRGBToBW', Color=e).outputs[0]; k = t.math('DIVIDE', 1., t.add(1., t.mul(t.math('MAXIMUM', t.add(l, -.24), 0.), 2.4))); g = t.n('ShaderNodeCombineXYZ', X=l, Y=l, Z=l).outputs[0]; v = t.n('ShaderNodeVectorMath', dict(operation='SCALE'), i0=t.vmul(t.mix(.48, e, g), (.90, .97, 1.07))); t.set(v, 'Scale', k); return t.mix(m2, v.outputs[0], e)
    oxi = t.ramp(t.add(t.add(t.add(t.mul(c_(nz(9., 6., 7, 5.)), .85), t.mul(t.add(tt, -.52), .75)), t.mul(t.math('SUBTRACT', .42, u), .34)), t.add(t.mul(c_(wh), .22), .5)), .34, .92)      # fire scale: dark blue-black, thickest at the neck and beside the ridge
    a = t.mul(t.mul(inv(t, t.mul(oxi, t.mixf(m2, .80, .74))), t.add(t.mixf(m2, .66, .62), t.mul(wh, t.mixf(m2, .66, .75)))), t.mul(inv(t, t.mul(st(t, 'mir2'), .48)), .74)); a = t.mul(a, t.add(1., t.mul(t.ramp(nz(1.3, 14., 11, 2., .9), .82, .88), t.mul(inv(t, t.mul(st(t, 'mir2'), .75)), .7)))); a = t.mul(a, inv(t, t.mul(t.mul(t.ramp(nz(.8, .8, 12, 2.), .76, .84), t.ramp(tt, .3, .8)), .6)))
    sg = t.n('ShaderNodeCombineXYZ', X=t.mul(x, 1. / 17.), Y=t.mul(sd, 3.), Z=up).outputs[0]; bn = t.add(t.mul(c_(t.noise(sg, 1., 1.5, .45)), 1.9), .5); nick = None      # one thin line that swells and fades; three nicks from use
    for xi, sg_ in ((14.6, 1.), (37.8, 1.), (26.3, -1.)): k_ = t.mul(t.ramp(t.math('ABSOLUTE', t.add(x, -xi)), .62, .18), t.ramp(t.mul(sd, sg_), 0., .5)); nick = k_ if nick is None else t.math('MAXIMUM', nick, k_)
    nk = inv(t, t.mul(nick, .85)); lo = t.mixf(t.ramp(bn, .15, .85), .52, .26); be = t.mixf(m2, t.ramp(ed, lo, t.add(lo, .26)), t.ramp(ed, .10, .50)); hot = t.mul(t.mul(t.add(.5, wh), .85), t.mixf(m2, t.mul(nk, t.add(.30, t.mul(t.ramp(bn, .12, .90), 1.0))), 1.)); col = t.mix(be, calm(world(R)), world(vm('NORMALIZE', vm('ADD', R, (0, 0, .25)), (0, 0, 0)))); e = t.n('ShaderNodeEmission', Color=col, Strength=t.mixf(be, a, hot)).outputs[0]
    gz = t.ramp(c, .42, .06); rim = t.n('ShaderNodeEmission', Color=t.mix(t.ramp(t.n('ShaderNodeSeparateXYZ', Vector=n).outputs[2], -.35, .35), (1., .50, .20), (.70, .84, 1.)), Strength=t.mul(t.mul(t.math('MAXIMUM', be, t.mul(gz, .35)), t.mul(gz, .95)), t.mul(t.add(.35, t.mul(wh, 1.1)), t.mixf(m2, t.mul(t.add(.40, t.mul(t.ramp(bn, .22, .84), .70)), inv(t, t.mul(st(t, 'fric'), .8))), 1.)))).outputs[0]      # edge-on the whole blade is a line: the honed edge then glints, cold from the sky, warm from the fires
    # f588-604, the last look before the points meet: cold line on the upper bevel, thin ridge, fire in the lower facet
    rd = st(t, 'ready'); hf = t.attr('half'); br = t.mul(nk, t.add(.45, t.mul(t.ramp(bn, .12, .90), .95))); cold = t.add(t.mul(t.mul(be, inv(t, hf)), t.mul(br, 1.15)), t.mul(t.ramp(u, .035, .008), .34)); fire = t.add(t.mul(t.mul(be, hf), t.mul(br, 1.2)), t.mul(t.mul(t.mul(hf, inv(t, be)), inv(t, t.mul(oxi, .8))), t.mul(t.ramp(wh, .30, .78, .12, 1.), t.ramp(tt, 1., .25, .15, .62))))
    rs = t.n('ShaderNodeAddShader', i0=t.n('ShaderNodeEmission', Color=(.70, .86, 1.), Strength=t.mul(cold, rd)).outputs[0], i1=t.n('ShaderNodeEmission', Color=(1., .43, .14), Strength=t.mul(fire, rd)).outputs[0]).outputs[0]
    return t.n('ShaderNodeAddShader', i0=t.n('ShaderNodeAddShader', i0=e, i1=rim).outputs[0], i1=rs).outputs[0]
def steel(name, foe=False, mirror=False):
    t = NT(name); uv = t.n('ShaderNodeUVMap').outputs[0]; o = t.obj(); mm = t.vmul(uv, (1000., 1000., 1.))
    fo = t.attr('forge'); ed = t.attr('edge'); di = t.attr('dist'); fr = st(t, 'frost'); so = st(t, 'soot')
    big = t.noise(o, 60., 4., .6); fine = t.noise(o, 1400., 4., .65); cl0 = st(t, 'close')
    # stones: long fine lines, two slightly different directions, plus a few real scratches
    def lines(rot, sx, sy, sc, d=2.): return t.noise(t.n('ShaderNodeMapping', Vector=mm, Rotation=(0, 0, rot), Scale=(sx, sy, 1.)).outputs[0], sc, d, .6)
    l1 = lines(.05, .05, 14., 1.); l2 = lines(-.16, .04, 9., 1.); l3 = lines(.30, .05, 7., 1.); scr = t.ramp(t.math('MAXIMUM', l2, l3), .76, .82); stone = t.add(t.mul(l1, .6), t.mul(l2, .4))
    pit = t.n('ShaderNodeTexVoronoi', dict(feature='F1'), Vector=t.n('ShaderNodeVectorMath', dict(operation='ADD'), i0=mm, i1=t.vmul(t.n('ShaderNodeTexNoise', Vector=mm, Scale=1.4).outputs[1], (.9, .9, .9))).outputs[0], Scale=.55); prnd = t.n('ShaderNodeSeparateColor', Color=pit.outputs['Color']).outputs[0]
    pits = t.mul(t.ramp(pit.outputs[0], .30, .12), t.ramp(prnd, .80, .84)); pits = t.mul(pits, t.ramp(t.add(t.attr('tt'), t.mul(big, .5)), .62, .95))
    mask = t.ramp(t.add(t.add(fo, t.mul(cl0, t.mul(t.ramp(t.attr('tt'), .45, 1.), .16))), t.mul(t.math('SUBTRACT', t.add(big, t.mul(fine, .5)), .72), 1.1)), .30, .62)     # ragged border of the forge skin
    stain = t.mul(t.ramp(t.noise(o, 170., 5., .65), .56, .72), t.ramp(t.attr('tt'), .25, .85))
    col = t.mix(stain, (.60, .61, .625), (.46, .43, .40)); col = t.mix(pits, col, (.10, .075, .06)); col = t.mix(t.mul(so, t.ramp(t.add(big, t.mul(t.attr('tt'), .5)), .45, 1.0, .1, .75)), col, (.075, .062, .055))
    wav = t.bump(t.noise(t.vmul(mm, (.055, .11, 1.)), 1., 1., .4), 2.6e-5); n = t.bump(t.add(t.mul(stone, .5), t.mul(scr, -.9)), 1.1e-6, 1., wav); n = t.bump(t.add(t.mul(pits, -1.), 0.), 2.2e-5, 1., n)
    ro = t.add(t.mul(t.math('SUBTRACT', stone, .35, clamp=True), .07), .022); ro = t.add(ro, t.mul(stain, .10)); ro = t.add(ro, t.mul(t.add(pits, t.mul(so, .5)), .32)); ro = t.add(ro, t.mul(ed, .10))
    n2 = t.bump(lines(1.35, .12, 7., 1.), 3.5e-6, 1., wav)
    cl = st(t, 'close'); w1 = lines(1.22, .06, 5., 1.); w2 = lines(1.40, .05, 11., 1.); wh = t.add(t.mul(w1, .55), t.mul(w2, .45)); deep = t.ramp(t.math('MAXIMUM', w1, lines(1.05, .05, 6., 1.)), .66, .76)      # whetstone: across the flat, two grits, a few deep ones
    n = t.bump(t.mul(cl, t.add(wh, t.mul(deep, -.8))), 7.0e-6, 1., n); n = t.bump(t.mul(cl, t.noise(t.vmul(mm, (.13, .19, 1.)), 1., 2., .45)), 1.1e-4, 1., n); ro = t.add(ro, t.mul(cl, t.add(t.add(.13, t.mul(wh, .16)), t.mul(t.ramp(t.noise(o, 75., 4., .6), .36, .62), .20))));
    col = t.mix(t.mul(cl, t.ramp(wh, .40, .62, .0, .45)), col, (.30, .30, .31)); col = t.mix(t.mul(cl, t.mul(deep, .6)), col, (.82, .82, .83))
    a = t.bsdf(Base_Color=col, Metallic=1., Roughness=ro, Normal=n).outputs[0]
    if mirror: a = mirror_mix(t, a, t.bump(t.noise(t.vmul(mm, (.055, .11, 1.)), 1., 1., .4), 9e-6, 1., flatn(t)), col, t.mul(t.add(.70, t.mul(stone, .55)), inv(t, t.mul(t.ramp(t.math('MAXIMUM', l2, l3), .64, .74), .45))), ed)      # calmer normal than the steel: the picture must stay readable
    if mirror: a = mirror_mix2(t, a, t.mul(t.ramp(wh, .30, .66, .55, 1.15), inv(t, t.mul(deep, .55))), t.mul(inv(t, t.mul(pits, .8)), t.ramp(big, .30, .66, .35, 1.)))
    b = t.bsdf(Base_Color=col, Metallic=1., Roughness=.30, Normal=n2).outputs[0]
    s = mx(t, t.add(t.add(.055, t.mul(ed, .5)), t.mul(scr, .4)), a, b)
    ef = t.mul(t.mul(t.ramp(ed, .72, 1.), t.attr('half')), t.ramp(t.noise(t.vmul(o, (95., 200., 200.)), 1., 5., .7), t.math('SUBTRACT', .70, t.mul(st(t, 'efire'), .12)), t.math('SUBTRACT', .82, t.mul(st(t, 'efire'), .12)), .0, 1.)); s = t.n('ShaderNodeAddShader', i0=s, i1=t.n('ShaderNodeEmission', Color=t.mix(ef, (1., .20, .035), (1., .46, .14)), Strength=t.mul(ef, 1.7)).outputs[0]).outputs[0]      # the bevel catches the burning field behind the lens
    if mirror:      # B1: the polished bevel catches the pale sky above and the fires below, uneven along the edge
        be = t.mul(t.mul(t.ramp(ed, .10, .40), st(t, 'mir')), t.add(.12, t.mul(t.ramp(t.noise(t.vmul(o, (42., 60., 60.)), 1., 4., .6), .38, .66), 1.05))); hf = t.ramp(t.attr('half'), .4, .6)
        s = t.n('ShaderNodeAddShader', i0=s, i1=t.n('ShaderNodeEmission', Color=t.mix(hf, (1., .50, .20), (.74, .86, 1.)), Strength=t.mul(be, t.mixf(hf, .52, .46))).outputs[0]).outputs[0]
    if mirror: up_ = t.mul(st(t, 'mir2'), inv(t, t.attr('half'))); s = mx(t, t.mul(t.mul(st(t, 'env'), .93), inv(t, t.mul(up_, .97))), s, field(t, uv, o, ed, fo))      # not over the picture in the upper flat of the last shot
    if mirror:      # after the split both edges are hot from the friction, straw to dull red, uneven, gone by f690
        fq = t.ramp(t.noise(t.vmul(o, (120., 60., 60.)), 1., 4., .65), .34, .66, .25, 1.); fz = t.mul(t.mul(t.ramp(ed, .22, .85), fq), t.mul(st(t, 'fric'), t.mixf(t.attr('tt'), 1.25, .55))); s = t.n('ShaderNodeAddShader', i0=s, i1=t.n('ShaderNodeEmission', Color=t.mix(t.ramp(fz, .2, .95), (1., .13, .025), (1., .50, .17)), Strength=t.mul(fz, 2.6)).outputs[0]).outputs[0]
    # black forge skin with a little red rust, polished through on the high spots
    rust = t.ramp(t.add(t.noise(o, 260., 5., .7), t.mul(fine, .35)), .70, .90); sk = t.mix(t.noise(o, 420., 4., .6), (.030, .028, .028), (.075, .066, .06)); sk = t.mix(rust, sk, (.16, .062, .026)); cav = t.n('ShaderNodeNewGeometry').outputs['Pointiness']; hi = t.ramp(cav, .515, .56); sk = t.mix(t.mul(hi, .55), sk, (.34, .33, .32))
    hs = t.add(t.mul(fine, .6), t.mul(t.noise(o, 380., 3., .6), 1.)); f = t.bsdf(Base_Color=sk, Metallic=t.mul(inv(t, rust), .85), Roughness=t.add(.40, t.mul(fine, .25)), Normal=t.bump(hs, 1.1e-4)).outputs[0]
    s = mx(t, mask, s, f)
    # frost bloom: base, ridge flank and the hollow next to the neck; breath-thin veil further out
    h = hoar(t, o, 1.7); fm = t.add(t.mul(t.math('POWER', t.attr('tt'), 1.6), .84), t.mul(t.math('SUBTRACT', t.noise(o, 260., 7., .76), .5), 2.3)); lim = t.math('SUBTRACT', 1.80, t.mul(fr, .74)); m = t.mul(t.ramp(t.add(fm, t.mul(h, .42)), lim, t.add(lim, .20)), t.ramp(fr, .02, .12)); s = mx(t, t.mul(m, .80), s, frost_sh(t, h).outputs[0])
    return t.done(s)
def bamboo(name, foe=False):
    t = NT(name); uv = t.n('ShaderNodeUVMap').outputs[0]; sp = t.n('ShaderNodeSeparateXYZ', Vector=uv); o = t.obj(); s_ = sp.outputs[0]; fr = st(t, 'frost'); so = st(t, 'soot')
    yz = t.vmul(o, (14., 900., 900.)); fib = t.noise(yz, 1., 4., .6); fib2 = t.noise(t.vmul(o, (30., 3200., 3200.)), 1., 2., .5); big = t.noise(t.vmul(o, (16., 150., 150.)), 1., 4., .6); patch = t.noise(t.vmul(o, (9., 60., 60.)), 1., 5., .62)
    dash = t.ramp(t.noise(t.vmul(o, (75., 2300., 2300.)), 1., 1., .5), .70, .78); node = t.attr('node'); burn = t.attr('burn')
    if foe: c0, c1, c2, sc, coat = (.060, .026, .014), (.030, .014, .009), (.36, .235, .125), (.012, .008, .006), .90
    else: c0, c1, c2, sc, coat = (.082, .034, .023), (.036, .016, .012), (.27, .180, .108), (.014, .009, .007), .80
    c = t.mix(t.ramp(fib, .32, .7), c0, c1); c = t.mix(t.mul(t.ramp(big, .35, .75), .6), c, c1)
    sv = t.n('ShaderNodeCombineXYZ', X=s_).outputs[0]; ln = t.noise(sv, 17., 3., .6); nr = None      # along the shaft: every hand's breadth another colour
    for c_ in (.285, .53, .775): q = t.ramp(t.math('ABSOLUTE', t.math('SUBTRACT', s_, c_)), .040, .007); nr = q if nr is None else t.math('MAXIMUM', nr, q)
    c = t.mix(t.ramp(ln, .36, .62), t.mix(.55, c, c1), c); c = t.mix(t.mul(t.ramp(t.add(s_, t.mul(patch, .10)), .34, .16), .45 if not foe else 0.), c, sc)
    wear = t.ramp(t.add(t.add(t.add(patch, t.mul(t.math('SUBTRACT', fib, .5), .55)), t.mul(nr, .15)), t.mul(t.math('SUBTRACT', ln, .5), .22)), .62, .74); c = t.mix(t.mul(wear, .62 if not foe else .5), c, c2)
    sco = t.ramp(t.add(t.mul(burn, .55), t.mul(t.math('SUBTRACT', patch, .4), 1.1)), .28, .74); c = t.mix(t.mul(sco, .80), c, sc); c = t.mix(t.mul(dash, .5), c, tuple(x * .3 for x in c1))
    sq = t.mul(so, t.ramp(t.noise(t.vmul(o, (55., 130., 130.)), 1., 5., .7), .42, .64, .08, .93)); c = t.mix(sq, c, (.013, .011, .010))
    chip = t.ramp(t.add(t.noise(t.vmul(o, (300., 700., 700.)), 1., 4., .7), t.mul(wear, .12)), .70, .73); ct = t.mul(t.mul(inv(t, chip), coat), inv(t, t.mul(sq, .92)))
    n = t.bump(t.add(t.mul(fib, .7), t.mul(fib2, .3)), 2.4e-5); n = t.bump(chip, -1.5e-5, 1., n); mud = t.ramp(t.noise(o, 240., 5., .7), .66, .74); c = t.mix(t.mul(mud, .5), c, (.085, .06, .042))
    isl = t.ramp(t.add(t.noise(t.vmul(o, (34., 95., 95.)), 1., 5., .68), t.mul(t.math('SUBTRACT', fib, .5), .42)), .50, .64)      # 1 = lacquer still glossy, 0 = rubbed through
    scr = t.ramp(t.noise(t.vmul(o, (24., 1700., 1700.)), 1., 3., .6), .60, .70); ring = t.ramp(node, .10, .60)
    c = t.mix(t.mul(ring, .72), c, sc); c = t.mix(t.mul(inv(t, isl), .30), c, c1); c = t.mix(t.mul(scr, .30), c, c2); ct = t.mul(ct, t.mul(t.add(.10, t.mul(isl, .62)), inv(t, t.mul(scr, .8)))); ct = t.mul(ct, inv(t, t.mul(ring, .7)))
    n = t.bump(scr, -1.3e-5, 1., n)
    ro = t.add(t.add(.42, t.mul(fib, .20)), t.mul(t.math('MAXIMUM', mud, chip), .2)); ro = t.add(ro, t.mul(inv(t, isl), .12)); ro = t.add(ro, t.mul(sq, .25))
    # lacquer bands: black over every node, behind the head and before the feathers, each between two hairlines
    bl = hl = None
    for c_, w_ in ((.285, .0048), (.53, .0048), (.775, .0048), (.160, .0105), (.806, .0085)):
        q = t.math('ABSOLUTE', t.math('SUBTRACT', s_, c_)); a_ = t.ramp(q, w_ + 2e-4, w_ - 2e-4); b_ = t.ramp(t.math('ABSOLUTE', t.math('SUBTRACT', q, w_ + .0011)), 7.0e-4, 4.0e-4); bl = a_ if bl is None else t.math('MAXIMUM', bl, a_); hl = b_ if hl is None else t.math('MAXIMUM', hl, b_)
    ok = t.mul(inv(t, chip), t.ramp(patch, .66, .60, .25, 1.)); bl = t.mul(bl, ok); hl = t.mul(t.mul(hl, ok), inv(t, t.mul(sq, .8))); c = t.mix(bl, c, (.012, .009, .009)); c = t.mix(hl, c, (.50, .085, .035) if not foe else (.46, .33, .17)); ct = t.math('MAXIMUM', ct, t.mul(bl, .85)); ro = t.add(ro, t.mul(bl, -.12))
    cn = None
    if not foe and not REST:      # went through the burning banner: lacquer charred, blistered and cracked, most on the front half; a few blisters burst open to the brown wood, grey ash on the rims
        bz = t.mul(so, t.mul(t.ramp(t.add(t.noise(t.vmul(o, (30., 80., 80.)), 1., 5., .66), t.mul(t.ramp(s_, .55, .12), .13)), .50, .64), t.ramp(s_, .92, .40, .40, 1.)))
        k_ = t.n('ShaderNodeTexVoronoi', dict(feature='F1'), Vector=t.vmul(o, (520., 900., 900.)), Scale=1.); e_ = t.n('ShaderNodeTexVoronoi', dict(feature='DISTANCE_TO_EDGE'), Vector=t.vmul(o, (520., 900., 900.)), Scale=1.).outputs[0]; bub = t.ramp(k_.outputs[0], .62, .05); crk = t.ramp(e_, .09, .015); rnd = t.n('ShaderNodeSeparateColor', Color=k_.outputs['Color']).outputs[0]; pop = t.mul(t.ramp(rnd, .86, .90), t.ramp(k_.outputs[0], .46, .34)); rimb = t.mul(t.ramp(rnd, .86, .90), t.ramp(t.math('ABSOLUTE', t.add(k_.outputs[0], -.44)), .10, .02))
        c = t.mix(t.mul(bz, .90), c, (.014, .0115, .010)); c = t.mix(t.mul(t.mul(bz, pop), .8), c, (.17, .085, .042)); c = t.mix(t.mul(bz, t.add(t.mul(rimb, .55), t.mul(crk, .30))), c, (.20, .19, .18))
        cn = t.mul(bz, t.add(t.add(t.mul(bub, .9), t.mul(crk, -.7)), t.mul(pop, -1.1))); n = t.bump(cn, 1.9e-4, 1., n); ct = t.mul(ct, inv(t, t.mul(bz, t.add(.35, t.mul(t.math('MAXIMUM', pop, crk), .6))))); ro = t.add(ro, t.mul(bz, .16))
    s = t.bsdf(Base_Color=c, Roughness=ro, Specular_IOR_Level=.38, Coat_Weight=ct, Coat_Roughness=t.add(.20, t.add(t.mul(fib2, .22), t.mul(so, .25))), Coat_Tint=(1., .86, .70) if not foe else (1., .95, .85), Normal=n, Coat_Normal=(lambda q: q if cn is None else t.bump(cn, 1.9e-4, 1., q))(t.bump(t.add(t.add(fib, t.mul(big, 2.)), t.mul(fib2, .8)), 2.6e-5))).outputs[0]
    up = t.n('ShaderNodeVectorMath', dict(operation='DOT_PRODUCT'), i0=t.n('ShaderNodeTexCoord').outputs['Normal'], i1=(0., .883, .469)).outputs['Value']
    if not REST:
        em = st(t, 'ember'); cb = t.add(t.noise(t.vmul(o, (55., 260., 260.)), 1., 6., .72), t.mul(node, .05)); rim = t.mul(t.ramp(t.math('ABSOLUTE', t.math('SUBTRACT', cb, .615)), .024, .0), t.ramp(t.noise(o, 1900., 3., .7), .40, .62)); core = t.mul(t.ramp(cb, .62, .70), t.ramp(t.noise(o, 2600., 3., .7), .52, .70)); sel = t.add(.70, t.mul(em, -.46)); gl = t.mul(t.mul(t.math('MAXIMUM', rim, t.mul(core, .6)), t.ramp(t.noise(t.vmul(o, (9., 30., 30.)), 1., 1., .5), sel, t.add(sel, .06))), t.mul(em, t.add(1.6, t.mul(em, -.6))))      # they go out one patch after the other; the last one dies at f590
        yz_ = t.n('ShaderNodeSeparateXYZ', Vector=o); fc_ = t.math('DIVIDE', t.add(t.mul(yz_.outputs[1], .766), t.mul(yz_.outputs[2], -.643)), .0040); wd = t.mul(t.ramp(t.math('ABSOLUTE', t.add(t.add(s_, -.127), t.mul(t.math('SUBTRACT', big, .5), .012))), .015, .004), t.ramp(fc_, -.25, .45))      # the last ember: a hand's breadth behind the head, on the side the lens sees in f562-588
        l_ = t.mul(t.mul(wd, t.math('MAXIMUM', t.mul(rim, 1.0), t.mul(t.ramp(cb, .47, .62), t.ramp(t.noise(o, 2100., 3., .7), .40, .62)))), t.ramp(em, .0, .30, 0., .62)); gl = t.math('MAXIMUM', gl, l_)
        s = t.n('ShaderNodeAddShader', i0=s, i1=t.n('ShaderNodeEmission', Color=t.mix(gl, (1., .085, .008), (1., .33, .06)), Strength=t.mul(t.ramp(gl, .04, .8), 32.)).outputs[0]).outputs[0]
    h = hoar(t, o, .9); fm = t.add(t.add(t.mul(t.noise(t.vmul(o, (40., 190., 190.)), 1., 5., .7), 1.0), t.mul(up, t.add(.16, t.mul(inv(t, st(t, 'wet')), .26)))), t.mul(t.math('MAXIMUM', node, 0.), .16)); lim = t.math('SUBTRACT', 1.06, t.mul(fr, .32)); m = t.mul(t.ramp(t.add(fm, t.mul(t.math('SUBTRACT', h, .4), .45)), lim, t.add(lim, .13)), t.ramp(fr, .02, .12))
    return t.done(mx(t, t.mul(m, .9), s, frost_sh(t, h).outputs[0]))
def silk(name, c1, c2, worn=(.30, .22, .15), coat=.5):
    t = NT(name); uv = t.n('ShaderNodeSeparateXYZ', Vector=t.n('ShaderNodeUVMap').outputs[0]); o = t.obj(); fr = st(t, 'frost'); so = st(t, 'soot'); u, v = uv.outputs[0], uv.outputs[1]
    tw = t.math('SINE', t.mul(t.add(t.mul(v, 74.), t.mul(u, .55)), 6.2832)); big = t.noise(o, 170., 4., .6); fz = t.noise(o, 5200., 2., .7); rid = t.attr('ridge')
    c = t.mix(t.ramp(big, .35, .7), c1, c2); c = t.mix(t.mul(t.ramp(t.add(t.mul(rid, .4), big), .82, 1.0), .7), c, worn); c = t.mix(t.ramp(rid, .45, .0), c, tuple(x * .2 for x in c1)); c = t.mix(t.mul(so, t.ramp(big, .25, .70, .97, .70)), c, (.013, .0105, .0095)); wear = t.ramp(t.noise(o, 330., 3., .6), .52, .64)
    s = t.bsdf(Base_Color=c, Roughness=t.add(.48, t.mul(so, .20)), Sheen_Weight=t.mul(inv(t, so), .3), Sheen_Roughness=.4, Coat_Weight=t.mul(t.mul(inv(t, wear), coat), inv(t, t.mul(so, .88))), Coat_Roughness=.16, Normal=t.bump(t.add(t.mul(tw, .5), t.mul(fz, .5)), 2.2e-5)).outputs[0]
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
    c = t.mix(t.ramp(fib, .30, .72), (.78, .68, .50), (.90, .83, .68)); c = t.mix(t.mul(ves, .7), c, (.42, .30, .185)); c = t.mix(t.mul(t.ramp(big, .55, .8), .3), c, (.62, .49, .32))
    b = t.bsdf(Base_Color=c, Roughness=t.add(.62, t.mul(fib, .25)), Specular_IOR_Level=.28, Normal=t.bump(t.add(t.mul(fib, .8), t.mul(ves, -.8)), 1.3e-4)).outputs[0]; tl = t.n('ShaderNodeBsdfTranslucent', Color=t.mix(.2, c, (1., .84, .60))).outputs[0]; return t.done(mx(t, thin, b, tl))
def fibre(name):
    t = NT(name); f = t.attr('frr'); c = t.mix(f, (.72, .575, .37), (.86, .75, .55)); c = t.mix(t.ramp(f, .86, .9), c, (.30, .18, .09)); b = t.bsdf(Base_Color=c, Roughness=.38, Specular_IOR_Level=.5).outputs[0]; return t.done(mx(t, .42, b, t.n('ShaderNodeBsdfTranslucent', Color=t.mix(.4, c, (1., .8, .5))).outputs[0]))
def thread(name, c1, c2):
    t = NT(name); u = t.attr('u'); r = t.attr('ridge'); n = t.math('SINE', t.mul(t.add(u, t.mul(r, .02)), 6.2832 * 30)); c = t.mix(t.attr('seedp'), c1, c2); return t.done(t.bsdf(Base_Color=c, Roughness=.42, Sheen_Weight=.5, Sheen_Roughness=.35, Normal=t.bump(n, 1.5e-5)))
def spark(name):
    t = NT(name); h = t.attr('heat'); return t.done(t.n('ShaderNodeEmission', Color=t.mix(t.ramp(h, .4, 2.), (1., .38, .08), (1., .78, .45)), Strength=t.mul(t.add(t.mul(h, 24.), 6.), st(t, 'glow'))))
def dust_steel(name):
    t = NT(name); return t.done(t.bsdf(Base_Color=(.42, .43, .45), Metallic=.7, Roughness=.35))
