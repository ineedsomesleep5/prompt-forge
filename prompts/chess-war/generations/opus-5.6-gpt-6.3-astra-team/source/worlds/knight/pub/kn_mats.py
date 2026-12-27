"""materials of the ice world. Everything goes through haze(): distant air in the colour of the dawn, no volumes"""
import bpy, numpy as np, army
from kn_const import *
N = army.N
AIR = 230.                      # distance after which 63 % is air
def sunvec(n):
    """direction to the sun, keyed"""
    c = n("ShaderNodeCombineXYZ", out=None)
    for f in list(range(505, 604, 3)):
        d = sun_dir(f)
        for i in range(3): c.inputs[i].default_value = float(d[i]); c.inputs[i].keyframe_insert("default_value", frame=f)
    return c.outputs[0]
def haze_group():
    g = bpy.data.node_groups.get("KN_haze")
    if g: return g
    g = bpy.data.node_groups.new("KN_haze", "ShaderNodeTree"); g.interface.new_socket("Shader", in_out="INPUT", socket_type="NodeSocketShader"); g.interface.new_socket("Shader", in_out="OUTPUT", socket_type="NodeSocketShader"); n = N(g)
    gi = n("NodeGroupInput", out=None); go = n("NodeGroupOutput", out=None); geo = n("ShaderNodeNewGeometry", out=None); inc = geo.outputs["Incoming"]; pos = geo.outputs["Position"]; lp = n("ShaderNodeLightPath", out=None).outputs["Is Camera Ray"]
    d = n("ShaderNodeCameraData", out=None).outputs["View Distance"]; z = n("ShaderNodeSeparateXYZ", pos, out=2)
    toward = n.m("MAXIMUM", n("ShaderNodeVectorMath", n.sc(inc, -1.), sunvec(n), operation="DOT_PRODUCT", out=None).outputs[1], 0.)
    c = n.mix(n.m("POWER", toward, 3.), (.15, .20, .42), (.80, .40, .33)); c = n.mix(n.m("POWER", toward, 28.), c, (1.9, .98, .60))
    low = n.mr(z, 26., -12., .55, 1.35); f = n.m("SUBTRACT", 1., n.m("EXPONENT", n.mul(n.m("DIVIDE", n.mx(n.sub(d, 14.), 0.), -AIR), low))); f = n.mul(f, lp, .93)
    mx = n("ShaderNodeMixShader", f, out=None); g.links.new(gi.outputs[0], mx.inputs[1]); g.links.new(n("ShaderNodeEmission", c, 1.), mx.inputs[2]); g.links.new(mx.outputs[0], go.inputs[0]); return g
def finish(m, n, surf, haze=True):
    if haze: h = n.t.nodes.new("ShaderNodeGroup"); h.node_tree = haze_group(); n.t.links.new(surf, h.inputs[0]); surf = h.outputs[0]
    o = n("ShaderNodeOutputMaterial", out=None); n.t.links.new(surf, o.inputs[0]); m.cycles.emission_sampling = "NONE"; return m
def begin(name):
    m = bpy.data.materials.get(name)
    if m: return m, None
    m = bpy.data.materials.new(name); m.use_nodes = True; m.node_tree.nodes.clear(); return m, N(m.node_tree)
def hazed(m0, name):
    """an army material seen through the air of this land"""
    m = bpy.data.materials.get(name)
    if m: return m
    m = m0.copy(); m.name = name; n = N(m.node_tree); o = [x for x in m.node_tree.nodes if x.type == "OUTPUT_MATERIAL"][0]; s = o.inputs[0].links[0].from_socket; h = m.node_tree.nodes.new("ShaderNodeGroup"); h.node_tree = haze_group(); m.node_tree.links.new(s, h.inputs[0]); m.node_tree.links.new(h.outputs[0], o.inputs[0]); m.cycles.emission_sampling = "NONE"; return m
def world(s):
    w = bpy.data.worlds.new("KN_sky"); s.world = w; w.use_nodes = True; w.node_tree.nodes.clear(); n = N(w.node_tree); d = n("ShaderNodeTexCoord", out=0); z = n("ShaderNodeSeparateXYZ", d, out=2)
    dt = n("ShaderNodeVectorMath", d, sunvec(n), operation="DOT_PRODUCT", out=None).outputs[1]; t = n.mx(dt, 0.)
    c = n("ShaderNodeValToRGB", n.mr(z, -.05, .75, 0., 1., "LINEAR"), out=None); e = c.color_ramp; cs = [(0., (.50, .30, .38)), (.09, (.88, .46, .40)), (.22, (.62, .37, .52)), (.46, (.20, .25, .55)), (1., (.055, .12, .36))]
    while len(e.elements) < len(cs): e.elements.new(.5)
    for i, (p, k) in enumerate(cs): e.elements[i].position = p; e.elements[i].color = (*k, 1)
    sky = c.outputs[0]; sky = n.mix(n.mul(n.m("POWER", t, 5.), .62), sky, (1.25, .58, .36)); sky = n.mix(n.mul(n.m("POWER", t, 60.), .85), sky, (3.0, 1.55, .80))
    # streaks of high cloud
    P = n.v("MULTIPLY", d, (1.6, 1.6, 9.)); st = n.mul(n.mr(n.noise(P, 1.7, 7., .62, .6), .46, .70), n.mr(z, .02, .14), n.mr(z, .95, .45)); st = n.mul(st, n.add(.55, n.mr(n.noise(n.v("MULTIPLY", d, (1.1, 1.1, 3.)), 1.3, 3.), .35, .65))); sky = n.mix(n.mul(st, .80), sky, n.mix(n.m("POWER", t, 4.), (.52, .34, .48), (2.1, 1.0, .62)))
    disc = n.mr(dt, float(np.cos(np.radians(4.15))), float(np.cos(np.radians(3.95)))); sky = n.mix(disc, sky, (9.5, 5.2, 3.5))
    bg = n("ShaderNodeBackground", sky, 1.); g_ = bg.node.inputs[1]
    for f, k in ((586, 1.), (599, .60), (642, .60), (656, 1.)): g_.default_value = k; g_.keyframe_insert("default_value", frame=f)          # the white leap stands against a deeper sky
    o = n("ShaderNodeOutputWorld", out=None); w.node_tree.links.new(bg, o.inputs[0]); w.cycles.sampling_method = "MANUAL"; w.cycles.sample_map_resolution = 512; return w
def flat(name, col, rough=.6, **k):
    m, n = begin(name)
    return m if n is None else finish(m, n, n("ShaderNodeBsdfPrincipled", Base_Color=(*col, 1), Roughness=rough, **k))
def snow(name="KN_snow", rock=True, scale=1.):
    m, n = begin(name)
    if n is None: return m
    P = n("ShaderNodeNewGeometry", out=None); pos = n.sc(P.outputs["Position"], scale); nz = n("ShaderNodeSeparateXYZ", P.outputs["Normal"], out=2)
    a = n.noise(pos, .55, 5., .6); g = n.noise(pos, 9., 4., .6); w1 = n.noise(n.v("MULTIPLY", pos, (.50, 1.9, 1.0)), 1.0, 4., .50, .5); w1 = n.m("ABSOLUTE", n.sub(w1, .5)); w2 = n.noise(n.v("MULTIPLY", pos, (.9, 3.4, 1.2)), 2.6, 3., .5, .3); col = n.mix(n.mr(a, .35, .7), (.88, .89, .92), (.74, .80, .89)); h = n.add(n.mul(a, .6), n.mul(g, .07), n.mul(w1, -1.5), n.mul(w2, .16), n.mul(n.noise(pos, 46., 2., .6), .016)); rough = .5
    if rock:
        sl = n.add(nz, n.mul(n.sub(a, .5), .55)); rk = n.mr(sl, .62, .50); r = n.noise(n.v("MULTIPLY", pos, (1., 1., 2.4)), 1.3, 8., .66); rc = n.mix(n.mr(r, .3, .72), (.035, .032, .042), (.19, .165, .175)); col = n.mix(rk, col, rc); h = n.add(h, n.mul(rk, r, 1.1)); rough = n.mix(rk, .55, .62)
    s = n("ShaderNodeBsdfPrincipled", Base_Color=col, Roughness=rough, Normal=n.bump(h, .7, .25/scale))
    if rock:                                                                         # ice crystals that flash against the sun
        v = n("ShaderNodeTexVoronoi", pos, Scale=52., out=None); t, fc = sunside(n); hit = n.mul(n.m("LESS_THAN", v.outputs["Distance"], .15), n.m("GREATER_THAN", n("ShaderNodeSeparateXYZ", v.outputs["Color"]), .93)); far = n.mr(n("ShaderNodeCameraData", out=None).outputs["View Distance"], 9., 3.); s = n("ShaderNodeAddShader", s, n("ShaderNodeEmission", (1., .86, .72), n.mul(hit, far, n.add(n.mul(t, 6.), .4), n.sub(1., rk))))
    return finish(m, n, s)

# ------------------------------------------------------------------ snow in the air, ice, water, firs
def sunside(n):
    """-> (how much we look towards the sun 0..1, facing 0 centre .. 1 rim)"""
    geo = n("ShaderNodeNewGeometry", out=None); return n.mx(n("ShaderNodeVectorMath", n.sc(geo.outputs["Incoming"], -1.), sunvec(n), operation="DOT_PRODUCT", out=None).outputs[1], 0.), n("ShaderNodeLayerWeight", .5, out=None).outputs["Facing"]
def powder(name="KN_powder", kind="puff"):
    """boiling snow: rough, billowing, with an edge that frays into powder and glows when the sun is behind it"""
    m, n = begin(name)
    if n is None: return m
    if kind == "horse": P = n("ShaderNodeAttribute", attribute_type="GEOMETRY", attribute_name="rest", out=1); f1, f2 = 26., 95.; dist = .05
    else: P = n("ShaderNodeTexCoord", out=3); f1, f2 = 3.4, 15.; dist = .16
    a = n.noise(P, f1, 5. if kind == "horse" else 7., .62); b = n.noise(P, f2, 2. if kind == "horse" else 3., .6); h = n.add(n.mul(a, 1.), n.mul(b, .28)); t, fc = sunside(n); col = n.mix(n.mr(a, .35, .68), (.84, .87, .93), (.96, .955, .95))
    s = n("ShaderNodeBsdfPrincipled", Base_Color=col, Roughness=.75, Normal=n.bump(h, .85, dist), Specular_IOR_Level=.25)
    if kind == "horse": rim = n.mul(n.m("POWER", fc, 3.5), n.m("POWER", t, 2.), .55); s = n("ShaderNodeAddShader", s, n("ShaderNodeEmission", (1., .66, .42), rim))       # packed snow, opaque: only the outline lets the sun through
    if kind == "horse":
        fade = n("ShaderNodeAttribute", attribute_type="GEOMETRY", attribute_name="fade", out=2); dis = n("ShaderNodeAttribute", attribute_type="INSTANCER", attribute_name="dis", out=2); th = n.add(n.mul(fade, .74), n.mul(dis, 1.15), n.mul(n.m("POWER", fc, 4.), .42)); al = n.mr(n.sub(n.add(n.mul(n.noise(P, 17., 4., .7), .75), n.mul(n.noise(P, 120., 1., .6), .25)), n.add(n.mul(th, .62), .16)), -.02, .03)
    else: age = n("ShaderNodeAttribute", attribute_type="INSTANCER", attribute_name="age", out=2); al = n.mul(n.mr(n.add(fc, n.mul(n.sub(b, .5), 1.1), n.mul(n.sub(a, .5), .9)), .90, .50), n.mr(n.sub(n.add(n.mul(a, .72), n.mul(b, .28)), n.mr(age, .30, 1., .18, .74, "LINEAR")), -.03, .05))
    mx = n("ShaderNodeMixShader", al, n("ShaderNodeBsdfTransparent"), s); return finish(m, n, mx)
def glint(name="KN_glint", col=(.95, .93, .95), e=.9):
    """powder grains: white dots that light up against the sun"""
    m, n = begin(name)
    if n is None: return m
    t, fc = sunside(n); return finish(m, n, n("ShaderNodeAddShader", n("ShaderNodeBsdfDiffuse", (*col, 1)), n("ShaderNodeEmission", (1., .60, .42), n.add(n.mul(n.m("POWER", t, 4.), e*1.9), .05))))
def icy(name, dark, force=None):
    """thick lake ice. dark: clear black ice with white cracks inside; else: snow-white. broken sides are blue-green and carry light"""
    m, n = begin(name)
    if n is None: return m
    tc = n("ShaderNodeTexCoord", out=3); P = n("ShaderNodeNewGeometry", out=None); pos = P.outputs["Position"]; nz = n("ShaderNodeSeparateXYZ", n("ShaderNodeTexCoord", out=1), out=2); ob = n("ShaderNodeObjectInfo", out=None).outputs["Random"]; q = n.v("ADD", tc, n("ShaderNodeCombineXYZ", n.mul(ob, 37.), n.mul(ob, 91.), 0.))
    zz = n("ShaderNodeSeparateXYZ", tc, out=2); top = (n.mul(n.mr(nz, .55, .85), n.mx(n.mr(zz, -.16, -.08), n.m("LESS_THAN", zz, -3.))) if name.startswith("KN_ice") else n.mr(nz, .55, .85)) if force is None else n.add(force, 0.); a = n.noise(q, .9, 5., .6); fine = n.noise(q, 9., 5., .65)
    if dark:
        w = n.v("ADD", q, n.sc(n.noise(q, 1.1, 4., .6, col=True), .9)); cr = [n.mr(n.vor(w, k, "DISTANCE_TO_EDGE"), wd, 0.) for k, wd in ((.55, .010), (1.6, .012), (4.2, .016))]; deep = n.vor(n.v("ADD", w, (3., 7., 0.)), 7., out=0); bub = n.mul(n.mr(deep, .13, .07), n.mr(n.noise(q, .8), .52, .62))
        c = n.mix(n.mr(a, .35, .7), (.004, .009, .017), (.010, .030, .046)); c = n.mix(n.mul(n.add(n.mul(cr[0], .8), n.mul(cr[1], .5), n.mul(cr[2], .22), n.mul(bub, .5)), .9), c, (.42, .60, .70)); ro = n.mix(n.mr(fine, .5, .72), .045, .20); h = n.add(n.mul(a, .8), n.mul(fine, .05), n.mul(cr[0], -.25))
    else:                                                                            # frosted ice: wind-packed snow lies on it, bare scratched ice shows between
        lay = n.mr(n.add(n.noise(n.v("MULTIPLY", q, (1., 1.7, 1.)), 1.25, 5., .58, .5), n.mul(n.sub(fine, .5), .22)), .43, .53); w = n.v("ADD", q, n.sc(n.noise(q, 2.1, 3., .6, col=True), .35)); cr = n.mr(n.vor(w, 1.5, "DISTANCE_TO_EDGE"), .020, 0.); scr = n.mr(n.m("ABSOLUTE", n.sub(n.noise(n.v("MULTIPLY", q, (.6, 9., 1.)), 2.2, 3., .5), .5)), .012, 0.)
        ice = n.mix(n.mr(a, .35, .65), (.30, .48, .58), (.52, .68, .76)); ice = n.mix(n.add(n.mul(cr, .8), n.mul(scr, .35)), ice, (.90, .95, .98)); c = n.mix(lay, ice, n.mix(n.mr(fine, .3, .75), (.92, .94, .97), (.80, .87, .94))); ro = n.mix(lay, n.mix(fine, .10, .38), .55); h = n.add(n.mul(lay, .9), n.mul(fine, n.add(.06, n.mul(lay, .26))), n.mul(cr, -.25), n.mul(a, .3))
    fr = n.noise(n.v("MULTIPLY", q, (1., 1., 2.2)), 3.2, 6., .65); sd = n.mix(n.mr(zz, -1.1, 0.), (.010, .055, .090), (.12, .34, .46) if not dark else (.030, .12, .18)); sd = n.mix(n.mul(n.mr(fr, .5, .7), .5), sd, (.55, .82, .90)); c = n.mix(top, sd, c); ro = n.mix(top, .16, ro)
    s = n("ShaderNodeBsdfPrincipled", Base_Color=c, Roughness=ro, Normal=n.bump(n.add(h, n.mul(n.sub(1., top), fr, 1.6)), .55, .09), IOR=1.31, Specular_IOR_Level=.6)
    em = n("ShaderNodeEmission", (.05, .34, .50), n.mul(n.sub(1., top), n.mr(zz, .1, -1.1), .16)); return finish(m, n, n("ShaderNodeAddShader", s, em))
def chip(name="KN_chip"):
    """thin broken lake ice: light runs through it, bright against the sun, white scratches on the breaks"""
    m, n = begin(name)
    if n is None: return m
    q = n("ShaderNodeTexCoord", out=3); fr = n.noise(q, 3.4, 5., .65); c = n.mix(n.mr(fr, .42, .66), (.50, .70, .77), (.93, .96, .97)); t, fc = sunside(n)
    s = n("ShaderNodeBsdfPrincipled", Base_Color=c, Roughness=.14, Normal=n.bump(fr, .5, .08), IOR=1.31, Specular_IOR_Level=.7); s = n("ShaderNodeMixShader", .45, s, n("ShaderNodeBsdfTranslucent", (.66, .84, .90, 1)))
    return finish(m, n, n("ShaderNodeAddShader", s, n("ShaderNodeEmission", n.mix(n.mul(fc, fc), (.20, .36, .42), (1., .76, .58)), n.mul(n.add(n.m("POWER", t, 2.), .15), n.mr(fr, .40, .70, .05, .42)))))
def needles():
    m, n = begin("KN_needles")
    if n is None: return m
    p = n("ShaderNodeNewGeometry", out=None).outputs["Position"]; return finish(m, n, n("ShaderNodeBsdfPrincipled", Base_Color=n.mix(n.noise(p, 3., 3.), (.016, .042, .038), (.045, .082, .058)), Roughness=.6))
def splash():
    m, n = begin("KN_splash")
    if n is None: return m
    p = n("ShaderNodeNewGeometry", out=None).outputs["Position"]; t, fc = sunside(n); foam = n.mr(n.noise(p, 2.6, 7., .68), .52, .66); g = n("ShaderNodeBsdfPrincipled", Base_Color=(.62, .90, .95, 1), Roughness=.03, IOR=1.31, Transmission_Weight=1., Normal=n.bump(n.noise(p, 2.3, 4., .6), .5, .22)); w = n("ShaderNodeBsdfPrincipled", Base_Color=(.93, .95, .98, 1), Roughness=.45)
    s = n("ShaderNodeMixShader", n.mul(foam, .75), g, w); return finish(m, n, n("ShaderNodeAddShader", s, n("ShaderNodeEmission", (1., .55, .38), n.mul(n.m("POWER", t, 3.), n.m("POWER", fc, 2.), 1.1))))
def _unused_shine(name, col, keys):
    """light source with a keyed strength"""
    m, n = begin(name)
    if n is None: return m
    v = n("ShaderNodeValue", out=None); 
    for f, k in keys: v.outputs[0].default_value = k; v.outputs[0].keyframe_insert("default_value", frame=f)
    g = n("ShaderNodeTexGradient", n("ShaderNodeTexCoord", out=3), gradient_type="SPHERICAL", out=1); no = n.noise(n("ShaderNodeTexCoord", out=3), 5., 5., .65); e = n("ShaderNodeEmission", col, n.mul(v.outputs[0], n.m("POWER", g, 1.4), n.mr(no, .30, .72, .15, 1.6))); m = finish(m, n, e, haze=False); return m

def cards(name="KN_cards", sun=(2.5, 1.30, .72), amb=(.17, .235, .46), dens=1., gain=1.25):
    """powder: a card with a real volumetric puff (atlas by PAWN: 4 shapes x 16 ages, lit from six sides), relit by our sun. Instancer attributes age, seed, sh (1 = up in the light, 0 = deep in the shadow)"""
    import os; m, n = begin(name)
    if n is None: return m
    H = os.path.dirname(os.path.abspath(__file__)); at = lambda q: n("ShaderNodeAttribute", attribute_type="INSTANCER", attribute_name=q, out=2); age, seed, sh = n.m("MINIMUM", n.mx(at("age"), 0.), 1.), at("seed"), at("sh"); uv = n("ShaderNodeSeparateXYZ", n("ShaderNodeUVMap"), out=None).outputs
    var = n.m("FLOOR", n.mul(seed, 3.9999)); a0 = at("a0"); fr = n.mul(n.add(a0, n.mul(age, n.sub(1., a0))), 14.999); f0 = n.m("FLOOR", fr); w = n.sub(fr, f0)
    def tex(k):
        im = bpy.data.images.get("puff_%d.exr" % k) or bpy.data.images.load(os.path.join(H, "tex", "puff_%d.exr" % k)); im.colorspace_settings.name = "Non-Color"; im.alpha_mode = "CHANNEL_PACKED"; r = []
        if not im.packed_file: im.pack()
        for d in (0., 1.):
            i = n.add(n.mul(var, 16.), f0, d); row = n.m("FLOOR", n.m("DIVIDE", i, 8.)); cl = n.sub(i, n.mul(row, 8.)); e = n("ShaderNodeTexImage", n("ShaderNodeCombineXYZ", n.m("DIVIDE", n.add(cl, uv[0]), 8.), n.m("DIVIDE", n.add(row, uv[1]), 8.), 0.), interpolation="Cubic", extension="EXTEND", out=None); e.image = im; r.append(e)
        return n.mix(w, r[0].outputs[0], r[1].outputs[0]), n("ShaderNodeMix", w, r[0].outputs[1], r[1].outputs[1], data_type="FLOAT")
    A, al = tex(0); C, _ = tex(1); inv = n.m("DIVIDE", 1., n.mx(al, .04)); A, C = n.sc(A, inv), n.sc(C, inv); L = n("ShaderNodeVectorTransform", sunvec(n), vector_type="VECTOR", convert_from="WORLD", convert_to="OBJECT"); L = n.v("NORMALIZE", L)
    dot = lambda a, b: n("ShaderNodeVectorMath", a, b, operation="DOT_PRODUCT", out=None).outputs[1]
    li = n.add(dot(A, n.v("MAXIMUM", L, (0., 0., 0.))), dot(C, n.v("MAXIMUM", n.sc(L, -1.), (0., 0., 0.)))); U = n.v("NORMALIZE", n("ShaderNodeVectorTransform", (0., 0., 1.), vector_type="VECTOR", convert_from="WORLD", convert_to="OBJECT")); li = n.m("DIVIDE", n.mul(li, 1.7), n.add(1., n.mul(li, 1.9))); sky = n.add(.30, dot(A, n.v("MAXIMUM", U, (0., 0., 0.))), dot(C, n.v("MAXIMUM", n.sc(U, -1.), (0., 0., 0.))), n.mul(n("ShaderNodeSeparateXYZ", A, out=2), .35))
    a = n.mul(n.m("POWER", al, 1.25), n.mr(age, 0., .06), n.m("POWER", n.sub(1., age), .8), dens); c = n.v("ADD", n.sc(n.v("ADD", sun, (0., 0., 0.)), n.mul(li, gain, n.mr(sh, 0., 1., .16, 1., "LINEAR"))), n.sc(n.v("ADD", amb, (0., 0., 0.)), n.mul(sky, n.mr(sh, 0., 1., .55, 1.25, "LINEAR"))))
    return finish(m, n, n("ShaderNodeMixShader", n.m("MINIMUM", a, 1.), n("ShaderNodeBsdfTransparent"), n("ShaderNodeEmission", c, 1.)))
def cliff():
    """black rock, frozen waterfalls, snow on the ledges"""
    m, n = begin("KN_cliffrock")
    if n is None: return m
    G = n("ShaderNodeNewGeometry", out=None); p = G.outputs["Position"]; nz = n("ShaderNodeSeparateXYZ", G.outputs["Normal"], out=2); r = n.noise(n.v("MULTIPLY", p, (1., 1., 2.8)), 1.1, 9., .68); st = n.noise(n.v("MULTIPLY", p, (.8, .8, .07)), 1.0, 7., .62, .3); fl = n.noise(n.v("MULTIPLY", p, (3., 3., .22)), 1.2, 5., .6)
    ice = n.mr(n.add(st, n.mul(n.sub(fl, .5), .35)), .535, .575); sn = n.mr(n.add(nz, n.mul(n.sub(r, .5), .7)), .30, .42); c = n.mix(n.mr(r, .3, .72), (.010, .011, .017), (.085, .078, .092)); c = n.mix(ice, c, n.mix(fl, (.16, .36, .50), (.62, .78, .88))); c = n.mix(sn, c, (.88, .89, .92)); ro = n.mix(sn, n.mix(ice, .55, .12), .6)
    return finish(m, n, n("ShaderNodeBsdfPrincipled", Base_Color=c, Roughness=ro, Normal=n.bump(n.add(n.mul(r, 1.1), n.mul(ice, .5), n.mul(ice, fl, 1.4)), .8, .30)))

def threads():
    """threads of marble: silk white, a few of gold"""
    m, n = begin("KN_threads")
    if n is None: return m
    r = n("ShaderNodeHairInfo", out=None); q = r.outputs["Random"]; u = r.outputs["Intercept"]; gold = n.m("GREATER_THAN", q, .93); c = n.mix(n.mr(q, 0., .9), (.78, .76, .75), (.93, .92, .90)); c = n.mix(gold, n.mix(n.mr(u, .2, 1.), c, (.96, .95, .94)), (1., .66, .22))
    return finish(m, n, n("ShaderNodeBsdfPrincipled", Base_Color=c, Roughness=n.mix(gold, .30, .18), Metallic=gold, Specular_IOR_Level=.6), haze=False)
