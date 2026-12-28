"""LILIES materials. Uses the small node language of shared/gate.py (E, put, node, out, vec, vm, xyz)."""
import bpy, math, os
import ll_time as T
from gate import E, put, node, out, vec, vm, xyz, set_interp
HERE = os.path.dirname(os.path.abspath(__file__))
def tex_dir():
    for d in (os.path.join(HERE, "tex"), os.path.join(os.path.dirname(HERE), "tex")):
        if os.path.isdir(d): return d
def M(name):
    m = bpy.data.materials.new("LL_"+name)                                              # never remove an older one: meshes may use it
    if m.node_tree is None: m.use_nodes = True
    m.node_tree.nodes.clear(); return m, m.node_tree
def attr(nt, n, inst=False, o="Vector"): a = node(nt, "ShaderNodeAttribute", attribute_name=n); a.attribute_type = "INSTANCER" if inst else "GEOMETRY"; return out(a, o)
def noise(nt, v, scale=1., det=3., rough=.55, o=0, dist=0.): return out(node(nt, "ShaderNodeTexNoise", {"Vector": v, "Scale": scale, "Detail": det, "Roughness": rough, "Distortion": dist}), o)
def col(nt, c): return c if isinstance(c, E) else tuple(c)+((1.,) if len(c) == 3 else ())
def mix(nt, k, a, b, mode="MIX"): n = node(nt, "ShaderNodeMix", {0: k, 6: col(nt, a), 7: col(nt, b)}, data_type="RGBA", blend_type=mode); return out(n, 2)
def ramp(nt, k, stops):
    """smooth colour ramp from [(pos, colour), ...]"""
    r = node(nt, "ShaderNodeValToRGB", {0: k}); e = r.color_ramp; e.interpolation = "EASE"
    while len(e.elements) < len(stops): e.elements.new(.5)
    for el, (p, c) in zip(e.elements, stops): el.position = p; el.color = (*c[:3], 1)
    return out(r)
def bsdf(nt, c, rough=.5, spec=.5, bump=None, **k):
    d = {"Base Color": col(nt, c), "Roughness": rough, "Specular IOR Level": spec}
    if bump is not None: d["Normal"] = bump
    for a, b in k.items(): d[a.replace("_", " ")] = b
    return out(node(nt, "ShaderNodeBsdfPrincipled", d))
def bump(nt, h, dist=.01, strength=1., normal=None):
    d = {"Height": h, "Distance": dist, "Strength": strength}
    if normal is not None: d["Normal"] = normal
    return out(node(nt, "ShaderNodeBump", d))
def smix(nt, k, a, b): return out(node(nt, "ShaderNodeMixShader", {0: k, 1: a, 2: b}))
def transl(nt, c, n=None): return out(node(nt, "ShaderNodeBsdfTranslucent", {"Color": col(nt, c), **({"Normal": n} if n is not None else {})}))
def emit(nt, c, s=1.): return out(node(nt, "ShaderNodeEmission", {0: col(nt, c), 1: s}))
def path(nt, o): return out(node(nt, "ShaderNodeLightPath"), o)
def pos(nt): return out(node(nt, "ShaderNodeNewGeometry"), "Position")
def opos(nt): return out(node(nt, "ShaderNodeTexCoord"), "Object")
def frame_value(nt, name, fn, f0, f1, step=1):
    """a value node that follows fn(frame), keyed every `step` frames"""
    n = nt.nodes.new("ShaderNodeValue"); n.name = n.label = name; so = n.outputs[0]; last = None
    for f in range(f0, f1+1, step): so.default_value = fn(f); so.keyframe_insert("default_value", frame=f)
    set_interp(nt, "LINEAR", 'nodes["%s"]' % name); return E(nt, so)
def matte(nt, c): return out(node(nt, "ShaderNodeBsdfDiffuse", {"Color": col(nt, c)}))
def cheap(nt, s, c, tr=0.):
    """rays that already bounced softly once see a plain version of the material (same mean colour, no veins, no bumps): Cycles skips the nodes of the full one"""
    return smix(nt, path(nt, "Is Diffuse Ray"), s, smix(nt, tr, matte(nt, c), transl(nt, c)) if tr else matte(nt, c))
def finish(nt, sh, haze=0., keep=0.):
    """output, with morning haze by distance (camera rays only)"""
    if haze:
        cd = out(node(nt, "ShaderNodeCameraData"), "View Distance"); k = (1-((cd-18).max(0)/-haze).exp())*path(nt, "Is Camera Ray")*fogk(nt).max(keep); sh = smix(nt, k, sh, emit(nt, hazecol(nt), frame_value(nt, "dimk", lambda f: 1-.48*T.sm(f, 1076, 1096), 1070, 1098, 2)))
    o = node(nt, "ShaderNodeOutputMaterial"); nt.links.new(sh.s, o.inputs[0])
def fogk(nt): return frame_value(nt, "fog", lambda f: .80-.35*T.sm(f, 1036, 1056)-.20*T.sm(f, 1072, 1096), 1036, 1100, 2)
SUN_B = (.72, .62, .50)                                                             # towards the sun of the dream, behind the flower
def hazecol(nt):
    i = out(node(nt, "ShaderNodeNewGeometry"), "Incoming"); l = math.sqrt(sum(a*a for a in SUN_B)); d = vm(nt, "DOT_PRODUCT", i, tuple(-a/l for a in SUN_B), o=1); k = frame_value(nt, "dusk", lambda f: T.sm(f, 1074, 1092), 1070, 1096, 2); return mix(nt, d.step(-.1, 1.), (.20, .25, .46), mix(nt, k, (1.05, .56, .34), (.98, .50, .50)))

# ------------------------------------------------------------------ the hours of the day, by distance from the giant flower
#        water mirrors this      the light of this hour        water body
HOUR = {"dawn":   ((.85, .20, .38), (1.60, .62, .62), (.20, .045, .095), (2.0, 1.05, .85), (.15, .07, .27)),
        "noon":   ((.05, .48, .66), (2.60, 2.50, 2.25), (.004, .13, .155), (1.7, 1.9, 1.9), (.003, .10, .25)),
        "sunset": ((1.45, .20, .02), (2.60, .70, .07), (.30, .085, .008), (3.6, 1.35, .22), (.30, .028, .095)),
        "moon":   ((.010, .035, .20), (.07, .19, .78), (.010, .025, .11), (.24, .42, .95), (.002, .007, .045)),
        "autumn": ((.75, .30, .02), (1.90, 1.10, .28), (.20, .085, .008), (2.3, 1.30, .28), (.095, .040, .010)),
        "snow":   ((.72, .84, .98), (.98, 1.14, 1.34), (.30, .40, .46), (1., 1.05, 1.1), (.25, .36, .52)),
        "base":   ((1.00, .86, .72), (1.55, 1.24, .92), (.012, .045, .030), (1.2, 1., .8), (.06, .10, .22))}
R_BASE = 52.
def _ringfn(k): return (lambda f: T.ring_r(k, f)) if k < 6 else (lambda f: 0. if f <= T.F_TOUCH+25 else T.RF*.82+(R_BASE-T.RF*.82)*(1-math.exp(-(f-T.F_TOUCH-25)/T.TAU_R)))
def hours_group():
    """r -> Mirror, Light, Body, Snow, Autumn, Night, Crest"""
    g = bpy.data.node_groups.get("LL_hours")
    if g: return g
    g = bpy.data.node_groups.new("LL_hours", "ShaderNodeTree"); g.interface.new_socket("r", in_out="INPUT", socket_type="NodeSocketFloat"); g.interface.new_socket("soft", in_out="INPUT", socket_type="NodeSocketFloat").default_value = .8
    for n in ("Mirror", "Light", "Body", "Cloud", "Zen"): g.interface.new_socket(n, in_out="OUTPUT", socket_type="NodeSocketColor")
    for n in ("Snow", "Autumn", "Night", "Crest", "Own"): g.interface.new_socket(n, in_out="OUTPUT", socket_type="NodeSocketFloat")
    gi, go = node(g, "NodeGroupInput"), node(g, "NodeGroupOutput"); r = E(g, gi.outputs[0]); so = E(g, gi.outputs[1]); C = [HOUR["base"][i] for i in range(5)]; W = {"snow": 0., "autumn": 0., "moon": 0., "own": 0.}; crest = None
    for k, h in enumerate(T.HOURS+["base"]):
        R = frame_value(g, "R%d" % k, _ringfn(k), T.F_TOUCH-1, T.X_OUT+2, 1); n = node(g, "ShaderNodeMapRange", {0: r, 1: R-so, 2: R+so, 3: 1., 4: 0.}, interpolation_type="SMOOTHSTEP"); m = out(n)*R.gt(.01)
        C = [mix(g, m, c, HOUR[h][i]) for i, c in enumerate(C)]
        for w in W: on = 1. if w == h or w == "own" and h != "base" else 0.; W[w] = W[w]+((W[w]*-1)+on)*m if isinstance(W[w], E) else m*on
        q = ((r-R+.8)/(so*2.8)); q = (q*q*-1).exp()*R.gt(.01); crest = q if crest is None else crest.max(q)
    for i, v in enumerate(C+[W["snow"], W["autumn"], W["moon"], crest, W["own"]]): put(g, v, go.inputs[i])
    return g
def wob(nt, x, y):
    """rings of water are never perfect circles: the same bend for colour, light, wave, leaves and flowers (x, y from the giant flower)"""
    return (noise(nt, vec(nt, x*.021, y*.021, 1.7), 1., 2., .5)-.5)*15.
def hours(nt, r=None, soft=.8):
    if r is None: p_ = pos(nt); p = xyz(nt, p_); x, y = p[0]-float(T.FL[0]), p[1]-float(T.FL[1]); r = (x*x+y*y).sqrt()+wob(nt, x, y)+(noise(nt, p_, .15, 4., .62)-.5)*9.
    n = node(nt, "ShaderNodeGroup"); n.node_tree = hours_group(); put(nt, r, n.inputs[0]); n.inputs[1].default_value = soft; return {k: out(n, k) for k in ("Mirror", "Light", "Body", "Cloud", "Zen", "Snow", "Autumn", "Night", "Crest", "Own")}
def sun_lamp_nodes(lamp):
    """the sun of the dream: a lamp far away whose light has the colour of the hour in which it lands"""
    lamp.use_nodes = True; nt = lamp.node_tree; nt.nodes.clear(); i = xyz(nt, out(node(nt, "ShaderNodeNewGeometry"), "Incoming")); p = xyz(nt, pos(nt)); k = p[2]/(i[2]*-1).max(.001); x = p[0]+i[0]*k-float(T.FL[0]); y = p[1]+i[1]*k-float(T.FL[1]); h = hours(nt, (x*x+y*y).sqrt()+wob(nt, x, y), 1.5)
    rr = (x*x+y*y).sqrt(); e = emit(nt, mix(nt, rr.step(40., 50.)*.72+.28, HOUR["base"][1], h["Light"]), 1.); o = node(nt, "ShaderNodeOutputLight"); nt.links.new(e.s, o.inputs[0])

# ------------------------------------------------------------------ plants
def petal(giant=False, tint=None, name=None, haze=True):
    """tint: fixed colour (escape pieces); without it the colour comes from the instance"""
    m, nt = M(name or ("petal_giant" if giant else "petal")); uv = xyz(nt, out(node(nt, "ShaderNodeUVMap", uv_map="UVMap"))); u, v = uv[0], uv[1]*2-1; tb = xyz(nt, attr(nt, "tb")); sepal = 0.
    if giant: tip, mid, base = (.98, .60, .68), (.93, .23, .40), (.96, .52, .34)
    else: tint = attr(nt, "col", True, "Color") if tint is None else (*tint[:3], 1.); tip = tint; mid = mix(nt, .45, tint, (.95, .93, .88)); base = (.95, .90, .62)
    nz = noise(nt, vec(nt, u*3, v*9, tb[0]*31), 1., 4.); c = mix(nt, (u+(nz-.5)*.35).step(.05, .42), base, mid); c = mix(nt, (u+(nz-.5)*.30+tb[1]*-.25).step(.42, 1.0), c, tip)
    n1 = 15. if giant else 9.; w = v*(1+tb[0]*.35)+(noise(nt, vec(nt, u*2.3, v*2.4+tb[0]*9), 1., 3.)-.5)*.24; ln = lambda n, th: ((w*n)._m("FRACT")-.5).abs().step(th, 0.)                                           # veins run along the petal
    v1 = ln(n1, .13); v2 = ln(n1*4.01, .22); c = mix(nt, (v1*(.13 if giant else .20)+v2*(.17 if giant else .13))*(noise(nt, vec(nt, u*4, v*5, tb[0]*23), 1., 2.)*1.6+.1), c, mix(nt, .55, c, (.80, .12, .30) if giant else (.75, .45, .45)))
    ed = v.abs().max((u-.0)*1.0); worn = (ed+(noise(nt, vec(nt, u*14, v*8, tb[0]*17), 1., 4.)-.5)*.22).step(.985, 1.06); c = mix(nt, worn*.75, c, (.42, .24, .10))                      # tired brown rim
    fine = noise(nt, vec(nt, u*40, v*160, tb[0]*5), 1., 3.); h = (v1*-.07+v2*-.06+fine*.14) if giant else (v1*-.38+v2*-.20+fine*.30); bp = bump(nt, h, .05 if giant else .008, .6)
    if giant:
        p = pos(nt); cell = noise(nt, p, 3.2, 5., .62); bp = bump(nt, cell, .035, .5, bp); c = mix(nt, (cell-.35)*.22, c, (1, .88, .88)); blot = noise(nt, vec(nt, u*2.2+tb[0]*13, v*1.7, tb[0]*41), 1., 4., .62); c = mix(nt, blot.step(.50, .72)*.45, c, (.99, .74, .76)); c = mix(nt, blot.step(.44, .28)*.30, c, (.86, .13, .30)); c = mix(nt, v.abs().step(.70, 1.)*.45, c, (1., .82, .83))
        run = frame_value(nt, "run", lambda f: (f-1020)/34., 1000, 1201, 201); wv = ((u-run*1.0+tb[0]*.6)._m("FRACT")-.5).abs().step(.30, 0.); lit = wv*frame_value(nt, "lit", lambda f: T.sm(f, 1028, 1040)*(1-T.sm(f, 1070, 1086)), 1026, 1088)*.13
    s = bsdf(nt, c, (.50 if giant else .42)+fine*.2, .28 if giant else .40, bp, Sheen_Weight=0. if giant else .15, Coat_Weight=.06 if giant else 0., Coat_Roughness=.18); t = transl(nt, mix(nt, .55 if giant else .35, c, vm(nt, "MULTIPLY", c, c)), None if giant else bp); s = smix(nt, .66 if giant else .45, s, t)
    if giant: s = out(node(nt, "ShaderNodeAddShader", {0: s, 1: emit(nt, (1., .36, .30), lit)}))
    finish(nt, cheap(nt, s, (.94, .38, .50) if giant else tint, .66 if giant else .45), (420. if giant else 330.) if haze else 0); return m
def sepal(giant=False, haze=True):
    m, nt = M("sepal_giant" if giant else "sepal" if haze else "sepal_piece"); uv = xyz(nt, out(node(nt, "ShaderNodeUVMap", uv_map="UVMap"))); back = out(node(nt, "ShaderNodeNewGeometry"), "Backfacing"); v = uv[1]*2-1; st = ((v*13+noise(nt, vec(nt, uv[0]*2, v*3), 1., 2.)*.6)._m("FRACT")-.5).abs().step(.3, 0.)
    tbs = xyz(nt, attr(nt, "tb"))[0]; bl = noise(nt, vec(nt, uv[0]*3.1+tbs*17, v*2.2, tbs*9), 1., 6., .66); vk = noise(nt, vec(nt, uv[0]*2.6, v*4., tbs*23), 1., 3.).step(.35, .7); fib = noise(nt, vec(nt, uv[0]*1.5+tbs*5, v*27, tbs*31), 1., 4., .62).step(.44, .68) if giant else 0; prim = (((v*6.3+(noise(nt, vec(nt, uv[0]*1.7, v*2.2, tbs*13), 1., 3.)-.5)*1.5)._m("FRACT")-.5).abs()).step(.085, .01)*(vk*.75+.25) if giant else 0; g = mix(nt, (fib*.34+bl*.55) if giant else st*.5+noise(nt, vec(nt, uv[0]*5, v*12), 1., 4.)*.4, *(((.10, .36, .05), (.34, .44, .10)) if giant else ((.10, .17, .045), (.21, .10, .055)))); g = mix(nt, (1-uv[0]+(bl-.5)*.5).step(.52, 1.02)*.55, mix(nt, prim*.42, g, (.40, .47, .14)), (.30, .085, .055)) if giant else g; c = mix(nt, back, (.90, .46, .54) if giant else (.80, .62, .62), g); c = mix(nt, (v.abs()+(noise(nt, vec(nt, uv[0]*9, v*3), 1., 3.)-.5)*.3).step(.55, 1.)*.7, c, (.78, .26, .34)) if giant else c; c = mix(nt, noise(nt, vec(nt, uv[0]*44, v*21, tbs*5), 1., 3., .6).step(.62, .74)*.35, c, (.42, .13, .10)) if giant else c; c = mix(nt, v.abs().step(.950, .992)*.62, c, (.93, .74, .58)) if giant else c; s = bsdf(nt, c, .62-back*.14 if giant else .42, back*.08+.15 if giant else .5, bump(nt, (fib*.35+prim*.8+noise(nt, vec(nt, uv[0]*26, v*30, tbs*3), 1., 5., .6)*1.1) if giant else st, .05 if giant else .006, .55), Coat_Weight=back*.07 if giant else 0., Coat_Roughness=.38); finish(nt, cheap(nt, smix(nt, .48 if giant else .30, s, transl(nt, c)), mix(nt, back, (.90, .46, .54), (.20, .38, .07)) if giant else mix(nt, back, (.80, .62, .62), (.15, .14, .05)), .48 if giant else .30), 420. if haze else 0); return m
def pad(ring=True, giant=False):
    m, nt = M("pad_giant" if giant else "pad" if ring else "pad_garden"); tb = xyz(nt, attr(nt, "tb")); q, a, rd = tb[0], tb[1], out(node(nt, "ShaderNodeObjectInfo"), "Random"); uv = out(node(nt, "ShaderNodeUVMap", uv_map="UVMap")); uvo = vm(nt, "ADD", uv, vec(nt, rd*37, rd*19)); back = out(node(nt, "ShaderNodeNewGeometry"), "Backfacing")
    n1 = noise(nt, uvo, 3.1, 5., .62); n2 = noise(nt, uvo, 17., 4., .6); wob = (n1-.5)*.012; ln = lambda n, w: (((a+wob)*n)._m("FRACT")-.5).abs()/n*q*6.283                                             # distance to the next vein, in pad radii
    v1 = ln(17., 0).step(.012, .002)*(1-q*.55); v2 = ln(34., 0).step(.008, .001)*q.step(.35, .5)*.6; v3 = ln(68., 0).step(.006, .001)*q.step(.62, .75)*.4; ve = v1.max(v2).max(v3)
    g = mix(nt, n1.step(.30, .70), (.028, .085, .022), (.085, .165, .040)); g = mix(nt, rd.step(.55, 1.)*.55, g, (.16, .19, .045)); g = mix(nt, ((rd*7.13)._m("FRACT")).step(.86, 1.)*.6, g, (.17, .055, .040)); g = mix(nt, ve*.50, g, (.19, .27, .10))
    g = mix(nt, ((rd*11.3)._m("FRACT")).step(.50, .85)*(.25 if ring else .60), g, (.030, .105, .095)); age = (rd*3.7)._m("FRACT"); dec = (q*.50+n1*.62+n2*.16+age*.20).step(.98, 1.09); g = mix(nt, dec*.9, g, mix(nt, n2, (.28, .19, .045), (.085, .040, .016))); g = mix(nt, (n2*.6+n1*.4).step(.66, .72)*age*.8, g, (.045, .022, .012))
    snow = 0.; rough = .30+n2*.22; wet = 1.
    if ring:
        h = hours(nt); g = mix(nt, h["Autumn"]*(n1*1.2+rd*.5).step(.35, .80), g, mix(nt, (rd*5.3)._m("FRACT"), (.42, .20, .02), (.30, .045, .015))); snow = h["Snow"]*(n1*.6+(1-q)*.35+.25).step(.46, .56); g = mix(nt, snow, g, (.86, .89, .94)); rough = rough+snow*.5
    under = mix(nt, .7, g, (.11, .045, .035)); c = mix(nt, back, g, under); bp = bump(nt, ve*-.7+n1*.8+n2*.25+(snow*1.5 if ring else 0), .35 if giant else .012, .55)
    s = bsdf(nt, c, rough, .5, bp, Coat_Weight=.25 if ring else .55, Coat_Roughness=.12 if ring else .16); t = transl(nt, vm(nt, "MULTIPLY", g, (2.3, 2.2, 1.0)), bp); s = smix(nt, .30*(1-snow) if ring else .32, s, t); finish(nt, s, 330. if ring else 0); return m
def willow(haze=0.):
    m, nt = M("willow_far" if haze else "willow"); im = bpy.data.images.load(os.path.join(tex_dir(), "willow.jpg"), check_existing=True); c = out(node(nt, "ShaderNodeTexImage", {"Vector": out(node(nt, "ShaderNodeUVMap", uv_map="UVMap"))}, image=im)); tb = xyz(nt, attr(nt, "tb")); rd = out(node(nt, "ShaderNodeObjectInfo"), "Random")
    c = out(node(nt, "ShaderNodeHueSaturation", {"Hue": .488+(tb[0]-.5)*-.045+(rd-.5)*-.035, "Saturation": 1.18, "Value": 1.45+(tb[0]*7.7)._m("FRACT")*.85+rd*.45, "Color": c})); c = mix(nt, ((tb[0]*13.1)._m("FRACT")).step(.93, .97)*.7, c, (.30, .24, .035)); c = c if haze else vm(nt, "MULTIPLY", c, (1.34, 1.18, .82)); t = vm(nt, "MULTIPLY", c, (2.6, 2.45, .85))
    back = out(node(nt, "ShaderNodeNewGeometry"), "Backfacing"); s = smix(nt, .50, bsdf(nt, mix(nt, back*.35, c, (.16, .22, .13)), .45, .35), transl(nt, t)); finish(nt, s, haze and 170., .74); return m
def twig(): m, nt = M("twig"); c = mix(nt, noise(nt, opos(nt), 30.), (.16, .15, .035), (.075, .055, .02)); finish(nt, bsdf(nt, c, .6, .3)); return m
def grass(name="grass", a=(.050, .125, .022), b=(.19, .25, .045), dry=(.34, .25, .10)):
    m, nt = M(name); tb = xyz(nt, attr(nt, "tb")); rd = out(node(nt, "ShaderNodeObjectInfo"), "Random"); uv = xyz(nt, out(node(nt, "ShaderNodeUVMap", uv_map="UVMap"))); k = (tb[0]*.65+rd*.35); c = mix(nt, k, a, b); c = mix(nt, (tb[1]+k*.6-.2).step(.80, 1.15)*.8, c, dry); c = mix(nt, ((tb[0]*9.7)._m("FRACT")).step(.88, .93)*.75, c, dry); c = mix(nt, tb[1].step(.22, 0.)*.6, c, (.10, .075, .03))
    st = ((uv[0]*7)._m("FRACT")-.5).abs(); c = mix(nt, st*.35, c, (.02, .05, .01)); s = smix(nt, .42, bsdf(nt, c, .42, .4, bump(nt, st, .001, .5)), transl(nt, vm(nt, "MULTIPLY", c, (2.0, 1.9, .9)))); finish(nt, s); return m
def bark(): m, nt = M("bark"); p = pos(nt); n = noise(nt, vm(nt, "MULTIPLY", p, (9, 9, 1.6)), 1., 6., .65); c = mix(nt, n, (.030, .024, .018), (.16, .13, .10)); c = mix(nt, noise(nt, p, 1.7, 5.).step(.5, .65)*.6, c, (.055, .075, .025)); finish(nt, bsdf(nt, c, .85, .2, bump(nt, n, .05, 1.)), 170., .74); return m
def soil(): m, nt = M("soil"); p = pos(nt); n = noise(nt, p, 3., 7., .65); c = mix(nt, n, (.018, .022, .010), (.075, .085, .028)); finish(nt, smix(nt, xyz(nt, p)[2].gt(0), bsdf(nt, c, .95, .1, bump(nt, n, .06, 1.)), out(node(nt, "ShaderNodeBsdfTransparent")))); return m

# ------------------------------------------------------------------ bridge, gold, glass
def shimmer(nt, s, c):
    """sunlight thrown up by the water, it dances on everything that looks down"""
    dn = (xyz(nt, out(node(nt, "ShaderNodeTexCoord"), "Normal"))[2]*-1).step(.72, .98); o = opos(nt); t = frame_value(nt, "t", lambda f: f/30., 900, 1050, 150); w = lambda sc, th, a: (noise(nt, vm(nt, "ADD", vm(nt, "MULTIPLY", o, (sc, sc, sc*.6)), vec(nt, t*a, t*-a*.7, t*.5)), 1., 1.5, .5, dist=.9)-.5).abs().step(th, 0.); k = (w(1.15, .050, .16)+w(1.9, .045, -.22)*.6)*dn; up = xyz(nt, pos(nt))[2].gt(0)
    return out(node(nt, "ShaderNodeAddShader", {0: s, 1: emit(nt, mix(nt, .55, vm(nt, "MULTIPLY", c, (3., 3., 3.)), mix(nt, up, (.80, 1., .55), (1., .62, .40))), (k*.24+.07*dn))}))
def paint(wood=False, water=True):
    m, nt = M(("planks" if wood else "paint")+("" if water else "_piece")); lit = shimmer if water else lambda nt, s, c: s; uv = out(node(nt, "ShaderNodeUVMap", uv_map="UVMap")); tb = xyz(nt, attr(nt, "tb")); q = vm(nt, "ADD", uv, vec(nt, tb[0]*9, tb[1]*5)); gr = noise(nt, vm(nt, "MULTIPLY", q, (75, 5.5, 1)), 1., 6., .6, dist=.6); big = noise(nt, vm(nt, "MULTIPLY", q, (6, 1.3, 1)), 1., 5., .6); w = mix(nt, gr, (.075, .062, .050), (.30, .27, .22)); w = mix(nt, big.step(.45, .7)*.5, w, (.09, .11, .06))
    if wood: finish(nt, lit(nt, bsdf(nt, w, .75, .3, bump(nt, gr, .003, .8)), w)); return m
    chip = (big*.62+noise(nt, vm(nt, "MULTIPLY", q, (48, 16, 1)), 1., 6., .7)*.50+gr*.10).step(.655, .672); c = mix(nt, big, (.050, .125, .215), (.095, .225, .300)); c = mix(nt, noise(nt, q, 2.1, 3.).step(.4, .7)*.60, c, (.050, .200, .160)); c = mix(nt, gr.step(.62, .80)*.30, c, (.30, .42, .42)); z = xyz(nt, pos(nt))[2]
    n = xyz(nt, out(node(nt, "ShaderNodeNewGeometry"), "Normal")); mo = (big+noise(nt, opos(nt), 11., 5.)*.7).step(.86, .98)*.55; c = mix(nt, chip, c, w); c = mix(nt, mo, c, (.045, .075, .018)); finish(nt, lit(nt, bsdf(nt, c, .40+chip*.35+mo*.4+gr*.08, .45, bump(nt, chip*-1.+gr*.18+mo*.6, .0022, .9)), c)); return m
def gold_petal(kind, haze=True):
    """stamens: filament / anther, heart"""
    m, nt = M("stamen_"+kind+("" if haze else "_piece")); uv = xyz(nt, out(node(nt, "ShaderNodeUVMap", uv_map="UVMap"))); o = out(node(nt, "ShaderNodeTexCoord"), "Object"); rd = out(node(nt, "ShaderNodeObjectInfo"), "Random"); tb = xyz(nt, attr(nt, "tb"))
    if kind == "filament": n = noise(nt, vm(nt, "MULTIPLY", o, (60, 60, 5)), 1., 4.); c = mix(nt, uv[1], (.97, .44, .03), (.98, .68, .10)); c = mix(nt, (1-uv[1]).step(.45, 1.)*.85, c, (.78, .13, .07)); c = mix(nt, rd.step(.4, 1.)*.35, c, (1., .72, .20)); c = mix(nt, n*.4, c, (1, .70, .16)); s = bsdf(nt, c, .38, .4, bump(nt, n, .012, .5)); tr = .42
    elif kind == "anther": n = noise(nt, o, 95., 3., .6); c = mix(nt, n.step(.35, .65), (.96, .47, .025), (1., .76, .17)); vo = out(node(nt, "ShaderNodeTexVoronoi", {"Vector": o, "Scale": 120., "Randomness": .9}), "Distance"); c = mix(nt, rd.step(.55, 1.)*.6, c, (1., .56, .10)); c = mix(nt, vo.step(.28, .62)*.75, c, (.62, .20, .015)); s = bsdf(nt, c, .7, .25, bump(nt, vo*-1.+n*.4, .10, 1.), Sheen_Weight=.4); tr = .22
    else: n = noise(nt, o, 26., 5., .6); c = mix(nt, (tb[1]*.85+n*.4-.05).clamp(), (.30, .40, .025), (.95, .78, .10)); c = mix(nt, noise(nt, o, 5., 3.).step(.42, .66)*.45, c, (.60, .70, .07)); c = mix(nt, tb[0].step(.80, 1.)*tb[1].step(.4, .9)*.70, c, (1., .46, .04)); vo = out(node(nt, "ShaderNodeTexVoronoi", {"Vector": o, "Scale": 44., "Randomness": .8}), "Distance"); c = mix(nt, vo.step(.30, .62)*.40, c, (.34, .30, .015)); c = mix(nt, vo.step(.22, .02)*.40, c, (1., .93, .42)); s = bsdf(nt, c, .38, .5, bump(nt, vo*-1.+n*.5, .05 if haze else .008, .8), Coat_Weight=.35, Coat_Roughness=.12); tr = .22
    finish(nt, cheap(nt, smix(nt, tr, s, transl(nt, mix(nt, .5, c, (.85, .85, .08) if kind == "heart" else (1., .55, .06)))), {"filament": (.96, .50, .05), "anther": (.90, .48, .06), "heart": (.62, .56, .05)}[kind], tr), 420. if haze else 0); return m
def water_glass(name="drop", tint=(1, 1, 1)): m, nt = M(name); g = out(node(nt, "ShaderNodeBsdfGlass", {"Color": col(nt, tint), "Roughness": 0., "IOR": 1.33})); s = smix(nt, path(nt, "Is Shadow Ray").max(path(nt, "Diffuse Depth").gt(.5)), g, out(node(nt, "ShaderNodeBsdfTransparent", {"Color": (.92, .96, .95, 1)}))); finish(nt, s); return m
def water_thin(glow=0.):
    """threads of water by the thousand: mirror and see-through, no refraction, cheap"""
    m, nt = M("thread_glow" if glow else "thread"); f = out(node(nt, "ShaderNodeLayerWeight", {"Blend": .30}), "Facing"); s = smix(nt, (f*f*.85+(.34 if glow else .12)).min(1), out(node(nt, "ShaderNodeBsdfTransparent", {"Color": (.93, .97, .97, 1)})), out(node(nt, "ShaderNodeBsdfGlossy", {"Color": (1, 1, 1, 1), "Roughness": .04})));
    if glow: s = out(node(nt, "ShaderNodeAddShader", {0: s, 1: emit(nt, (1., .84, .62), (f*f*1.6+.25)*glow)}))
    finish(nt, s); return m
def dew():
    """a drop on a petal: clear, dark rim, the sun gathers on the side away from it"""
    m, nt = M("dew"); l = math.sqrt(sum(a*a for a in SUN_B)); aw = vm(nt, "DOT_PRODUCT", out(node(nt, "ShaderNodeNewGeometry"), "Normal"), tuple(-a/l for a in SUN_B), o=1); fr_ = out(node(nt, "ShaderNodeFresnel", {"IOR": 1.33}))
    s = smix(nt, (fr_*.8).min(.42), out(node(nt, "ShaderNodeBsdfTransparent", {"Color": mix(nt, aw.step(-.7, .85), (.60, .57, .58), (1.50, 1.46, 1.42))})), out(node(nt, "ShaderNodeBsdfGlossy", {"Color": (1, 1, 1, 1), "Roughness": .02}))); finish(nt, out(node(nt, "ShaderNodeAddShader", {0: s, 1: emit(nt, (1., .86, .72), aw.step(.90, .995)*path(nt, "Is Camera Ray")*.16)}))); return m
def spray():
    """torn water: millions of tiny drops look white, and glow when the sun is behind them"""
    m, nt = M("spray"); finish(nt, smix(nt, .55, bsdf(nt, (.90, .94, .97), .5, .5), transl(nt, (1., .93, .88)))); return m
def veil():
    """the wall of water of a big splash: clear at the foot, torn to white foam at the top"""
    m, nt = M("veil"); uv = xyz(nt, out(node(nt, "ShaderNodeUVMap", uv_map="UVMap"))); n = noise(nt, vec(nt, uv[0]*34, uv[1]*3.2), 1., 6., .68); k = (uv[1]*.85+(n-.5)*1.5).step(.10, .62); g = out(node(nt, "ShaderNodeBsdfGlass", {"Color": (.95, .99, 1., 1), "Roughness": .02, "IOR": 1.33})); nf = noise(nt, vec(nt, uv[0]*210, uv[1]*17), 1., 4., .7); hole = ((1-uv[1])*1.12+(n-.5)*1.25+(nf-.5)*1.7).step(.62, .34); s = smix(nt, k*.80, g, smix(nt, .6, bsdf(nt, (.90, .94, .97), .5, .5, bump(nt, nf, .25, 1.)), transl(nt, (1., .93, .88)))); finish(nt, smix(nt, hole, s, out(node(nt, "ShaderNodeBsdfTransparent")))); return m
def pollen(): m, nt = M("pollen"); f = out(node(nt, "ShaderNodeLayerWeight", {"Blend": .5}), "Facing"); c = mix(nt, f, (1., .74, .22), (1., .34, .02)); finish(nt, emit(nt, c, (1-f)*1.15+.30)); return m

# ------------------------------------------------------------------ water
SUN_A = tuple(a/math.sqrt(.42**2+.40**2+.81**2) for a in (.42, .40, -.81))              # sun of the garden in world space: in front of us, high, a little to the left in the picture
PEEK = (0., -2.3)                                                                   # A: where the drop leaves the pond (x, y)
def peek_r(f): t = f-T.F_PEEK; return 0. if t <= 0 else .35*t+.032*t*t
def waves(nt, p, amp=1., lake=1.):
    """height of the small waves in metres"""
    t = frame_value(nt, "time", lambda f: (f-900)/30., 850, 1250, 400); q = vm(nt, "ADD", p, vec(nt, t*.10, t*-.16, t*.12)); n1 = noise(nt, vm(nt, "MULTIPLY", q, (.55, 1.5, 1.)), 1., 3., .5); n2 = noise(nt, vm(nt, "ADD", vm(nt, "MULTIPLY", q, (2.6, 6.2, 1.)), vec(nt, t*.5, t*-.7, t*.6)), 1., 2., .5); return (n1*.020+n2*.0035)*amp
def lakewaves(nt, p):
    """height in metres of the waves on the rings: swell, wind waves with sharp crests, ripples"""
    t = frame_value(nt, "time", lambda f: (f-900)/30., 850, 1250, 400); q = vm(nt, "ADD", p, vec(nt, t*.9, t*-1.2, t*.5)); a = noise(nt, vm(nt, "MULTIPLY", q, (.13, .17, .3)), 1., 2., .5); b = noise(nt, vm(nt, "ADD", vm(nt, "MULTIPLY", q, (.36, .47, .5)), vec(nt, 0, 0, t*.35)), 1., 2., .45, dist=.5); c = noise(nt, vm(nt, "ADD", vm(nt, "MULTIPLY", q, (1.25, 1.6, .5)), vec(nt, t*.5, t*-.4, t*.8)), 1., 1.5, .5); return a*.34+((b-.5).abs()*-.17+b*.07)+((c-.5).abs()*-.035+c*.012)
def water():
    """one sheet for both worlds. From below (backfacing) = the garden pond, from above = the lake of the dream"""
    m, nt = M("water"); g = node(nt, "ShaderNodeNewGeometry"); back = out(g, "Backfacing"); p = pos(nt); P = xyz(nt, p); fr = lambda n, fn, a, b, s=1: frame_value(nt, n, fn, a, b, s)
    # garden side -------------------------------------------------
    dx, dy = P[0]-(-PEEK[0]), P[1]-PEEK[1]; rp = (dx*dx+dy*dy).sqrt(); R = fr("peek", peek_r, T.F_PEEK-1, 1012); wob = (noise(nt, p, 1.4, 3.)-.5)*R*.10; ins = ((R+wob-rp)/.10).clamp()*R.gt(.01)
    ringw = ((rp-R)*9).sin()*(((rp-R)/.55)*((rp-R)/-.55)).exp()*.030*R.gt(.01); h = waves(nt, p)+ringw; bA = bump(nt, h, 1., fr("calm", lambda f: (2.4-1.88*T.sm(f, 934, 948))*(1-.18*T.sm(f, 985, 1000)), 930, 1002))
    fres = out(node(nt, "ShaderNodeFresnel", {"IOR": .752, "Normal": bA})); mirror = out(node(nt, "ShaderNodeBsdfGlossy", {"Color": (.96, .98, .96, 1), "Roughness": 0., "Normal": bA})); mb = (fres*1.35+.20).min(1)
    deep = bsdf(nt, mix(nt, noise(nt, p, .8, 4.), (.010, .034, .014), (.030, .070, .026)), .9, 0.); pond = smix(nt, mb, deep, mirror)
    glass = out(node(nt, "ShaderNodeBsdfRefraction", {"Color": (.90, .98, .93, 1), "Roughness": 0., "IOR": .752, "Normal": bA})); under = smix(nt, fres, glass, mirror); see = fr("see", lambda f: 1-T.sm(f, 944, 956), 940, 958); pond = smix(nt, see, pond, under)
    win = out(node(nt, "ShaderNodeBsdfTransparent", {"Color": (1, 1, 1, 1)})); sA = smix(nt, ins*.94, pond, win)
    # dream side --------------------------------------------------
    H = hours(nt); hb = waves(nt, vm(nt, "SCALE", p, .30), 1.)*2.2+waves(nt, p)*.8; bB = bump(nt, hb*(1-H["Snow"]*.85), 1., .8); fB = out(node(nt, "ShaderNodeFresnel", {"IOR": 1.33, "Normal": bB})); up = fr("up", lambda f: .10+.16*T.sm(f, 1075, 1092), 1072, 1094)
    ice = H["Snow"]; mk = (fB*1.1+up).min(1)*(1-ice*.45); body = mix(nt, noise(nt, p, .12, 5.), H["Body"], vm(nt, "SCALE", H["Body"], .45)); crack = (noise(nt, p, .35, 6., .7, dist=1.2)-.5).abs().step(.018, .0); body = mix(nt, ice*(noise(nt, p, .10, 5.)*.7+crack*.5), body, (.85, .92, .98)); body = vm(nt, "SCALE", body, 1-H["Own"]*(1-ice)*.62); dB = bsdf(nt, body, .7, .1)
    mB = out(node(nt, "ShaderNodeBsdfGlossy", {"Color": vm(nt, "SCALE", H["Mirror"], 1-H["Own"]*.95), "Roughness": ice*.22+H["Own"]*(1-ice)*.12, "Normal": bB})); sB = smix(nt, mk, dB, mB); sB = out(node(nt, "ShaderNodeAddShader", {0: sB, 1: emit(nt, mix(nt, .35, H["Mirror"], (1, 1, 1)), H["Crest"]*(noise(nt, p, .9, 6., .7).step(.44, .70))*.95)}))
    # every ring mirrors its own sky: clouds of its hour, and sun or moon glitter
    tm = fr("sky_t", lambda f: (f-1076)/30., 1070, 1202, 132); I = out(g, "Incoming"); rv = xyz(nt, vm(nt, "REFLECT", vm(nt, "SCALE", I, -1.), bump(nt, hb*(1-H["Snow"]*.85), 1., .20))); rz = rv[2].max(.10); qs = vec(nt, (P[0]+rv[0]/rz*46)*.026+tm*.10, (P[1]+rv[1]/rz*46)*.026, tm*.06); cl = noise(nt, qs, 1., 7., .58, dist=.35).step(.46, .70); own = H["Own"]*(1-ice); hor = (rz*-3.2).exp()
    l = math.sqrt(sum(a*a for a in SUN_B)); N = xyz(nt, vm(nt, "ADD", I, tuple(a/l for a in SUN_B))); mm = (N[0]*N[0]+N[1]*N[1])/(N[2]*N[2]).max(.001); gl = (mm/-.30).exp(); sp = noise(nt, vm(nt, "ADD", p, vec(nt, tm*1.1, tm*-.9, tm*1.5)), 2.3, 2.5, .6); gl = (sp+gl*.10).step(.83, .87)*gl.step(.25, .8)
    # real water: every small wave is a facet that mirrors another height of the sky, dark above, burning at the horizon
    zF = xyz(nt, vm(nt, "REFLECT", vm(nt, "SCALE", I, -1.), bump(nt, lakewaves(nt, p)*(1-H["Snow"]*.85), 1.25, 1.)))[2]; skyh = mix(nt, zF.step(.97, .40), H["Zen"], H["Mirror"]); skyh = mix(nt, zF.step(.50, .08)*.85, skyh, H["Cloud"]); skyh = mix(nt, cl*(zF.step(1., .5)*.6+.2), skyh, H["Cloud"]); sB = out(node(nt, "ShaderNodeAddShader", {0: sB, 1: emit(nt, skyh, own*(fB*1.7+.26).min(.46+.22*noise(nt, p, .35, 5., .65)))})); sB = out(node(nt, "ShaderNodeAddShader", {0: sB, 1: emit(nt, H["Cloud"], own*gl*.75)}))
    # the low sun lies in the water of the evening, the full moon in the water of the night
    for nm, az, a_, b_, sx, c_, st in (("sunk", -122., 2, 3, 8.5, (1., .30, .025), 1.25), ("moonk", -62., 3, 4, 7.4, (.62, .72, .84), .62)):
        rk = fr(nm, lambda f, a_=a_, b_=b_: (T.ring_r(a_, f)+T.ring_r(b_, f))/2 if T.ring_r(b_, f) > 0 else -500., T.F_TOUCH, T.X_OUT+1); az = math.radians(az); wx = (noise(nt, vm(nt, "ADD", vm(nt, "MULTIPLY", p, (.12, .42, 0)), vec(nt, 0, tm*.5, tm*.6)), 1., 1., .5)-.5)*1.1
        X, Y = P[0]-float(T.FL[0])-rk*math.cos(az)+wx, (P[1]-float(T.FL[1])-rk*math.sin(az))/1.45; q_ = (X*X+Y*Y).sqrt()/sx; halo = (q_*-.95).exp()*.16; sB = out(node(nt, "ShaderNodeAddShader", {0: sB, 1: emit(nt, c_, own*(halo*2.2)*st)}))
    cd = out(node(nt, "ShaderNodeCameraData"), "View Distance"); k = (1-((cd-14).max(0)/-380.).exp())*path(nt, "Is Camera Ray")*fogk(nt); sB = smix(nt, k, sB, emit(nt, hazecol(nt)))
    bc = mix(nt, ice*.6, vm(nt, "SCALE", H["Body"], (1-H["Own"]*(1-ice)*.62)*.74), (.85, .92, .98)); bc = vm(nt, "SCALE", bc, .74); sky_ = vm(nt, "SCALE", mix(nt, .55, H["Zen"], H["Mirror"]), own*.31); sky_ = vm(nt, "ADD", sky_, vm(nt, "SCALE", mix(nt, .35, H["Mirror"], (1, 1, 1)), H["Crest"]*.38))
    dr = path(nt, "Is Diffuse Ray"); sB = smix(nt, dr, sB, out(node(nt, "ShaderNodeAddShader", {0: matte(nt, bc), 1: emit(nt, sky_)}))); sA = smix(nt, dr, sA, matte(nt, (.013, .034, .013)))
    lid = fr("lid", lambda f: T.sm(f, 944, 950), 940, 952); thru = fr("thru", lambda f: 1-T.sm(f, 1004, 1013), 1002, 1015); s = smix(nt, back, smix(nt, lid, under, smix(nt, thru, sB, out(node(nt, "ShaderNodeBsdfTransparent")))), sA); sh = path(nt, "Is Shadow Ray"); s = smix(nt, sh, s, smix(nt, lid, out(node(nt, "ShaderNodeBsdfTransparent", {"Color": (.80, .95, .85, 1)})), bsdf(nt, (0, 0, 0), 1., 0.))); finish(nt, s); return m
def murk():
    """clear green water around the lens: absorbs and glows, no scattering, so it stays noise free"""
    m, nt = M("murk"); a = node(nt, "ShaderNodeVolumeAbsorption", {"Color": (.30, .74, .52, 1), "Density": frame_value(nt, "dens", lambda f: .30-.13*T.sm(f, 903, 928), 899, 932, 1)}); e = node(nt, "ShaderNodeEmission", {0: (.06, .36, .22, 1), 1: .030}); s = node(nt, "ShaderNodeAddShader", {0: out(a), 1: out(e)}); o = node(nt, "ShaderNodeOutputMaterial"); nt.links.new(s.outputs[0], o.inputs["Volume"]); return m
def deep():
    """the green depth around the lens: bright under the surface, black at the bottom, slow curtains of light"""
    m, nt = M("deep"); p = pos(nt); z = xyz(nt, p)[2]; t = frame_value(nt, "t", lambda f: f/30., 880, 960, 80); cur = noise(nt, vm(nt, "ADD", vm(nt, "MULTIPLY", p, (.55, .55, .05)), vec(nt, t*.10, 0, t*.2)), 1., 3., .6); c = ramp(nt, z/7.2, [(0., (.34, .80, .42)), (.10, (.13, .46, .27)), (.35, (.030, .17, .115)), (1., (.002, .018, .018))]); O = xyz(nt, p); mid = (O[0]*O[0]*-.030).exp()*.75+.25; dk = frame_value(nt, "dk", lambda f: .42+.58*T.sm(f, 903, 928), 899, 932, 1); finish(nt, emit(nt, c, (cur.step(.30, .72)*1.0+.35)*(mid*(1-dk)+dk)*dk)); return m
def mist(k=.22):
    """a card of morning mist, lies on the water, no volume"""
    m, nt = M("mist"); uv = xyz(nt, out(node(nt, "ShaderNodeUVMap", uv_map="UVMap"))); t = frame_value(nt, "t", lambda f: f/30., 900, 1050, 150); p = pos(nt); n = noise(nt, vm(nt, "ADD", vm(nt, "MULTIPLY", p, (.45, .2, 1.3)), vec(nt, t*.16, 0, t*.05)), 1., 4., .6); a = (uv[1]*-3.4).exp()*(1-(uv[0]*2-1).abs().step(.6, 1.))*n.step(.30, .75)*k*uv[1].step(1., .6)*uv[1].step(0., .16)*path(nt, "Is Camera Ray"); finish(nt, smix(nt, a, out(node(nt, "ShaderNodeBsdfTransparent")), emit(nt, (.80, .92, .66), 1.))); return m
def fly():
    m, nt = M("fly"); finish(nt, smix(nt, .35, out(node(nt, "ShaderNodeBsdfTransparent")), emit(nt, (1., .95, .70), 2.4))); return m
def lid():
    """light that wells up in the frame before the next world opens in it"""
    m, nt = M("lid"); a = frame_value(nt, "a", lambda f: 1-T.sm(f, 1149, 1163), 1136, 1186); uv = out(node(nt, "ShaderNodeUVMap", uv_map="UVMap")); U = xyz(nt, uv); t = frame_value(nt, "t", lambda f: f/30., 1120, 1202, 82); r = ((U[0]-.5)*(U[0]-.5)+(U[1]-.5)*(U[1]-.5)).sqrt(); n = noise(nt, vec(nt, U[0]*3, U[1]*3.7, t*.7), 1., 5., .6, dist=.8); k = (a*1.7-r*.6+(n-.5)*.7).step(.25, .85)*a.gt(.001); finish(nt, smix(nt, k, out(node(nt, "ShaderNodeBsdfTransparent")), emit(nt, mix(nt, n.step(.35, .65), (1., .52, .16), (1., .84, .56)), 1.15))); return m
def feather():
    m, nt = M("feather"); tb = xyz(nt, attr(nt, "tb")); st = ((tb[1]*22)._m("FRACT")-.5).abs()*tb[2]; c = mix(nt, st*.5+tb[0]*tb[2]*.25, (.94, .93, .90), (.62, .64, .70)); finish(nt, smix(nt, .40, bsdf(nt, c, .55, .3), transl(nt, c)), 420.); return m
def horn(): m, nt = M("horn"); finish(nt, bsdf(nt, (.42, .24, .03), .4, .4)); return m
def leaf(name, c): m, nt = M(name); rd = out(node(nt, "ShaderNodeObjectInfo"), "Random"); k = out(node(nt, "ShaderNodeHueSaturation", {"Hue": .47+rd*.06, "Value": .6+rd*.7, "Color": col(nt, c)})); finish(nt, smix(nt, .5, bsdf(nt, k, .5, .3), transl(nt, k)), 420.); return m
def flake(): m, nt = M("flake"); finish(nt, smix(nt, .5, bsdf(nt, (.95, .97, 1.), .8, .2), emit(nt, (.80, .90, 1.), .8))); return m
def glow(): m, nt = M("glow"); rd = out(node(nt, "ShaderNodeObjectInfo"), "Random"); t = frame_value(nt, "t", lambda f: f/30., 1070, 1202, 132); finish(nt, emit(nt, (.85, 1., .22), ((t*3.2+rd*6.28).sin()*.5+.55)*4.5)); return m
def sky(world):
    """upper half = dream: gold and rose morning; lower half = the garden's sky"""
    if world.node_tree is None: world.use_nodes = True
    nt = world.node_tree; nt.nodes.clear(); d = out(node(nt, "ShaderNodeTexCoord"), "Generated"); z = xyz(nt, d)[2]; l = math.sqrt(sum(a*a for a in SUN_B)); s = vm(nt, "DOT_PRODUCT", d, tuple(a/l for a in SUN_B), o=1); q = vm(nt, "MULTIPLY", d, (1.6, 1.6, 4.5)); cl = noise(nt, q, 1.7, 7., .58, dist=.35)
    c = ramp(nt, z, [(0., (.90, .46, .27)), (.07, (.62, .38, .40)), (.20, (.20, .29, .50)), (.48, (.060, .17, .42)), (1., (.025, .085, .28))]); g1 = s.step(-.2, 1.); D_ = xyz(nt, d); kz = (z+.20).max(.03); cx, cy = D_[0]/kz, D_[1]/kz; qc = vec(nt, cx*1.05+3.1, cy*1.05-1.7, .4); c1 = noise(nt, qc, 1.25, 9., .56, dist=.10); c2 = noise(nt, vm(nt, "ADD", qc, (.105, .09, .05)), 1.25, 5., .54, dist=.10); lt = ((c1-c2)*4.6+.52).clamp(); cc = mix(nt, lt, mix(nt, g1, (.23, .25, .40), (.62, .40, .40)), mix(nt, g1, (.80, .62, .60), (1.75, 1.10, .74))); c = mix(nt, c1.step(.515, .665)*(.93-z.step(.12, .0)*.5), c, cc); c = vm(nt, "ADD", c, vm(nt, "SCALE", (1., .58, .24), s.max(0)**9*.26+s.max(0)**50*1.0+s.max(0)**700*9.))
    dim = frame_value(nt, "dim", lambda f: 1-.55*T.sm(f, 1076, 1096), 1070, 1098, 2); B = vm(nt, "MULTIPLY", c, mix(nt, (dim*-1+1)/.55, (1.05, 1.05, 1.05), (.62, .56, .88))); low = frame_value(nt, "low", lambda f: -1. if f > 1016 else 0., 1010, 1022, 1); zA = z*-1; A = ramp(nt, zA, [(0., (.75, .85, .80)), (.35, (.78, .90, 1.0)), (1., (.30, .52, 1.0))]); A = mix(nt, noise(nt, q, 1.3, 6.).step(.48, .70)*.6, A, (1.05, 1.02, .98)); gA = vm(nt, "DOT_PRODUCT", d, SUN_A, o=1).max(0); A = vm(nt, "ADD", vm(nt, "MULTIPLY", A, (1.62, 1.74, 1.90)), vm(nt, "SCALE", (1., .90, .62), gA**9*.9+gA**90*3.+gA**900*14.))
    b = node(nt, "ShaderNodeBackground", {0: mix(nt, z.gt(low), A, B), 1: 1.}); o = node(nt, "ShaderNodeOutputWorld"); nt.links.new(b.outputs[0], o.inputs[0])

# ------------------------------------------------------------------ life under water
def koi(kind="body"):
    m, nt = M("koi_"+kind); tb = xyz(nt, attr(nt, "tb")); o = opos(nt); rd = out(node(nt, "ShaderNodeObjectInfo"), "Random"); uv = out(node(nt, "ShaderNodeUVMap", uv_map="UVMap")); pat = noise(nt, vm(nt, "ADD", vm(nt, "MULTIPLY", o, (4.2, 5.5, 4.)), vec(nt, rd*31, rd*7)), 1., 2.5, .5, dist=.4).step(.44, .50); red = mix(nt, rd, (.86, .10, .010), (.95, .36, .03))
    if kind == "eye": finish(nt, bsdf(nt, (.004, .004, .004), .05, .8)); return m
    if kind == "fin": st = ((xyz(nt, uv)[0]*3)._m("FRACT")-.5).abs(); c = mix(nt, pat*.6, (.90, .78, .66), red); s = smix(nt, .55, bsdf(nt, mix(nt, st, c, (.5, .35, .25)), .35, .5), transl(nt, c)); finish(nt, smix(nt, .22+tb[1]*.30, s, out(node(nt, "ShaderNodeBsdfTransparent")))); return m
    sc = out(node(nt, "ShaderNodeTexVoronoi", {"Vector": vm(nt, "MULTIPLY", uv, (8., 9., 1.)), "Scale": 1., "Randomness": .25}), "Distance"); c = mix(nt, pat, (.92, .84, .74), red); c = mix(nt, (sc*.8).clamp()*tb[0].step(.16, .24)*.45, c, vm(nt, "SCALE", c, .35)); c = mix(nt, (tb[1]*-1).step(-.2, .8)*.6, c, (.95, .88, .80)); finish(nt, bsdf(nt, c, .22, .7, bump(nt, sc, .004, .6), Coat_Weight=.6, Coat_Roughness=.05)); return m
def bubble():
    """air in water: a silver skin"""
    m, nt = M("bubble"); f = out(node(nt, "ShaderNodeLayerWeight", {"Blend": .5}), "Facing"); s = smix(nt, (f._m("POWER", 2.2)*1.1+.10).min(1), out(node(nt, "ShaderNodeBsdfTransparent")), out(node(nt, "ShaderNodeBsdfGlossy", {"Color": (.92, 1., .96, 1), "Roughness": .02}))); finish(nt, s); return m
def shaft():
    m, nt = M("shaft"); uv = xyz(nt, out(node(nt, "ShaderNodeUVMap", uv_map="UVMap"))); tb = xyz(nt, attr(nt, "tb")); x = (uv[0]*2-1).abs(); t = frame_value(nt, "t", lambda f: f/30., 880, 960, 80); fl = noise(nt, vec(nt, tb[0]*40+uv[0]*2.5, t*.35, 0), 1., 2.); k = x.step(1., 0.)*(uv[1]*-2.4).exp()*uv[1].step(0., .03)*fl.step(.32, .75)*.34; s = out(node(nt, "ShaderNodeAddShader", {0: out(node(nt, "ShaderNodeBsdfTransparent")), 1: emit(nt, (.45, 1., .62), k*path(nt, "Is Camera Ray"))})); finish(nt, s); return m
def dfly(kind):
    """dragonfly: enamel blue body, glass wings"""
    m, nt = M("dfly_"+kind); tb = xyz(nt, attr(nt, "tb")); uv = xyz(nt, out(node(nt, "ShaderNodeUVMap", uv_map="UVMap"))); o = opos(nt); O = xyz(nt, o)
    if kind == "eye": c = mix(nt, O[2].step(-.02, .03), (.10, .22, .05), (.05, .30, .50)); finish(nt, bsdf(nt, c, .08, .8, Coat_Weight=1., Coat_Roughness=.02)); return m
    if kind == "body": sg = ((O[0]*-1+.10)*(9/.74))._m("FRACT"); dark = ((sg-.5).abs()*2).step(.55, .80)*(1-O[0].gt(.08))+(O[2]*30+O[1].abs()*-22).step(.3, .9)*O[0].gt(.08)*.8; n = noise(nt, o, 60., 3.); c = mix(nt, dark.clamp(), mix(nt, n*.6, (.03, .36, .78), (.10, .62, .62)), (.008, .012, .016)); finish(nt, bsdf(nt, c, .24+n*.2, .7, bump(nt, n, .001, .4), Metallic=.35, Coat_Weight=.6, Coat_Roughness=.08)); return m
    vo = out(node(nt, "ShaderNodeTexVoronoi", {"Vector": vec(nt, uv[0]*30, uv[1]*7, 0), "Scale": 1., "Randomness": .75}, feature="DISTANCE_TO_EDGE"), "Distance"); lg = (((uv[1]._m("POWER", .7)*6)._m("FRACT"))-.5).abs().step(.09, .03)*uv[1].step(.75, .4); ve = vo.step(.055, .02).max(lg).max(uv[1].step(.035, .02)); st = uv[0].step(.80, .81)*uv[0].step(.90, .89)*uv[1].step(.14, .12)
    f = out(node(nt, "ShaderNodeLayerWeight", {"Blend": .35}), "Facing"); ir = ramp(nt, (uv[0]*2.3+uv[1]*1.7+f*2)._m("FRACT"), [(0., (.55, .9, 1.)), (.33, (1., .75, .9)), (.66, (1., .95, .6)), (1., (.55, .9, 1.))]); film = smix(nt, (f*.45+.10).min(1), out(node(nt, "ShaderNodeBsdfTransparent", {"Color": (.97, .98, .97, 1)})), out(node(nt, "ShaderNodeBsdfGlossy", {"Color": ir, "Roughness": .12}))); finish(nt, smix(nt, (ve*.92).max(st), film, bsdf(nt, (.035, .028, .020), .4, .5))); return m
