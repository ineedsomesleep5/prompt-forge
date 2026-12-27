r"""ARMY: the marble, the gold, the obsidian and the ember of the whole film + the common base / collar profile. Owner: board.

    import sys; sys.path.append(r"{{FOLDER}}\shared"); import army

MATERIALS (cached by name, call as often as you like). lod 0 = hero, fills the screen; 1 = middle; 2 = far, very cheap
    army.marble(lod)          Carrara, grey clouds, veins of real gold, polished        army.stone("w", lod)
    army.obsidian(lod)        black volcanic glass, conchoidal chips, ember hairlines   army.stone("b", lod)
    army.inlay(side, lod)     the ring lines: real gold (w) / glowing ember (b)
    army.marble_inside(lod)   broken sugar-white marble with liquid gold and golden light    army.inside("w", lod)
    army.obsidian_inside(lod) molten ember under a broken black glass crust                 army.inside("b", lod)
    army.gold(lod), army.liquid_gold(), army.lava()
    army.slots(side, lod)     [stone, inlay, inside]   <- use this slot order on every piece: 0 stone, 1 inlay, 2 inside
  Coordinates: OBJECT coordinates in piece units (king = 1.0 high), so build the mesh in piece units and scale the OBJECT.
  Shards / pieces cut from a bigger mesh: pass coords="rest" and store a FLOAT_VECTOR point attribute "army_rest"
  (= position in the whole piece), then the pattern runs through the cut without a seam.

CONTROLS (custom properties on the OBJECT, keyable; also work as instance attributes of the same name in geometry nodes):
    army.set_glow(obj, 0..1+, frame=None)     how bright gold light / ember shines out of the cracks and the inlay
    army.set_crack(obj, 0..1, frame=None)     cracks climb from the foot (0 = none, black keeps its few hairlines) to the top (1)
    missing property = 0 = the normal, whole piece.

PROFILES (all sizes in piece units)
    p = army.base(R, neck_r, neck_z)          the common foot of the whole set. R = base radius. Ends at (neck_r, neck_z), going straight up.
    p.curve/.line/.arc/...                    go on with your stem
    army.collar(p, r_in, r_out, z)            the common double collar under the head (inlaid ring between two discs). Height = .19*r_out*2
    me = army.lathe(p, side, lod, name)       turned mesh with the slots above, crisp edges, real chips at the foot (lod 0, 1)
  Then join your head to it (army.join([...], name)). Object origin = centre of the foot, z = 0 on the ground, +Y forward.
"""
import bpy, math, numpy as np
from math import pi, sin, cos

HEIGHT = dict(king=1.0, queen=.90, bishop=.78, knight=.72, rook=.62, pawn=.55)
RADIUS = dict(king=.21, queen=.20, bishop=.18, knight=.19, rook=.19, pawn=.16)
SQUARE = .56

# ------------------------------------------------------------------ nodes
class N:
    def __init__(s, t): s.t = t; s.x = 0
    def __call__(s, ty, *a, out=0, **k):
        n = s.t.nodes.new(ty); s.x += 1; n.location = (s.x % 40*180, -(s.x//40)*300)
        for p in list(k):
            if hasattr(n, p) and p not in n.inputs: setattr(n, p, k.pop(p))
        ins = [i for i in n.inputs if i.enabled]
        for i, v in enumerate(a):
            if v is not None: s.put(ins[i], v)
        for p, v in k.items(): s.put(n.inputs[p.replace("_", " ")] if p.replace("_", " ") in n.inputs else n.inputs[p], v)
        o = [o for o in n.outputs if o.enabled]; return o[out] if o and out is not None else n
    def put(s, i, v):
        if v is None: return
        if isinstance(v, bpy.types.NodeSocket): s.t.links.new(v, i)
        else:
            try: i.default_value = v
            except Exception: i.default_value = (*v, 1) if hasattr(v, "__len__") and len(v) == 3 else (v,)*len(i.default_value)
    def m(s, op, a, b=None, c=None, clamp=False): return s("ShaderNodeMath", a, b, c, operation=op, use_clamp=clamp)
    def add(s, *a):
        r = a[0]
        for b in a[1:]: r = s.m("ADD", r, b)
        return r
    def mul(s, *a):
        r = a[0]
        for b in a[1:]: r = s.m("MULTIPLY", r, b)
        return r
    def sub(s, a, b): return s.m("SUBTRACT", a, b)
    def mx(s, a, b): return s.m("MAXIMUM", a, b)
    def v(s, op, a, b=None, c=None): return s("ShaderNodeVectorMath", a, b, c, operation=op)
    def sc(s, v, k): return s("ShaderNodeVectorMath", v, k, operation="SCALE")
    def ramp(s, f, *st, interp="LINEAR"):
        n = s("ShaderNodeValToRGB", f, out=None); e = n.color_ramp; e.interpolation = interp
        while len(e.elements) < len(st): e.elements.new(.5)
        for i, (p, c) in enumerate(st): e.elements[i].position = p; e.elements[i].color = (c, c, c, 1) if not hasattr(c, "__len__") else (*c, 1)[:4]
        return n.outputs[0]
    def mr(s, v, a, b, c=0., d=1., it="SMOOTHSTEP"): return s("ShaderNodeMapRange", v, a, b, c, d, interpolation_type=it)
    def mix(s, f, a, b, bt="MIX"):
        n = s.t.nodes.new("ShaderNodeMix"); n.data_type = "RGBA"; n.blend_type = bt; s.put(n.inputs[0], f); s.put(n.inputs[6], a); s.put(n.inputs[7], b); return n.outputs[2]
    def noise(s, v, scale, detail=3., rough=.5, dist=0., col=False): return s("ShaderNodeTexNoise", v, Scale=scale, Detail=detail, Roughness=rough, Distortion=dist, out=1 if col else 0)
    def vor(s, v, scale, feature="F1", out=0, rnd=1.): return s("ShaderNodeTexVoronoi", v, Scale=scale, Randomness=rnd, feature=feature, out=out)
    def prop(s, name): return s("ShaderNodeAttribute", attribute_type="INSTANCER", attribute_name=name, out=2)
    def bump(s, h, strength, dist, nrm=None): return s("ShaderNodeBump", Height=h, Strength=strength, Distance=dist, Normal=nrm)

FIRE = [(0., (.003, .0003, .0001)), (.25, (.13, .005, .0002)), (.55, (.75, .060, .001)), (.82, (1., .15, .004)), (1., (1., .42, .030))]
GOLDLIGHT = [(0., (.03, .011, .001)), (.35, (.70, .21, .005)), (.7, (1., .40, .018)), (1., (1., .62, .10))]
GOLD = (1.0, .66, .20); GOLD_DEEP = (.95, .50, .10)

def _begin(name):
    m = bpy.data.materials.get(name)
    if m: return m, None
    m = bpy.data.materials.new(name); m.use_nodes = True; m.node_tree.nodes.clear(); m.use_fake_user = False; m.cycles.emission_sampling = "NONE"; return m, N(m.node_tree)
def _end(n, surf): o = n("ShaderNodeOutputMaterial", out=None); n.put(o.inputs[0], surf)
def _coords(n, coords):
    if coords == "rest": return n("ShaderNodeAttribute", attribute_type="GEOMETRY", attribute_name="army_rest", out=1)
    return n("ShaderNodeTexCoord", out=3)
def _offset(n, P):
    """every single piece gets its own veins: shift by the object's random number"""
    r = n("ShaderNodeObjectInfo", out=None); q = [o for o in r.outputs if o.name == "Random"][0]
    k = n("ShaderNodeCombineXYZ", n.mul(q, 17.3), n.mul(q, 9.1), n.mul(q, 31.7)); return n.v("ADD", P, k)
def _z(n, P): return n("ShaderNodeSeparateXYZ", P, out=2)
def _climb(n, P, big):
    """0..1: where the cracks have already arrived"""
    c = n.prop("army_crack"); h = n.add(n.mul(_z(n, P), .92), n.mul(n.sub(big, .5), .7), .06)
    return n.mul(n.mr(n.sub(n.mul(c, 1.42), h), 0., .10), n.mr(c, 0., .02)), c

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

def obsidian(lod=0, coords="object", crack_scale=4.6):
    name = "ARMY_obsidian_%d%s" % (lod, "_rest" if coords == "rest" else ""); m, n = _begin(name)
    if n is None: return m
    P = _coords(n, coords); glow = n.prop("army_glow"); fres = n("ShaderNodeLayerWeight", Blend=.32, out=1)
    if lod >= 2:
        d = n.vor(P, 4.6, "DISTANCE_TO_EDGE"); ln = n.mul(n.mr(d, .022, .010), n.mr(n.noise(P, 2.4, 1.), .50, .60))
        _end(n, n("ShaderNodeBsdfPrincipled", Base_Color=n.mix(fres, (.006, .0055, .006), (.050, .030, .020)), Roughness=.13, IOR=1.55, Emission_Color=(1., .13, .003, 1), Emission_Strength=n.mul(ln, n.add(n.mul(glow, 3.2), 1.7)))); return m
    Q = _offset(n, P); big = n.noise(P, 1.9, 2.)
    # flow bands of volcanic glass: faint silver-brown sheen
    warp = n.sc(n.v("SUBTRACT", n.noise(Q, 1.4, 3., .5, col=True), (.5, .5, .5)), .9); W = n.v("ADD", Q, warp)
    band = n.noise(n.v("MULTIPLY", W, (.7, .7, 7.)), 3.2, 3. if lod == 0 else 2., .55)
    col = n.mix(n.mr(band, .46, .70), (.0045, .0042, .0048), (.026, .021, .018)); col = n.mix(n.mul(fres, .8), col, (.085, .046, .026))
    foot = n.mr(_z(n, P), .10, .055)
    rough = n.add(n.mul(n.mr(band, .4, .7), .07), .035, n.mul(foot, .10), n.mul(n.mr(n.noise(Q, 9., 4., .6), .5, .75), .13))
    # conchoidal scars: shell-shaped bowls with ripples, only in some cells
    V = n("ShaderNodeTexVoronoi", n.v("ADD", Q, n.sc(warp, .10)), Scale=6.5, feature="F1", out=None); vd, vc = V.outputs[0], V.outputs[1]
    pick = n.mr(n("ShaderNodeSeparateColor", vc, out=0), .66, .70); pick = n.mx(pick, n.mul(foot, .8))
    bowl = n.mr(vd, .44, .02, 0., 1., "LINEAR"); rip = n.mul(n.m("SINE", n.add(n.mul(vd, 62.), n.mul(n.noise(Q, 5., 2.), 16.))), n.mr(vd, .10, .36), n.mr(n.noise(Q, 3.7, 1.), .48, .62))
    con = n.mul(pick, n.add(n.mul(n.m("POWER", bowl, 1.6), -1.3), n.mul(rip, .05)))
    # ember hairlines
    clb, c = _climb(n, P, big); base = n.mul(n.mr(n.noise(Q, 2.4, 2.), .535, .62), .8); cov = n.mx(clb, base)
    d = n.vor(n.v("ADD", P, n.sc(n.v("SUBTRACT", n.noise(P, 5., 3., .6, col=True), (.5, .5, .5)), .15)), crack_scale, "DISTANCE_TO_EDGE")
    wd = n.add(n.mul(clb, .011), n.mul(big, .010), .001); q = n.m("DIVIDE", d, wd); ln = n.mul(n.mr(q, 1.15, .55), cov)
    halo = n.mul(n.m("POWER", n.m("SUBTRACT", 1., n.m("DIVIDE", d, .15), clamp=True), 5.), cov)
    vary = n.mr(n.noise(P, 7., 2.), .3, .7, .25, 1.); heat = n.add(n.mul(n.mr(q, 1.1, .1), n.add(n.mul(glow, .3), .42)), n.mul(vary, .22), .12); ec = n.ramp(heat, *FIRE)
    em = n.add(n.mul(ln, vary, n.add(n.mul(glow, 4.4), 2.2)), n.mul(halo, n.add(n.mul(glow, .8), .07)))
    if lod == 0:
        pt = n("ShaderNodeNewGeometry", out=None).outputs["Pointiness"]; edge = n.mr(pt, .53, .60); col = n.mix(n.mul(edge, .7), col, (.10, .062, .040)); rough = n.add(rough, n.mul(edge, .10))
    h = n.add(con, n.mul(ln, -1.2))
    if lod == 0: h = n.add(h, n.mul(n.noise(Q, 42., 2.), .045))
    nr = n.bump(h, .75, .006)
    _end(n, n("ShaderNodeBsdfPrincipled", Base_Color=col, Roughness=rough, IOR=1.62, Coat_Weight=.55, Coat_Roughness=.26, Coat_IOR=1.7, Normal=nr, Emission_Color=ec, Emission_Strength=em)); return m

def gold(lod=0):
    m, n = _begin("ARMY_gold_%d" % lod)
    if n is None: return m
    P = n("ShaderNodeTexCoord", out=3); glow = n.prop("army_glow"); k = {}
    if lod == 0: a = n.noise(P, 26., 4., .6); k = dict(Normal=n.bump(a, .25, .004)); r = n.mr(a, .35, .7, .12, .30)
    else: r = .2
    _end(n, n("ShaderNodeBsdfPrincipled", Base_Color=(*GOLD, 1), Metallic=1., Roughness=r, Emission_Color=(1., .52, .05, 1), Emission_Strength=n.add(n.mul(glow, 3.5), .05), **k)); return m
def ember(lod=0):
    m, n = _begin("ARMY_ember_%d" % lod)
    if n is None: return m
    P = n("ShaderNodeTexCoord", out=3); glow = n.prop("army_glow"); a = n.noise(P, 14., 5. if lod == 0 else 2., .6) if lod < 2 else .55
    cr = n.mr(n.vor(P, 38., "DISTANCE_TO_EDGE"), .17, .02, .26, 1.) if lod < 2 else 1.      # dark crust, hot joints: no large bright area
    heat = n.add(n.mul(n.mr(a, .32, .74, .40, .88), cr) if lod < 2 else .66, n.mul(glow, .16))
    _end(n, n("ShaderNodeBsdfPrincipled", Base_Color=(.01, .008, .008, 1), Roughness=.35, Emission_Color=n.ramp(heat, *FIRE), Emission_Strength=n.add(n.mul(glow, 3.0), 1.7))); return m
def inlay(side, lod=0): return gold(lod) if side == "w" else ember(lod)

def marble_inside(lod=0, coords="object"):
    m, n = _begin("ARMY_marble_inside_%d%s" % (lod, "_rest" if coords == "rest" else ""))
    if n is None: return m
    P = _coords(n, coords); glow = n.prop("army_glow"); a = n.noise(P, 5.5, 4. if lod < 2 else 1., .6, .6); r = n.m("ABSOLUTE", n.sub(a, .5)); g = n.mx(n.mr(r, .085, .060), n.mr(a, .56, .60))
    core = n.mr(r, .05, .0); em = n.add(n.mul(g, n.add(n.mul(core, .75), .10), n.add(1., n.mul(glow, 2.4))), n.mul(n.mr(r, .15, .04), .05))
    col = n.mix(g, (.86, .84, .80), GOLD); k = {}
    if lod < 2: k = dict(Normal=n.bump(n.add(n.mul(n.vor(P, 95.), .5), n.mul(n.noise(P, 24., 4., .7), .9), n.mul(g, .5)), .8, .006))
    _end(n, n("ShaderNodeBsdfPrincipled", Base_Color=col, Metallic=g, Roughness=n.mr(g, 0., 1., .55, .12), Emission_Color=n.ramp(n.add(n.mul(core, .6), .38), *GOLDLIGHT), Emission_Strength=em, **k)); return m
def obsidian_inside(lod=0, coords="object"):
    m, n = _begin("ARMY_obsidian_inside_%d%s" % (lod, "_rest" if coords == "rest" else ""))
    if n is None: return m
    P = _coords(n, coords); glow = n.prop("army_glow"); a = n.noise(P, 4.2, 5. if lod < 2 else 2., .62, .8); d = n.vor(n.v("ADD", P, n.sc(n.noise(P, 6., 2., col=True), .12)), 11., "DISTANCE_TO_EDGE")
    heat = n.m("ADD", n.mul(n.mr(a, .32, .66), .78), n.mul(n.mr(d, .10, .0), .34), clamp=True); k = {}
    if lod < 2: k = dict(Normal=n.bump(n.add(n.mul(heat, -.9), n.mul(n.noise(P, 30., 3.), .3)), .8, .008))
    _end(n, n("ShaderNodeBsdfPrincipled", Base_Color=(.012, .009, .009, 1), Roughness=.16, IOR=1.55, Emission_Color=n.ramp(heat, *FIRE), Emission_Strength=n.mul(n.m("POWER", heat, 1.6), n.add(n.mul(glow, 2.6), 2.5)), **k)); return m
def liquid_gold():
    m, n = _begin("ARMY_liquid_gold")
    if n is None: return m
    glow = n.prop("army_glow"); f = n("ShaderNodeLayerWeight", Blend=.4, out=1)
    _end(n, n("ShaderNodeBsdfPrincipled", Base_Color=n.mix(f, (1., .63, .20), (1., .82, .45)), Metallic=1., Roughness=.045, Emission_Color=(1., .55, .12, 1), Emission_Strength=n.mul(glow, 3.))); return m
def lava(scale=3.):
    m, n = _begin("ARMY_lava")
    if n is None: return m
    P = n("ShaderNodeTexCoord", out=3); a = n.noise(P, scale, 6., .62, 1.1); r = n.m("ABSOLUTE", n.sub(a, .5)); heat = n.m("ADD", n.mr(r, .16, .0), n.mul(n.mr(a, .5, .8), .4), clamp=True)
    _end(n, n("ShaderNodeBsdfPrincipled", Base_Color=(.012, .009, .008, 1), Roughness=.45, Normal=n.bump(n.mul(heat, -1.), .8, .02), Emission_Color=n.ramp(heat, *FIRE), Emission_Strength=n.mul(n.m("POWER", heat, 1.7), 3.4))); return m

def stone(side, lod=0, coords="object"): return (marble if side == "w" else obsidian)(lod, coords)
def inside(side, lod=0, coords="object"): return (marble_inside if side == "w" else obsidian_inside)(lod, coords)
def slots(side, lod=0, coords="object"): return [stone(side, lod, coords), inlay(side, lod), inside(side, lod, coords)]
def _prop(o, k, v, f):
    o[k] = float(v)
    if f is not None: o.keyframe_insert('["%s"]' % k, frame=f)
def set_glow(o, v, frame=None): _prop(o, "army_glow", v, frame)
def set_crack(o, v, frame=None): _prop(o, "army_crack", v, frame)

# ------------------------------------------------------------------ profiles and lathe
class Prof:
    """a turned profile, from the foot upwards. Every segment has a slot (0 stone, 1 inlay). bev = small round on a corner"""
    def __init__(s, r=0., z=0.): s.p = [(r, z)]; s.m = []; s.b = [0.]
    @property
    def end(s): return s.p[-1]
    def line(s, r, z, m=0, bev=0.): s.p.append((r, z)); s.m.append(m); s.b.append(bev); return s
    def to(s, dr, dz, m=0, bev=0.): r, z = s.end; return s.line(r+dr, z+dz, m, bev)
    def arc(s, rc, zc, rx, rz, a0, a1, m=0, n=22):
        """ellipse arc, angles in degrees: 0 = outwards, 90 = up"""
        for i in range(n+1):
            a = math.radians(a0+(a1-a0)*i/n); s.line(rc+rx*cos(a), zc+rz*sin(a), m)
        return s
    def bulge(s, z1, d, r1=None, m=0, n=22):
        """half round (torus) from here up to z1, bulging out by d"""
        r0, z0 = s.end; r1 = r0 if r1 is None else r1
        for i in range(1, n+1): t = i/n; s.line(r0+(r1-r0)*t+d*sin(pi*t), z0+(z1-z0)*(1-cos(pi*t))/2, m)
        return s
    def curve(s, *c, m=0, n=40):
        """cubic bezier: r1,z1, r2,z2, r3,z3"""
        r0, z0 = s.end
        for i in range(1, n+1):
            t = i/n; u = 1-t; k = (u**3, 3*u*u*t, 3*u*t*t, t**3); s.line(k[0]*r0+k[1]*c[0]+k[2]*c[2]+k[3]*c[4], k[0]*z0+k[1]*c[1]+k[2]*c[3]+k[3]*c[5], m)
        return s
    def groove(s, h, d, m=1, bev=.0009):
        """an inlaid ring, h high and d deep, going straight up from here"""
        return s.to(-d, 0, 0, 0).to(0, h, m, 0).to(d, 0, 0, bev)
    def flat(s, seg=4):
        """polyline with the corners rounded -> points, slots"""
        P = [np.array(p, float) for p in s.p]; O, M = [P[0]], []
        for i in range(1, len(P)):
            b = s.b[i]; m = s.m[i-1]
            if b > 0 and i < len(P)-1:
                u, v = P[i-1]-P[i], P[i+1]-P[i]; lu, lv = np.linalg.norm(u), np.linalg.norm(v); k = min(b, lu*.45, lv*.45)
                if k > 1e-6:
                    a, c = P[i]+u/lu*k, P[i]+v/lv*k
                    for j in range(seg+1): t = j/seg; O.append((1-t)**2*a+2*t*(1-t)*P[i]+t*t*c); M.append(m)
                    continue
            if np.linalg.norm(P[i]-O[-1]) > 1e-7: O.append(P[i]); M.append(m)
        return np.array(O), np.array(M)

def _rdp(P, tol):
    if len(P) < 3: return P
    a, b = P[0], P[-1]; d = b-a; l = np.linalg.norm(d)
    e = np.abs(d[0]*(P[:, 1]-a[1])-d[1]*(P[:, 0]-a[0]))/l if l > 1e-9 else np.linalg.norm(P-a, axis=1); i = int(e.argmax())
    return P[[0, -1]] if e[i] < tol else np.concatenate([_rdp(P[:i+1], tol)[:-1], _rdp(P[i:], tol)])

def base(R, neck_r, neck_z):
    """the common foot of the whole set: plinth, inlaid line, big round, step with a second line, bead, sweep up into the stem"""
    p = Prof(0., 0.); k = R
    p.line(.955*k, 0.).line(1.*k, .035*k, bev=.010*k).line(1.*k, .175*k, bev=.012*k).line(.952*k, .205*k, bev=.006*k)
    p.line(.952*k, .222*k).line(.930*k, .222*k).line(.930*k, .252*k, 1).line(.952*k, .252*k).line(.952*k, .268*k, bev=.004*k)
    p.line(.915*k, .275*k); p.bulge(.525*k, .070*k, .845*k)
    p.line(.800*k, .528*k, bev=.004*k).line(.800*k, .560*k, bev=.004*k).line(.775*k, .562*k).line(.775*k, .585*k, 1).line(.800*k, .587*k, bev=.004*k).line(.795*k, .612*k, bev=.004*k)
    p.line(.735*k, .620*k); p.bulge(.700*k, .035*k, .715*k); z = .715*k; p.line(.690*k, z)
    p.curve(.690*k+(neck_r-.690*k)*.62, z+(neck_z-z)*.05, neck_r, z+(neck_z-z)*.42, neck_r, neck_z); return p
def collar(p, r_in, r_out, z=None):
    """the common double collar. Starts at the end of p (or at height z), ends at radius r_in on top"""
    r0, z0 = p.end; z = z0 if z is None else z; k = r_out
    if z > z0: p.line(r0, z)
    p.line(max(r0, k*.60), z, bev=.004*k); p.bulge(z+.075*k, .055*k, k*.64); p.line(.78*k, z+.088*k, bev=.006*k)
    p.curve(.90*k, z+.092*k, .985*k, z+.125*k, 1.*k, z+.165*k, n=16); p.line(.985*k, z+.200*k, bev=.008*k).line(.86*k, z+.212*k, bev=.004*k)
    p.line(.86*k, z+.226*k).line(.835*k, z+.226*k).line(.835*k, z+.258*k, 1).line(.86*k, z+.258*k).line(.86*k, z+.270*k, bev=.004*k)
    p.line(.76*k, z+.276*k); p.bulge(z+.355*k, .05*k, .72*k); p.line(max(r_in, .10*k), z+.372*k, bev=.004*k)
    if r_in < p.end[0]-1e-6: p.line(r_in, z+.38*k)
    return p

SEG = {0: 288, 1: 72, 2: 18}; TOL = {0: .00012, 1: .0008, 2: .0055}; STEP = {0: .0052, 1: .03, 2: 9.}
def lathe_data(p, lod, seg=None, step=None):
    P, M = p.flat(4 if lod == 0 else 2); n = seg or SEG[lod]; out, mo = [P[0]], []; i = 0
    if lod >= 2: M = M.copy();
    while i < len(M):                                   # simplify each run of one slot on its own, then cut long steps
        j = i
        while j < len(M) and M[j] == M[i]: j += 1
        Q = _rdp(P[i:j+1], TOL[lod])
        for a, b in zip(Q, Q[1:]):
            k = max(1, int(math.ceil(np.linalg.norm(b-a)/(step or STEP[lod])))) if b[1] > 1e-6 or lod else max(1, int(np.linalg.norm(b-a)/.03))
            for t in range(1, k+1): out.append(a+(b-a)*t/k); mo.append(M[i])
        i = j
    P = np.array(out); r = P[:, 0].copy(); lo = r[0] < 1e-6; hi = r[-1] < 1e-6; L = len(P); a = np.arange(n)/n*2*pi
    ring = np.arange(1 if lo else 0, L-1 if hi else L); V = np.stack([np.outer(r[ring], np.cos(a)), np.outer(r[ring], np.sin(a)), np.repeat(P[ring, 1:2], n, 1)], -1).reshape(-1, 3)
    i, j = np.meshgrid(np.arange(len(ring)-1), np.arange(n), indexing="ij"); q = i*n; F = np.stack([q+j, q+(j+1) % n, q+n+(j+1) % n, q+n+j], -1).reshape(-1, 4); s = ring[0]
    FM = np.repeat(np.array(mo)[s:s+len(ring)-1], n); T, TM = [], []; jj = np.arange(n)
    if lo: V = np.concatenate([V, [[0, 0, P[0, 1]]]]); T.append(np.stack([np.full(n, len(V)-1), (jj+1) % n, jj], -1)); TM.append(np.full(n, mo[0]))
    if hi: V = np.concatenate([V, [[0, 0, P[-1, 1]]]]); b = (len(ring)-1)*n; T.append(np.stack([np.full(n, len(V)-1), b+jj, b+(jj+1) % n], -1)); TM.append(np.full(n, mo[-1]))
    return V, F, (np.concatenate(T) if T else np.zeros((0, 3), int)), np.concatenate([FM]+TM).astype(np.int32)

def _vnoise(p, seed=0):
    p = np.asarray(p, float); i = np.floor(p).astype(np.int64); f = p-i; f = f*f*(3-2*f); r = 0.
    for dx in (0, 1):
        for dy in (0, 1):
            for dz in (0, 1):
                h = (i[..., 0]+dx)*374761393+(i[..., 1]+dy)*668265263+(i[..., 2]+dz)*2147483647+seed*1274126177; h = (h ^ (h >> 13))*1274126177; h = (h ^ (h >> 16)) & 0xFFFFFF
                r = r+(h/0xFFFFFF*2-1)*(f[..., 0] if dx else 1-f[..., 0])*(f[..., 1] if dy else 1-f[..., 1])*(f[..., 2] if dz else 1-f[..., 2])
    return r
def chip(V, edges, n=26, seed=1, size=(.006, .022)):
    """break small real chips out of round edges. edges = [(radius, z)], V Nx3 in piece units, changed in place"""
    g = np.random.default_rng(seed)
    for _ in range(n):
        r, z = edges[g.integers(len(edges))]; a = g.uniform(0, 2*pi); s = size[0]+(size[1]-size[0])*g.random()**2.2; e = np.array([cos(a), sin(a), 0.])
        nv = e*g.uniform(.5, 1.)+np.array([0, 0, g.uniform(-.2, 1.)])+g.normal(0, .25, 3); nv /= np.linalg.norm(nv); c = np.array([r*cos(a), r*sin(a), z])
        D = V-c; near = (D*D).sum(1) < (s*2.2)**2; q = D[near]; t2 = ((q-np.outer(q@nv, nv))**2).sum(1)/s**2; h = q@nv+s*.20+_vnoise(q/s*1.6, seed)*s*.07-t2*s*.34
        V[near] -= np.outer(np.maximum(h, 0)*.97, nv)
    return V

def mesh(name, V, faces, mats=(), mi=None, smooth=True, sharp=34.):
    """V Nx3, faces = list of Mx3 / Mx4 arrays"""
    fs = [np.asarray(a, np.int32) for a in faces if len(a)]; V = np.asarray(V, np.float32); me = bpy.data.meshes.new(name); me.vertices.add(len(V)); me.vertices.foreach_set("co", V.ravel())
    lo = np.concatenate([a.ravel() for a in fs]); tot = np.concatenate([np.full(len(a), a.shape[1], np.int32) for a in fs]); st = np.concatenate([[0], np.cumsum(tot)[:-1]]).astype(np.int32)
    me.loops.add(len(lo)); me.loops.foreach_set("vertex_index", lo); me.polygons.add(len(tot)); me.polygons.foreach_set("loop_start", st)
    for m in mats: me.materials.append(m)
    if mi is not None: me.polygons.foreach_set("material_index", np.asarray(mi, np.int32))
    me.update(calc_edges=True); me.validate()
    if smooth:
        me.shade_smooth()
        if sharp: me.set_sharp_from_angle(angle=math.radians(sharp))
    return me
def lathe(p, side, lod=0, name="piece", chips=True, seed=1, R=None):
    """turned mesh (not yet an object) with the army slots"""
    V, F, T, mi = lathe_data(p, lod)
    if chips and lod < 2:
        R = R or max(r for r, z in p.p[:6]); chip(V, [(R, .175*R), (R, .175*R), (R, .035*R), (.952*R, .26*R), (.80*R, .60*R)], 34 if lod == 0 else 10, seed, (.005, .024) if lod == 0 else (.012, .024))
    return mesh(name, V, [F, T], slots(side, lod), mi)
def obj(name, me, col=None): o = bpy.data.objects.new(name, me); (col or bpy.context.scene.collection).objects.link(o); return o
def join(meshes, name, side, lod=0, sharp=34.):
    """join meshes that use the army slot order. [(mesh, 4x4 matrix or None), ...] -> one mesh"""
    V, Q, T, NG, mq, mt = [], [], [], [], [], []; n = 0
    for it in meshes:
        me, M = it if isinstance(it, tuple) else (it, None); v = np.empty(len(me.vertices)*3, np.float32); me.vertices.foreach_get("co", v); v = v.reshape(-1, 3).astype(float)
        if M is not None: M = np.array(M); v = v@M[:3, :3].T+M[:3, 3]
        k = len(me.polygons); tot = np.empty(k, np.int32); st = np.empty(k, np.int32); mi = np.empty(k, np.int32); lv = np.empty(len(me.loops), np.int32)
        me.polygons.foreach_get("loop_total", tot); me.polygons.foreach_get("loop_start", st); me.polygons.foreach_get("material_index", mi); me.loops.foreach_get("vertex_index", lv)
        for c, A, B in ((4, Q, mq), (3, T, mt)): s = tot == c; A.append(lv[st[s][:, None]+np.arange(c)]+n); B.append(mi[s])
        for i in np.nonzero(tot > 4)[0]:
            f = lv[st[i]:st[i]+tot[i]]+n; T.append(np.stack([np.full(tot[i]-2, f[0]), f[1:-1], f[2:]], -1)); mt.append(np.full(tot[i]-2, mi[i]))
        V.append(v); n += len(v)
    return mesh(name, np.concatenate(V), [np.concatenate(Q) if Q else [], np.concatenate(T) if T else []], slots(side, lod), np.concatenate(mq+mt), sharp=sharp)
