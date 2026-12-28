"""The Great Wave out of its picture (hero mesh + foam drops that move by formula), and the water material.  Owner: hall"""
import bpy, math, os, sys
import numpy as np
from hall_kit import *
SKIN = FOAMUP = RISE = None      # storm: [(frame, how much light comes through the skin of the water)]
FL = .045; R0 = (-4.6, 4.2); Z0 = WB; OM = 1.0; UP = .12; GRAV = 9.81
SPEED = [(1, .3), (14, 1.05), (44, 1.3), (50, 1.15), (57, .13), (71, .10), (78, 1.45), (150, 1.45)]
def speed(f): return float(np.interp(f, [k[0] for k in SPEED], [k[1] for k in SPEED]))
def tau(f): return sum(speed(i+.5) for i in range(1, int(f)))/30. if f > 1 else 0.
def grow(f):
    """0 = still in the picture, 1 = far out in the hall (frame 1)"""
    u = min(1, max(0, (f+25)/27.)); return min(1., (u*u*(3-2*u))**1.15+.0)
_MAPS = {}
def maps():
    """height, depth and foam read from the print; the foam is thinned: large areas of dark clear water stay free, inside the crest the water shows between the hooks"""
    if _MAPS: return _MAPS
    M = dict(np.load(HERE+"/sim/work/maps.npz")); h, w = M["foam"].shape; r = np.random.default_rng(17); kx, ky = np.meshgrid(np.fft.fftfreq(h)*h, np.fft.fftfreq(w)*h, indexing="ij"); k = np.hypot(kx*.8, ky); k[0, 0] = 1; n = np.fft.ifft2(np.fft.fft2(r.normal(size=(h, w)))*k**-1.7*(k > 2.2)*np.exp(-(k/60.)**2)).real; n = n/n.std()
    big = .30+.70*np.clip((n+.35)/.75, 0, 1); big = np.maximum(big, np.clip(1.25-M["dist"]/16., 0, 1)); low = np.clip((6.5-M["front"])/2., 0, 1); M["foam"] = (M["foam"]*(low*big+1-low)*crown(M["front"], M["dist"])).astype(np.float32); _MAPS.update(M); return _MAPS
@cached
def m_water(kind="hero"):
    """tons of sea water: black-blue, sharp mirror, teal where it is thin, foam as lace of bubbles.  kind hero: attributes foam, thin, w0;  sim: attribute foam"""
    m, nt = mat("water"); hero = kind == "hero"; at = lambda n, k=2: out(node(nt, "ShaderNodeAttribute", attribute_name=n), k)
    p = at("w0", 1) if hero else opos(nt); q = vm(nt, "MULTIPLY", p, (1., .55, 1.)) if hero else p
    wob = vm(nt, "SCALE", vm(nt, "SUBTRACT", noise(nt, q, 1.1, 4., .6, 1), (.5, .5, .5)), .55); lace = out(node(nt, "ShaderNodeTexVoronoi", {"Vector": vm(nt, "ADD", q, wob), "Scale": 3.2}, feature="DISTANCE_TO_EDGE")); lace2 = out(node(nt, "ShaderNodeTexVoronoi", {"Vector": vm(nt, "ADD", q, wob), "Scale": 11.}, feature="DISTANCE_TO_EDGE"))
    ri = curve_value(nt, "rise", lambda f_: float(np.interp(f_, [k_[0] for k_ in RISE], [k_[1] for k_ in RISE])), RISE[0][0]-1, RISE[-1][0]+1) if hero and RISE else None      # storm: the wave that rises out of the flood carries fresh foam and lets light through
    f0 = at("foam") if ri is None else (at("foam")+ri*(noise(nt, vm(nt, "MULTIPLY", at("w0", 1), (2.2, .30, .50)), 1., 5., .62).step(.40, .66)*.42+at("thin")*.16)).clamp(); n = noise(nt, q, 7., 6., .68); web = lace.step(.0, .20, 1., 0.)*.65+lace2.step(0, .16, 1, 0)*.45; sl = noise(nt, vm(nt, "ADD", vm(nt, "MULTIPLY", at("w0", 1), (7.5, .30, .42)), vm(nt, "SCALE", noise(nt, q, .9, 4., .55, 1), 1.6)), 1., 5., .62).step(.585, .70)*noise(nt, q, 1.7, 4.).step(.40, .62)*.66 if hero else 0.; f = (f0*1.05+sl+(web-.42)*1.0*f0.step(.02, .25)+(n-.5)*.9*f0.step(.03, .3)).step(.50, .82)
    st = noise(nt, vm(nt, "ADD", vm(nt, "MULTIPLY", at("w0", 1), (5.2, .42, .55)), vm(nt, "SCALE", noise(nt, q, .8, 3., .5, 1), 1.1)), 1., 7., .68).step(.30, .72) if hero else .5; thin = (at("thin")*(st*1.15+.30)).clamp() if hero else .25; deep = (.0012, .009, .017); teal = (.008, .085, .115); c = mix(nt, thin, deep, teal) if hero else (.003, .020, .046)
    bub = out(node(nt, "ShaderNodeTexVoronoi", {"Vector": q, "Scale": 46.}))
    if hero:                                                                    # foam = bubbles and torn lace: round holes of three sizes where the water looks through
        qh = vm(nt, "ADD", q, vm(nt, "SCALE", vm(nt, "SUBTRACT", noise(nt, q, 6., 3., .6, 1), (.5, .5, .5)), .16)); h1 = out(node(nt, "ShaderNodeTexVoronoi", {"Vector": qh, "Scale": 9.})); h2 = out(node(nt, "ShaderNodeTexVoronoi", {"Vector": qh, "Scale": 24.})); h3 = noise(nt, q, 3.1, 5., .6); f = (f-(h1.step(.40, .20)*.75+h2.step(.38, .20)*.55)*h3.step(.38, .60)).clamp()
        tip = at("tip"); tear = curve_value(nt, "tear", lambda f_: min(1, max(0, (f_-20)/19.)), -31, 50); er = (((tip-.42+tear*.46)*1.75).clamp()*1.25-noise(nt, q, 26., 3., .6)*1.05-.02).gt(0)      # the ends of the hooks are eaten away: only drops go on; as the wave falls the hooks tear up to the foot
    fc = mix(nt, noise(nt, q, 3., 5.).step(.3, .7), (.60, .70, .76), (.88, .92, .94))
    rip = noise(nt, q, 2.3, 7., .62)*1.+noise(nt, q, 13., 4., .55)*.16+(st*.38 if hero else 0.); hb = rip*(1-f*.7)+f*(n*.7+(1-bub)*.28)+f*.35
    bs = pbsdf(nt, Base_Color=mix(nt, f, c, fc), Roughness=f*.52+.035, IOR=1.333, Specular_IOR_Level=.5, Subsurface_Weight=f*.0, Normal=bump(nt, hb, .55, .10))
    tr = node(nt, "ShaderNodeBsdfTranslucent", {0: mix(nt, f, (.03, .34, .42), (.62, .78, .84))}); mx = node(nt, "ShaderNodeMixShader", {0: ((thin*.55+curve_value(nt, "glow", lambda f_: .045+.13*min(1, max(0, (f_-20)/14.)), -31, 50) if hero else .12)*(1-f*.45)+f*(.32 if hero else .14)), 1: bs.outputs[0], 2: tr.outputs[0]}); o = [x for x in nt.nodes if x.type == "OUTPUT_MATERIAL"][0]; last = mx.outputs[0]
    if ri is not None: eg_ = out(node(nt, "ShaderNodeLayerWeight", {0: .5, "Normal": bs.inputs["Normal"].links[0].from_socket}), 1).max(0); last = node(nt, "ShaderNodeAddShader", {0: last, 1: node(nt, "ShaderNodeEmission", {0: (.022, .50, .60, 1), 1: ri*(1-f)*(eg_*eg_*.20+at("thin")*st*.09+.012)}).outputs[0]}).outputs[0]
    if hero:                                                                    # thin water is clear: you see the golden frame through it; eaten tips are not there
        gl = node(nt, "ShaderNodeBsdfGlass", {0: (.55, .93, .95, 1), 1: .0, 2: 1.16, "Normal": bs.inputs["Normal"].links[0].from_socket}); m2 = node(nt, "ShaderNodeMixShader", {0: (thin.step(.45, 1.)*.62*(1-f)).clamp(), 1: last, 2: gl.outputs[0]}); tp = node(nt, "ShaderNodeBsdfTransparent"); m3 = node(nt, "ShaderNodeMixShader", {0: er, 1: m2.outputs[0], 2: tp.outputs[0]}); last = m3.outputs[0]
    nt.links.new(last, o.inputs[0]); return m
@cached
def m_foamdrop_old():
    m, nt = mat("foamdrop"); r = out(node(nt, "ShaderNodeObjectInfo"), 5) if False else .5; s = pbsdf(nt, Base_Color=(.86, .92, .95), Roughness=.28, IOR=1.33); t = node(nt, "ShaderNodeBsdfTranslucent", {0: (.75, .88, .94, 1)}); mx = node(nt, "ShaderNodeMixShader", {0: .35, 1: s.outputs[0], 2: t.outputs[0]}); o = [x for x in nt.nodes if x.type == "OUTPUT_MATERIAL"][0]; nt.links.new(mx.outputs[0], o.inputs[0]); return m
def m_foamdrop():
    n = P+"foamdrop"; m = bpy.data.materials.get(n)
    if m: return m
    m, nt = mat("foamdrop"); s = pbsdf(nt, Base_Color=(.86, .92, .95), Roughness=.20, IOR=1.33); t = node(nt, "ShaderNodeBsdfTranslucent", {0: (.80, .92, .97, 1)}); m1 = node(nt, "ShaderNodeMixShader", {0: .45, 1: s.outputs[0], 2: t.outputs[0]})
    # a cloud of points has ONE material in Cycles: which drops are clear water is an attribute of the drop (clr), not a second material
    gl = node(nt, "ShaderNodeBsdfGlass", {0: (.93, .975, 1., 1), 1: 0., 2: 1.333}); mx = node(nt, "ShaderNodeMixShader", {0: out(node(nt, "ShaderNodeAttribute", attribute_name="clr"), 2)*.97, 1: m1.outputs[0], 2: gl.outputs[0]}); o = [x for x in nt.nodes if x.type == "OUTPUT_MATERIAL"][0]; nt.links.new(mx.outputs[0], o.inputs[0]); m.name = n; return m
def sight_free(g, geo, num, ob, f0, f1, R=1.3, left=.12):
    """takes most of the drops away that fly between the lens and the object ob (frames f0..f1): on a dark even surface a loose group of white dots looks like writing.  num = fixed random number of the drop 0..1"""
    lc = lambda o_: (lambda n_: out(n_, [q_.name for q_ in n_.outputs].index("Location")))(node(g, "GeometryNodeObjectInfo", {"Object": o_}, transform_space="RELATIVE")); C_ = lc(bpy.context.scene.camera); A_ = vm(g, "SUBTRACT", vm(g, "ADD", lc(ob), (0, 0, .3)), C_); q_ = vm(g, "SUBTRACT", out(node(g, "GeometryNodeInputPosition")), C_); t = vm(g, "DOT_PRODUCT", q_, A_, o=1)/vm(g, "DOT_PRODUCT", A_, A_, o=1).max(.01); e = vm(g, "LENGTH", vm(g, "SUBTRACT", q_, vm(g, "SCALE", A_, t)), o=1)
    on = curve_value(g, "sight", lambda f: 1. if f0 <= f <= f1 else 0., f0-1, f1+1); de = node(g, "GeometryNodeDeleteGeometry", {0: geo}); put(g, (on*t.gt(0)*(t*-1+1.04).gt(0)*(t*R+.02-e).gt(0)*(num-left).gt(0)).gt(.5), de.inputs["Selection"]); return de.outputs[0]
def drop_skin(g, geo, clear=.0105, amax=.0062, px=.0014, vary=False):      # amax = biggest radius / distance to the lens
    """points: small ones are white foam, larger ones clear water"""
    cam = bpy.context.scene.camera
    if cam:                                                                     # nothing gets big in the lens: the radius stays below amax x distance, very near ones vanish
        oi = node(g, "GeometryNodeObjectInfo", {"Object": cam}, transform_space="RELATIVE"); ds = vm(g, "DISTANCE", out(node(g, "GeometryNodeInputPosition")), out(oi, [o.name for o in oi.outputs].index("Location")), o=1); sr = node(g, "GeometryNodeSetPointRadius"); g.links.new(geo, sr.inputs[0]); put(g, E(g, node(g, "GeometryNodeInputRadius").outputs[0]).min(ds*(amax if not vary else (lambda u: u*u*(u.max(0)._m("SQRT"))*.70+.16+u.gt(.985)*1.25 if vary is True else u*u*u*.62+.13+u.gt(.96)*1.1)((gattr(g, "rad")*61234.7)._m("FRACT") if vary is True else vary)*amax))*ds.step(.25, .6), sr.inputs["Radius"]); geo = sr.outputs[0]
    a = node(g, "GeometryNodeStoreNamedAttribute", {"Name": "clr"}, data_type="FLOAT", domain="POINT"); g.links.new(geo, a.inputs[0]); b = node(g, "GeometryNodeSetMaterial", {"Material": m_foamdrop()}); g.links.new(a.outputs[0], b.inputs[0]); r = E(g, node(g, "GeometryNodeInputRadius").outputs[0]); ck = r.gt(clear) if not cam else r.gt(clear).max((r-ds*px).gt(0)).max((ds*-1+3.).gt(0)); ck = ck if vary is False or vary is True else ck.max((vary*7.31)._m("FRACT").gt(.36)*.80); put(g, ck, [i for i in a.inputs if i.name == "Value" and i.enabled][0]); return b.outputs[0]      # more than two pixels: clear water, not polystyrene
@cached
def m_drop():
    """a single clear drop of water, close to the lens: a real lens"""
    m, nt = mat("drop"); g = node(nt, "ShaderNodeBsdfGlass", {0: (.93, .975, 1., 1), 1: 0., 2: 1.333}); node(nt, "ShaderNodeOutputMaterial", {0: g.outputs[0]}); return m

def foam_tex(nt, q, s, off=(0, 0, 0), k=.35):
    """baked foam (made by WAVE, tex/foam8.png), s = metres per tile.  -> lace (even 0..1: foam where lace > 1-cover), bubbles, streaks"""
    t = node(nt, "ShaderNodeTexImage", {0: vm(nt, "ADD", vm(nt, "SCALE", q, 1./s), off)}, projection="BOX", projection_blend=k); t.image = img(TEX+"foam8.png", True); c = node(nt, "ShaderNodeSeparateColor", {0: t.outputs[0]}); return out(c, 0), out(c, 1), out(c, 2)
@cached
def m_claw():
    """Hokusai's hooks: white foam with a fine net, you see teal water through its holes; strands along the hook; the last quarter is eaten away to nothing (there the drops take over)"""
    m, nt = mat("claw"); at = lambda n, k=2: out(node(nt, "ShaderNodeAttribute", attribute_name=n), k); q = at("w0", 1); fo, u, th = at("foam"), at("tip"), at("thin")
    q = vm(nt, "ADD", q, vm(nt, "SCALE", vm(nt, "SUBTRACT", noise(nt, q, 5., 3., .5, 1), (.5, .5, .5)), .05)); a, b, c = foam_tex(nt, q, 1.05), foam_tex(nt, q, .34, (.37, .11, .2)), foam_tex(nt, q, .12, (.17, .61, .4)); lace = a[0]*.40+b[0]*.36+c[0]*.24; bub = a[1]*.25+b[1]*.40+c[1]*.35; rg = (1-(th-.25-u*.75)*5.).clamp()      # rg: 1 on the ridges of the twisted strands, 0 in the grooves between them
    ed = lace-(.80-rg*.48-u*.10-(fo-.5).max(0)*.10); f = (ed*7.+.5).clamp(); body = (ed*2.4+.30).clamp(); fc = mix(nt, bub.step(.25, .66), (.34, .55, .63), (.92, .962, .98)); fc = mix(nt, rg.step(.02, .62), vm(nt, "MULTIPLY", fc, (.38, .66, .74)), fc)
    nm = bump(nt, (bub*.6+lace*.5)*(f*.8+.2)+f*.35, .80, .014); bs = pbsdf(nt, Base_Color=mix(nt, f, (.004, .055, .078), fc), Roughness=f*.58+.03, IOR=1.333, Specular_IOR_Level=.5, Normal=nm); tr = node(nt, "ShaderNodeBsdfTranslucent", {0: mix(nt, f, (.04, .40, .50), mix(nt, body, (.42, .78, .86), (.84, .93, .96))), "Normal": nm}); mx = node(nt, "ShaderNodeMixShader", {0: .42, 1: bs.outputs[0], 2: tr.outputs[0]})
    tear = curve_value(nt, "tear", lambda f_: min(1, max(0, (f_-22)/20.)), -31, 50); thr = ((u-.40)*1.72).max(0)+tear*.55; er = (thr*1.25-rg*.95-(b[0]*.6+c[0]*.4-.5)*.42-.20).gt(0); tp = node(nt, "ShaderNodeBsdfTransparent"); m3 = node(nt, "ShaderNodeMixShader", {0: er, 1: mx.outputs[0], 2: tp.outputs[0]}); node(nt, "ShaderNodeOutputMaterial", {0: m3.outputs[0]}); return m      # towards the tip only the ridges are left: threads, then drops
@cached
def m_flood():
    """the running water of the simulation: clear and glossy, you see the floor through it where it is shallow, blue-green where it is deep, foam as thin lace.  attributes foam (0..1), depth (m), flow (vector that runs with the water)"""
    m, nt = mat("flood"); at = lambda n, k=2: out(node(nt, "ShaderNodeAttribute", attribute_name=n), k); q = at("flow", 1); f0 = at("foam"); dp = at("depth"); w1 = vm(nt, "SCALE", vm(nt, "SUBTRACT", noise(nt, q, 1.3, 5., .62, 1), (.5, .5, .5)), 1.3); qq = vm(nt, "ADD", vm(nt, "ADD", q, w1), vm(nt, "SCALE", vm(nt, "SUBTRACT", noise(nt, q, 5.5, 3., .6, 1), (.5, .5, .5)), .42)); br = noise(nt, q, 1.9, 4., .65).step(.38, .66)
    d1 = out(node(nt, "ShaderNodeTexVoronoi", {"Vector": qq, "Scale": 1.5}, feature="DISTANCE_TO_EDGE")); d2 = out(node(nt, "ShaderNodeTexVoronoi", {"Vector": qq, "Scale": 5.2}, feature="DISTANCE_TO_EDGE")); n = noise(nt, q, 9., 6., .68); a = (f0 if FOAMUP is None else f0+curve_value(nt, "foamup", lambda f_: float(np.interp(f_, [k_[0] for k_ in FOAMUP], [k_[1] for k_ in FOAMUP])), FOAMUP[0][0]-1, FOAMUP[-1][0]+1)*(br*.8+.2)).step(.28, .95); lw = (a*a*.20+a*.030)*br
    l1 = ((lw-d1)*14+(n-.5)*1.3).clamp(); l2 = ((lw*1.05-d2)*9+(n-.5)*1.4).clamp()*a.step(.25, .8); T1, T2, T3 = foam_tex(nt, qq, 6.5), foam_tex(nt, q, 2.2, (.37, .11, .2)), foam_tex(nt, q, .70, (.17, .61, .4)); la = T1[0]*.50+T2[0]*.32+T3[0]*.18; cv = a*.54*(br*.75+.25)+a.step(.88, 1.)*.10; f = ((la-(1-cv))*9.+.5).clamp()*cv.step(.03, .12)
    k = 1-(dp.max(0)*-.75).exp(); tl = noise(nt, q, .5, 4.).step(.3, .75); body = mix(nt, tl, (.0010, .0085, .0125), (.0032, .030, .038)); bu = T1[1]*.25+T2[1]*.40+T3[1]*.35; fc = mix(nt, bu.step(.22, .72), (.13, .27, .33), (.66, .73, .75)); rip = noise(nt, q, 2.2, 3., .50)+noise(nt, q, 8., 3., .50)*.20; nm = bump(nt, rip*(1-f*.6)+f*(.35+bu*.6), .42, .075)
    hg = curve_value(nt, "hitglow", lambda f_: min(1, max(0, (f_-32)/3.))*min(1, max(0, (50-f_)/3.)), 30, 57) if SKIN is None else curve_value(nt, "hitglow", lambda f_: float(np.interp(f_, [k_[0] for k_ in SKIN], [k_[1] for k_ in SKIN])), SKIN[0][0]-1, SKIN[-1][0]+1); body = body if SKIN is None else vm(nt, "ADD", body, vm(nt, "SCALE", (.012, .070, .080), hg))      # storm: the water takes the light of the stars and the roof
    deep = pbsdf(nt, Base_Color=mix(nt, f, body, fc), Roughness=f*.5+.02, IOR=1.333, Specular_IOR_Level=.5, Normal=nm); tr = node(nt, "ShaderNodeBsdfTranslucent", {0: mix(nt, f, mix(nt, hg, (.02, .24, .28), (.16, .38, .43)), mix(nt, bu.step(.22, .72), (.16, .42, .48), (.52, .68, .72)))}); b1 = node(nt, "ShaderNodeMixShader", {0: .045+f*.255+hg*.36*(1-f), 1: deep.outputs[0], 2: tr.outputs[0]})
    gl = node(nt, "ShaderNodeBsdfGlass", {0: (.72, .93, .94, 1), 1: .0, 2: 1.18, "Normal": nm});
    if SKIN is not None: eg = out(node(nt, "ShaderNodeLayerWeight", {0: .5, "Normal": nm}), 1).max(0); b1 = node(nt, "ShaderNodeAddShader", {0: b1.outputs[0], 1: node(nt, "ShaderNodeEmission", {0: (.022, .50, .60, 1), 1: hg*hg*(1-f)*(eg*eg._m("SQRT")*.24+.030)}).outputs[0]})      # light that comes through where the water is thin
    mx = node(nt, "ShaderNodeMixShader", {0: (k.max(f)).clamp(), 1: gl.outputs[0], 2: b1.outputs[0]}); o = [x for x in nt.nodes if x.type == "OUTPUT_MATERIAL"][0]; nt.links.new(mx.outputs[0], o.inputs[0]); return m
FALLS = [(-6.35, .40), (-5.05, 1.75), (-3.05, .30), (-1.55, 2.15), (.45, .28), (1.25, .40), (3.0, 2.0), (4.95, .32), (6.2, .95)]      # the separate waterfalls over the golden rim: middle, width
def fall_mask(x):
    x = np.asarray(x, float); x = x+.10*np.sin(x*7.3)+.05*np.sin(x*17.); return np.max([np.exp(-(np.abs(x-c)/(w*.52))**5) for c, w in FALLS], 0)
def add_skirt(c, last=46, n=(700, 90)):
    """the water that pours over the golden rim down to the floor: hangs on the lower edge of the hero wave, torn into threads"""
    M = maps(); D = M["front"][-1]; xs = np.linspace(-6.95, 6.95, n[0]); D0 = np.interp((xs+7)/14*len(D), np.arange(len(D)), D); D0 = np.convolve(np.pad(D0, 30, "edge"), np.ones(61)/61, "valid"); v = np.linspace(0, 1, n[1]); L_ = []
    for ly, (off, sd) in enumerate(((.0, 0.), (.55, 7.))):
        X, V_ = np.meshgrid(xs, v, indexing="ij"); L_.append(np.stack([X, np.broadcast_to(D0[:, None]*(1-off*.6), X.shape)+.0, V_+0*X, np.full(X.shape, sd)], -1).reshape(-1, 4))
    A = np.concatenate(L_).astype(np.float32); G_ = frame._grid(n[0], n[1]); F = np.r_[G_, G_+n[0]*n[1]]; me = frame._to_mesh(P+"skirt", A[:, :3], F, np.zeros(len(A)), [m_water("hero")]); me.attributes.remove(me.attributes["cav"]); me.attributes.new("sv", "FLOAT_VECTOR", "POINT").data.foreach_set("vector", A[:, :3].ravel()); me.attributes.new("sd", "FLOAT", "POINT").data.foreach_set("value", A[:, 3].copy()); me.attributes.new("gp", "FLOAT", "POINT").data.foreach_set("value", fall_mask(A[:, 0]).astype(np.float32))
    o = obj(P+"skirt", me, c); g, gi, go = _gn(P+"skirt"); sv = gattr(g, "sv", "FLOAT_VECTOR"); x, d, v = xyz(g, sv); sd = gattr(g, "sd"); t = E(g, node(g, "GeometryNodeInputSceneTime").outputs["Seconds"]); q = vec(g, x*1.5+sd, v*.55-t*1.15, sd); n1 = noise(g, q, 1.5, 5., .6); n2 = noise(g, vec(g, x*3.1+sd, v*.9-t*2.3, sd), 1.3, 6., .66); n3 = noise(g, vec(g, x*9.+sd, v*.8-t*2.6, sd), 1.4, 5., .62); stq = n1*.30+n2*.40+n3*.38+v*.16
    y = d+.05+(v+.0001).sqrt()*.55*(.4+1.1*n1)+(n2-.5)*.32*v.step(0, .3); z = WB+.06-v*(WB+.35); w0 = vec(g, x+(n2-.5)*.18*v, y, z); p, G, T = flight(g, w0); fall = curve_value(g, "pour", lambda f: min(1., max(0., (f+16)/14.))**2*1.05, -30, 2)
    sp = node(g, "GeometryNodeSetPosition"); g.links.new(gi.outputs[0], sp.inputs[0]); put(g, p, sp.inputs["Position"]); last_ = sp.outputs[0]
    for nm_, val, ty in (("w0", vec(g, x, v*2.4-t*3.4, sd), "FLOAT_VECTOR"), ("foam", (stq.step(.46, .70)*.80+v.step(.12, .75)*.38+v.step(.10, 0.)*.40-.04).clamp(), "FLOAT"), ("thin", (n1*1.0+.28).clamp(), "FLOAT")):
        sa = node(g, "GeometryNodeStoreNamedAttribute", {"Name": nm_}, data_type=ty, domain="POINT"); g.links.new(last_, sa.inputs[0]); put(g, val, [i for i in sa.inputs if i.name == "Value" and i.enabled][0]); last_ = sa.outputs[0]
    de = node(g, "GeometryNodeDeleteGeometry", {0: last_}); gp = gattr(g, "gp"); hole = (stq-(.28+v*.36)-(1-gp)*.13*(v+(n2-.5)*.5).step(.10, .42)); o1 = node(g, "FunctionNodeBooleanMath", operation="OR"); put(g, (hole*-1).gt(0), o1.inputs[0]); put(g, (v-fall).gt(0), o1.inputs[1]); g.links.new(o1.outputs[0], de.inputs["Selection"]); ss = node(g, "GeometryNodeSetShadeSmooth"); g.links.new(de.outputs[0], ss.inputs[0]); g.links.new(ss.outputs[0], go.inputs[0]); o.modifiers.new("pour", "NODES").node_group = g
    for f, h in ((-31, True), (-16, False), (last, False), (last+1, True)): o.hide_render = o.hide_viewport = h; o.keyframe_insert("hide_render", frame=f); o.keyframe_insert("hide_viewport", frame=f)
    gate.set_interp(o, "CONSTANT"); return o, xs, D0
def _gn(name): g = bpy.data.node_groups.new(name, "GeometryNodeTree"); g.is_modifier = True; [g.interface.new_socket("Geometry", in_out=io, socket_type="NodeSocketGeometry") for io in ("INPUT", "OUTPUT")]; return g, node(g, "NodeGroupInput"), node(g, "NodeGroupOutput")
def gattr(g, n, t="FLOAT"): return out(node(g, "GeometryNodeInputNamedAttribute", {"Name": n}, data_type=t))
def curve_value(g, name, fn, f0, f1):
    """a Value node with one key per frame"""
    n = g.nodes.new("ShaderNodeValue"); n.name = n.label = name
    for f in range(f0, f1+1): n.outputs[0].default_value = fn(f); n.outputs[0].keyframe_insert("default_value", frame=f)
    gate.set_interp(g, "LINEAR", 'nodes["%s"]' % name); return E(g, n.outputs[0])
def flight(g, w0, jit=None, growf=None, tauf=None, fr=(-30, 60)):
    """wall coordinates (x, depth, z) -> place in the hall: growth out of the picture, then free fall with the toppling speed the simulation starts with"""
    G = curve_value(g, "grow", growf or grow, *((-30, 3) if growf is None else fr)); T = curve_value(g, "tau", tauf or tau, *((0, 60) if tauf is None else fr)); x, D, z = xyz(g, w0); d = D*G; s = d*FL+1
    X = (x-R0[0])*s+R0[0]; Z = (z-R0[1])*s+R0[1]; vx = d*.10; vy = (Z-2.5).max(0)*-OM-1; vz = d*UP; p = vec(g, X+vx*T, vy*T-d, Z+vz*T-(T*T)*(GRAV/2))
    if jit is not None: p = vm(g, "ADD", p, vm(g, "SCALE", jit, T+(1-G)*.0))
    return p, G, T
def crown(fr, dist): return 1-.86*np.clip((fr-5.5)/2., 0, 1)*np.clip((dist-7)/12., 0, 1)      # inside the crest the dark striped water shows between the hooks, as in the print
def wave_mesh(step=1):
    M = maps(); sea, foam, fr, bk, dist = [M[k][::step, ::step] for k in ("sea", "foam", "front", "back", "dist")]; H, W = sea.shape; px = WO/W; hh = WH
    import hall_claws; R_ = getattr(hall_claws, "ROOTS", None)
    if R_ is not None:                                                          # foam round the feet of the hooks, drawn out downwards like torn lace
        cr = crown(fr, dist); foam = foam.astype(np.float32).copy()
        for x, D_, z, L in R_:
            cx, cy, s_ = (x+WO/2)/px, (Z0+hh-z)/(hh/H), (.10+.17*L)/px; r_ = int(s_*2.6); y0, y1, x0, x1 = max(0, int(cy)-r_), min(H, int(cy)+2*r_), max(0, int(cx)-r_), min(W, int(cx)+r_)
            if y1 <= y0 or x1 <= x0: continue
            yy, xx = np.mgrid[y0:y1, x0:x1]; dy = yy-cy; e = np.exp(-(((xx-cx)/s_)**2+(np.where(dy > 0, dy/1.9, dy)/s_)**2)); foam[y0:y1, x0:x1] = np.maximum(foam[y0:y1, x0:x1], (.40+.52*min(1, max(0, (L-.45)/.8)))*e*(.22+.78*cr[y0:y1, x0:x1]))
    ys, xs = np.nonzero(sea); idx = -np.ones(sea.shape, np.int64); idx[ys, xs] = np.arange(len(ys)); q = lambda I: (I[:-1, :-1] >= 0) & (I[1:, :-1] >= 0) & (I[:-1, 1:] >= 0) & (I[1:, 1:] >= 0)
    def faces(I, flip): k = q(I); a, b, c, d = I[:-1, :-1][k], I[1:, :-1][k], I[1:, 1:][k], I[:-1, 1:][k]; return np.stack([a, b, c, d] if not flip else [d, c, b, a], 1)
    X = -WO/2+(xs+.5)*px; Z = Z0+hh-(ys+.5)*(hh/H); D = fr[ys, xs]; F = faces(idx, False); n = len(ys); fm = foam[ys, xs]; th = np.clip(1-dist[ys, xs]*step/170., 0, 1)*np.clip((D-3.)/4, 0, 1)*.8+.10
    free = sea & (bk > .06); y2, x2 = np.nonzero(free); I2 = -np.ones(sea.shape, np.int64); I2[y2, x2] = np.arange(len(y2))+n; F2 = faces(I2, True); X = np.r_[X, -WO/2+(x2+.5)*px]; Z = np.r_[Z, Z0+hh-(y2+.5)*(hh/H)]; D = np.r_[D, bk[y2, x2]]; fm = np.r_[fm, foam[y2, x2]*.9]; th = np.r_[th, np.full(len(y2), .5)]
    w0 = np.stack([X, D, Z], 1).astype(np.float32); me = frame._to_mesh(P+"wave", w0, np.r_[F, F2], np.zeros(len(w0)), [m_water("hero")]); me.attributes.remove(me.attributes["cav"]); me.attributes.new("w0", "FLOAT_VECTOR", "POINT").data.foreach_set("vector", w0.ravel()); me.attributes.new("foam", "FLOAT", "POINT").data.foreach_set("value", fm.astype(np.float32)); me.attributes.new("thin", "FLOAT", "POINT").data.foreach_set("value", th.astype(np.float32)); return me
def claw_mesh():
    """the free hooks at the front edge (hall_claws.py)"""
    import hall_claws; w0, f, fo, th, tips, n = hall_claws.build(M=maps()); me = frame._to_mesh(P+"claws", w0, f, np.zeros(len(w0)), [m_claw()]); me.attributes.remove(me.attributes["cav"]); me.attributes.new("w0", "FLOAT_VECTOR", "POINT").data.foreach_set("vector", w0.ravel()); me.attributes.new("foam", "FLOAT", "POINT").data.foreach_set("value", fo); me.attributes.new("thin", "FLOAT", "POINT").data.foreach_set("value", th); me.attributes.new("tip", "FLOAT", "POINT").data.foreach_set("value", hall_claws.TIPU); return me, w0, fo, tips
def foam_points(n=750_000, spray=350_000, seed=1, claws=None, nc=900_000):
    """drops of foam on the white parts, most of them on the claws and along their edges, and loose drops round the claws"""
    M = maps(); sea, foam, fr, bk, dist, line = [M[k] for k in ("sea", "foam", "front", "back", "dist", "line")]; H, W = sea.shape; r = np.random.default_rng(seed); gy, gx = np.gradient(fr/(WO/W)); area = np.sqrt(1+gx**2+gy**2).clip(1, 6)*(1+FL*fr)**2
    w = np.where(sea, np.clip(foam-.12, 0, 1)*area*(.35+1.8*np.exp(-dist/14.)+.8*np.clip((fr-5)/6, 0, 1)), 0).ravel(); c = np.cumsum(w); k = np.searchsorted(c, r.random(n)*c[-1]); y, x = k//W, k % W; fx = x+r.random(n)-.5; fy = y+r.random(n)-.5; D = fr[y, x]+np.abs(r.normal(0, .035, n))-.012; rad = .0045+.0085*r.random(n)**2.5+.016*(r.random(n) < .03)*r.random(n)
    # loose spray: thrown off the claws, outside the silhouette and in front of it
    e = np.where(sea & (dist < 26) & (fr > 4.5), 1., 0).ravel(); c = np.cumsum(e); k = np.searchsorted(c, r.random(spray)*c[-1]); y2, x2 = k//W, k % W; sp = r.random(spray)**2.2; fx2 = x2+r.normal(0, 1, spray)*sp*95+sp*25; fy2 = y2+r.normal(0, 1, spray)*sp*70+sp*45; D2 = fr[y2, x2]+r.normal(0, 1, spray)*sp*1.0; rad2 = .0016+.006*r.random(spray)**5+.016*(r.random(spray) < .004)*r.random(spray)
    fx, fy, D, rad = np.r_[fx, fx2], np.r_[fy, fy2], np.r_[D, D2], np.r_[rad, rad2]; w0 = np.stack([-WO/2+(fx+.5)*WO/W, np.maximum(.02, D), Z0+WH-(fy+.5)*WH/H], 1).astype(np.float32); J = r.normal(0, 1, (len(fx), 3))*np.r_[np.full(n, .025), .10+.55*sp][:, None]
    if claws:                                                                  # beads on the hooks and strings of drops that fall off their tips
        import hall_claws as hc; cw, cf, tips = claws; a, ra, ja = hc.points(nc); TP = np.array([q[0] for q in tips]); TT = np.array([q[1] for q in tips]); m2 = 320_000; i = r.integers(0, len(TP), m2); u = r.random(m2)**1.25; b = TP[i]+TT[i]*(u*.8)[:, None]*r.uniform(.2, 1, m2)[:, None]+np.array([0, 0, -1.])*(1.9*u**2)[:, None]+r.normal(0, 1, (m2, 3))*(.012+.15*u**1.5)[:, None]; b[:, 1] = np.minimum(b[:, 1], -.05); rb = .0022+.012*r.random(m2)**5
        w0 = np.r_[w0, a, hc.to_wall(b)].astype(np.float32); rad = np.r_[rad, ra, rb]; J = np.r_[J, ja, r.normal(0, .25, (m2, 3))]
    me = bpy.data.meshes.new(P+"foam"); me.vertices.add(len(w0)); me.vertices.foreach_set("co", w0.ravel()); me.attributes.new("rad", "FLOAT", "POINT").data.foreach_set("value", rad.astype(np.float32)); me.attributes.new("jit", "FLOAT_VECTOR", "POINT").data.foreach_set("vector", J.astype(np.float32).ravel()); me.materials.append(m_foamdrop()); return me
_WAVES = {}
def add_wave(c, step=1, n=750_000, spray=350_000, last=42, growf=None, tauf=None, fr=(-30, 60), spans=None, nc=900_000):
    """-> objects: water, foam"""
    kd = (step, n, spray, nc); D_ = _WAVES.get(kd)                              # the same water may be used twice (storm): one copy in memory
    if D_ is None: cm, cw, cf, tips = claw_mesh(); D_ = _WAVES[kd] = (cm, wave_mesh(step), foam_points(n, spray, 1, (cw, cf, tips), nc))
    cm = D_[0]; a = obj(P+"wave", D_[1], c); a2 = obj(P+"claws", cm, c) if not os.environ.get("NOCLAWS") else None; g, gi, go = _gn(P+"wave_fly"); p, G, T = flight(g, gattr(g, "w0", "FLOAT_VECTOR"), None, growf, tauf, fr); st = node(g, "GeometryNodeSetPosition"); g.links.new(gi.outputs[0], st.inputs[0]); put(g, p, st.inputs["Position"]); g.links.new(st.outputs[0], go.inputs[0]); a.modifiers.new("fly", "NODES").node_group = g; (a2.modifiers.new("fly", "NODES") if a2 else a.modifiers[0]).node_group = g
    b = obj(P+"wavefoam", D_[2], c); g, gi, go = _gn(P+"foam_fly"); p, G, T = flight(g, out(node(g, "GeometryNodeInputPosition")), gattr(g, "jit", "FLOAT_VECTOR"), growf, tauf, fr); st = node(g, "GeometryNodeSetPosition"); g.links.new(gi.outputs[0], st.inputs[0]); put(g, p, st.inputs["Position"]); mp = node(g, "GeometryNodeMeshToPoints"); g.links.new(st.outputs[0], mp.inputs["Mesh"]); put(g, gattr(g, "rad")*(G*.75+.25), mp.inputs["Radius"]); g.links.new(drop_skin(g, mp.outputs[0], .0175, amax=.0036, px=.0022), go.inputs[0]); b.modifiers.new("fly", "NODES").node_group = g
    for o in [o for o in (a, a2, b) if o]:
        for f, h in (((-31, True), (-24, False), (last, False), (last+1, True)) if spans is None else ((spans[0]-1, True), (spans[0], False), (spans[1], False), (spans[1]+1, True))): o.hide_render = o.hide_viewport = h; o.keyframe_insert("hide_render", frame=f); o.keyframe_insert("hide_viewport", frame=f)
        gate.set_interp(o, "CONSTANT")
    return a, b, a2
