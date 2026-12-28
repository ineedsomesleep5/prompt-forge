"""materials of the new water. attributes: fcd = (u, v, 0) metres carried by the flow, rcd = the same for the ripples (drawn out where the water runs fast), foam = cover, L = light that comes out of the water,
dim = share of the sky mirror that is taken away, calm = share of the ripples that is taken away; sea only: fcd2 + fw = a second set of coordinates and its share (one sea fades into the next)"""
import bpy, numpy as np, os, hull
from wv_lib import *
import wv_mats as M
LACE = os.path.join(HERE, "tex_lace.png")
def water(name="WW_water", lam=9000., foam=True, two=False):
    m, n = mat(name); at = lambda a, o="Vector": M.at(n, a, o); uv = at("fcd"); cov = at("foam", "Fac"); L = at("L"); cal = n.m("SUBTRACT", 1., at("calm", "Fac")); im = image(LACE); im.colorspace_settings.name = "Non-Color"; rip = image(os.path.join(HERE, "tex_rip.png")); rip.colorspace_settings.name = "Non-Color"; dist = n("ShaderNodeLightPath", out=None).outputs["Ray Length"]
    sx = n("ShaderNodeSeparateXYZ", out=None); n.put(sx.inputs[0], n("ShaderNodeNewGeometry", out=None).outputs["Normal"]); nz = sx.outputs[2]                  # steep water is pulled smooth
    ad = lambda *a: a[0] if len(a) == 1 else n.m("ADD", a[0], ad(*a[1:])); mul = lambda a, b: n.m("MULTIPLY", a, b); of = lambda a, k: mul(n.m("SUBTRACT", a, .5), k); T_ = lambda c, L_, o, **k: tex(n, im, n.v("ADD", n.sc(c, 1/L_), (*o, 0)), **k)
    ripple = lambda c: ad(tex(n, rip, n.sc(c, 1/7.3)), mul(tex(n, rip, n.v("ADD", n.sc(c, 1/1.9), (.3, .7, 0))), .22))
    def lace(c):
        """how long a spot stays white (0..1) and its finest layer"""
        bn = n("ShaderNodeTexNoise", out=None, Scale=2.6, Detail=5., Roughness=.72); n.put(bn.inputs["Vector"], c); f = T_(c, 6.3, (.37, .11)); return ad(T_(c, 48., (0, 0), interpolation="Cubic"), of(f, .34), of(T_(c, 171., (.13, .57)), .42), of(T_(c, 17.7, (.71, .23)), .26), of(bn.outputs[0], .75)), f
    h = ripple(at("rcd")); g, T2 = lace(uv)
    if two: fw = at("fw", "Fac"); c2 = at("fcd2"); g2, _ = lace(c2); mx = lambda a, b: ad(mul(a, n.m("SUBTRACT", 1., fw)), mul(b, fw)); h = mx(h, ripple(c2)); g = mx(g, g2)
    wn = M.bump(n, h, mul(n.mr(dist, 25., 140., .85, .16, "LINEAR"), mul(n.mr(nz, .15, .75, .85, 1.), cal)), .55)
    fr = n("ShaderNodeFresnel", out=None, IOR=1.333); n.put(fr.inputs["Normal"], wn); mir = mul(fr.outputs[0], n.m("SUBTRACT", 1., at("dim", "Fac"))); gl = n("ShaderNodeBsdfGlossy", (1, 1, 1, 1), n.mr(dist, 30., 1500., .05, .30, "LINEAR"), Normal=wn); w = n("ShaderNodeMixShader", mir, n("ShaderNodeEmission", L, 1.), gl)
    e = n.m("SUBTRACT", g, n.m("SUBTRACT", 1.0, cov)); fm = n.mr(e, .0, .26); thick = n.mr(e, 0., .55); fb = M.bump(n, ad(n.mr(e, -.02, .5), mul(T2, .35)), .8, .22)
    col = n.mix(thick, (.60, .70, .74, 1), (.90, .92, .925, 1)); fo = n("ShaderNodeMixShader", .22, n("ShaderNodeBsdfDiffuse", col, .6, fb), n("ShaderNodeBsdfTranslucent", col, fb)); fo = n("ShaderNodeAddShader", fo, n("ShaderNodeEmission", L, 1.15)); w = n("ShaderNodeMixShader", mul(fm, n.mr(thick, 0., .5, .55, 1.)), w, fo)
    mout(n, hull.shader(n, M.fog(n, w, lam))); return m
def water3(name="WW_wat2", lam=9000.):
    """as water(), on two sets of renewed coordinates (fcd, fcd2 = y, x, z), each laid on from above and from the side (tw, tw2 = share of the side)"""
    m, n = mat(name); at = lambda a, o="Vector": M.at(n, a, o); cov = at("foam", "Fac"); L = at("L"); cal = n.m("SUBTRACT", 1., at("calm", "Fac")); im = image(LACE); im.colorspace_settings.name = "Non-Color"; rip = image(os.path.join(HERE, "tex_rip.png")); rip.colorspace_settings.name = "Non-Color"; dist = n("ShaderNodeLightPath", out=None).outputs["Ray Length"]
    sx = n("ShaderNodeSeparateXYZ", out=None); n.put(sx.inputs[0], n("ShaderNodeNewGeometry", out=None).outputs["Normal"]); nz = sx.outputs[2]; ad = lambda *a: a[0] if len(a) == 1 else n.m("ADD", a[0], ad(*a[1:])); mul = lambda a, b: n.m("MULTIPLY", a, b); of = lambda a, k: mul(n.m("SUBTRACT", a, .5), k); T_ = lambda c, L_, o, **k: tex(n, im, n.v("ADD", n.sc(c, 1/L_), (*o, 0)), **k); rs = at("rs", "Fac"); inv = lambda w: n.m("SUBTRACT", 1., w); fw = at("fw", "Fac")
    ripple = lambda c: ad(tex(n, rip, n.sc(c, 1/7.3)), mul(tex(n, rip, n.v("ADD", n.sc(c, 1/1.9), (.3, .7, 0))), .22)); lin = lambda a, b, w: ad(mul(a, inv(w)), mul(b, w))
    def nor(a, b, w): k = n.m("SQRT", ad(mul(w, w), mul(inv(w), inv(w)))); return ad(n.m("DIVIDE", lin(n.m("SUBTRACT", a, .5), n.m("SUBTRACT", b, .5), w), k), .5)      # two laces mixed keep their contrast
    def lace(c):
        bn = n("ShaderNodeTexNoise", out=None, Scale=2.6, Detail=5., Roughness=.72); n.put(bn.inputs["Vector"], c); f = T_(c, 6.3, (.37, .11)); return ad(T_(c, 48., (0, 0), interpolation="Cubic"), of(f, .34), of(T_(c, 171., (.13, .57)), .42), of(T_(c, 17.7, (.71, .23)), .26), of(bn.outputs[0], .75)), f
    G = []
    for a, b in (("fcd", "tw"), ("fcd2", "tw2")):
        s = n("ShaderNodeSeparateXYZ", out=None); n.put(s.inputs[0], at(a)); w = at(b, "Fac"); r = []
        sd = ad(mul(s.outputs[0], .45), s.outputs[1])                      # the side projection is as wide as y + x (skin2.su)
        for u_, q in ((s.outputs[0], s.outputs[1]), (sd, s.outputs[2])):
            c = n("ShaderNodeCombineXYZ", out=None); n.put(c.inputs[0], u_); n.put(c.inputs[1], q); e = n("ShaderNodeCombineXYZ", out=None); n.put(e.inputs[0], u_); n.put(e.inputs[1], mul(q, rs)); r.append((*lace(c.outputs[0]), ripple(e.outputs[0])))
        G.append((nor(r[0][0], r[1][0], w), lin(r[0][1], r[1][1], w), lin(r[0][2], r[1][2], w)))
    g = nor(G[0][0], G[1][0], fw); T2 = lin(G[0][1], G[1][1], fw); h = lin(G[0][2], G[1][2], fw)
    # flat water in the barrel: short ripples that drift evenly with the stream (adv = metres), across the drawn-out ones, so the glitter breaks into sparks and not into combed lines
    ps = n("ShaderNodeSeparateXYZ", out=None); n.put(ps.inputs[0], n("ShaderNodeNewGeometry", out=None).outputs["Position"]); xa = n.m("ADD", ps.outputs[0], at("adv", "Fac")); c3 = n("ShaderNodeCombineXYZ", ad(mul(ps.outputs[1], .93), mul(xa, .37)), ad(mul(xa, .93), mul(ps.outputs[1], -.37)), 0.); wf = mul(at("rip3", "Fac"), n.mr(nz, .80, .97)); h = ad(mul(n.m("SUBTRACT", h, .61), n.m("SUBTRACT", 1., mul(wf, .6))), mul(n.m("SUBTRACT", ripple(n.sc(c3, 1.6)), .61), mul(wf, .85)))
    wn = M.bump(n, h, mul(n.mr(dist, 25., 140., .85, .16, "LINEAR"), mul(n.mr(nz, .15, .75, .85, 1.), cal)), .55)
    fr = n("ShaderNodeFresnel", out=None, IOR=1.333); n.put(fr.inputs["Normal"], wn); mir = mul(fr.outputs[0], n.m("SUBTRACT", 1., at("dim", "Fac"))); gl = n("ShaderNodeBsdfGlossy", (1, 1, 1, 1), n.mr(dist, 30., 1500., .05, .30, "LINEAR"), Normal=wn); w = n("ShaderNodeMixShader", mir, n("ShaderNodeEmission", L, 1.), gl)
    e = n.m("SUBTRACT", g, n.m("SUBTRACT", 1.0, cov)); fm = n.mr(e, .0, .26); thick = n.mr(e, 0., .55); fb = M.bump(n, ad(n.mr(e, -.02, .5), mul(T2, .35)), .8, .22)
    col = n.mix(thick, (.60, .70, .74, 1), (.90, .92, .925, 1)); fo = n("ShaderNodeMixShader", .22, n("ShaderNodeBsdfDiffuse", col, .6, fb), n("ShaderNodeBsdfTranslucent", col, fb)); fo = n("ShaderNodeAddShader", fo, n("ShaderNodeEmission", L, 1.15)); w = n("ShaderNodeMixShader", mul(fm, n.mr(thick, 0., .5, .55, 1.)), w, fo)
    mout(n, hull.shader(n, M.fog(n, w, lam))); return m
def foam_points(name="WW_foam", lam=9000.):
    m, n = mat(name); d = n("ShaderNodeBsdfDiffuse", (.93, .95, .95, 1), 1.); t = n("ShaderNodeBsdfTranslucent", (.93, .95, .95, 1)); mout(n, M.fog(n, n("ShaderNodeMixShader", .4, d, t), lam)); return m
def build(s): return dict(water=water(two=True), wat2=water3(), sea=water("WW_sea", two=True), foam=foam_points())
def frame(s, f): hull.frame(f)
