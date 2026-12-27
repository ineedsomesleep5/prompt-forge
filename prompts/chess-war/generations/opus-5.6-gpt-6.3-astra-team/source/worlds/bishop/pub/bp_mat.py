"""BISHOP world: all shaders. Everything is noise-free on purpose: opaque glass that glows, distance haze in the shader, no volumes."""
import bpy, math, sys
sys.path.append(r"{{FOLDER}}\shared")
from gate import E, put, node, out, vec, vm, keyed, xyz
from bp_time import *
SUN = np.array([-.22, .40, 1.]); SUN = SUN/np.linalg.norm(SUN)
PAL = [  # emerald, violet, ruby: ring 0 (inside), 1, 2a, 2b, small accent, shaft
    [(.0, .26, .17), (.004, .60, .17), (.02, .80, .16), (.38, .62, .02), (1., .42, .02), (.0, .42, .22)],
    [(.05, .03, .60), (.30, .02, .85), (.62, .03, .66), (.16, .05, .95), (1., .10, .42), (.22, .03, .75)],
    [(.42, .0, .015), (.88, .008, .035), (1., .055, .01), (.95, .20, .008), (1., .52, .04), (.75, .01, .05)]]
def tree_pal(ci, ri): return (ri+ci) % 3

def mat(name):
    m = bpy.data.materials.get(name)
    if m: bpy.data.materials.remove(m)
    m = bpy.data.materials.new(name); m.use_nodes = True; m.node_tree.nodes.clear(); m.cycles.emission_sampling = "NONE"; return m, m.node_tree
def attr(nt, name, inst=True, o=2): return out(node(nt, "ShaderNodeAttribute", attribute_type="INSTANCER" if inst else "GEOMETRY", attribute_name=name), o)      # o: 0 color, 1 vector, 2 fac
def mixc(nt, f, a, b):
    n = nt.nodes.new("ShaderNodeMix"); n.data_type = "RGBA"; put(nt, f, n.inputs[0])
    for i, v in ((6, a), (7, b)): put(nt, v if not isinstance(v, tuple) else (*v[:3], 1.), n.inputs[i])
    return E(nt, n.outputs[2])
def noise(nt, v, scale, detail=2., rough=.5, col=False, dist=0.): return out(node(nt, "ShaderNodeTexNoise", {"Vector": v, "Scale": scale, "Detail": detail, "Roughness": rough, "Distortion": dist}), 1 if col else 0)
def white(nt, *v): return out(node(nt, "ShaderNodeTexWhiteNoise", {"Vector": vec(nt, *(list(v)+[0]*(3-len(v))))}, noise_dimensions="3D"), 0)
def scale(nt, v, k): return vm(nt, "SCALE", v, k)
def addv(nt, *a):
    r = a[0]
    for b in a[1:]: r = vm(nt, "ADD", r, b)
    return r
def floor_(e): return e._m("FLOOR")
def fract(e): return e._m("FRACT")
def pos(nt): return out(node(nt, "ShaderNodeNewGeometry"), 0)

BLADE = None                                                  # the empty: local z = distance to the blade
def state(nt):
    """one shared group with everything that changes in time"""
    g = bpy.data.node_groups.get("BP_state")
    if g is None:
        g = bpy.data.node_groups.new("BP_state", "ShaderNodeTree"); names = ("Light", "Far", "Line", "Near", "Cut", "Hot", "Lava", "Slash", "SlashX", "Birds")
        for n in names: g.interface.new_socket(n, in_out="OUTPUT", socket_type="NodeSocketFloat")
        g.interface.new_socket("Fog", in_out="OUTPUT", socket_type="NodeSocketFloat"); g.interface.new_socket("FogCol", in_out="OUTPUT", socket_type="NodeSocketColor")
        go = g.nodes.new("NodeGroupOutput"); P = pos(g); x, y, z = xyz(g, P)
        yw = keyed(g, "wave", [(F_OFF0, 12*D), (F_OFF1, -9*D)], "LINEAR"); yb = floor_((y+H)/D)*D; L = (yw-yb).step(-6, 6)
        far = keyed(g, "far", [(F_OFF0-1, 1.), (F_OFF0+9, .0)]); dark = keyed(g, "darkfloor", [(F_OFF1, .055), (F_BLADE+2, .030), (F_CUT, .020), (F_CUT+3, .05), (F_THUD, .05), (F_ROOK, .055), (F_TOP, .055), (F_TOP+20, .060), (F_HIT+2, .07), (F_HIT+14, .34), (F_HIT+40, .60)])
        I = keyed(g, "blade", [(F_BLADE-1, 0.), (F_BLADE+1, 1.), (F_CUT-1, 1.), (F_CUT, 2.4), (F_CUT+3, 0.)], "LINEAR"); R = keyed(g, "bladeR", [(F_BLADE-1, 0.), (F_BLADE+1, 9.), (F_BLADE+9, 160.), (F_BLADE+10, 900.)], "LINEAR")
        lo = out(node(g, "ShaderNodeTexCoord", object=BLADE), 3); lx, ly, lz = xyz(g, lo); d = lz.abs(); dist = out(node(g, "ShaderNodeCameraData"), 2); w = (dist*.00125).max(.035); fr = (R-vm(g, "LENGTH", vec(g, lx, ly, 0), o=1)).step(0, 6)
        line = (((d/w)**2.)*-1).exp()*I*fr; near = ((d*-1/1.8).exp()*1.15+(d*-1/9.).exp()*.30)*I*fr
        rr = vm(g, "LENGTH", vec(g, x, y, 0), o=1); ring = None
        for i, (f0, w_, k_) in enumerate(((F_THUD, 10., .95), (F_HIT, 9., 1.1))):
            Rk = keyed(g, "shockR%d" % i, [(f0-1, 0.), (f0+26, 210.)], "LINEAR"); Ik = keyed(g, "shockI%d" % i, [(f0-1, 0.), (f0, k_), (f0+14, k_*.8), (f0+26, 0.)], "LINEAR"); q = (rr-Rk)*(1/w_); q = (q*q*-1).exp()*Ik; ring = q if ring is None else ring.max(q)
        put(g, L.max(dark).max(ring), go.inputs["Light"]); put(g, far, go.inputs["Far"]); put(g, line, go.inputs["Line"]); put(g, near, go.inputs["Near"])
        put(g, keyed(g, "cut", [(F_CUT-1, 0.), (F_CUT, 1.), (F_THUD-2, 1.0), (F_THUD, 2.3), (F_THUD+3, .8), (F_ROOK, .42), (F_ROOK+8, .30), (F_TOP, .22), (F_HIT, .20)]), go.inputs["Cut"]); put(g, keyed(g, "hot", [(F_CUT-1, 0.), (F_CUT, 1.), (F_CUT+5, .26), (F_CUT+12, .03), (F_THUD, .0), (F_ROOK, .0), (F_TOP, 0.)]), go.inputs["Hot"])
        lava = keyed(g, "lava", [(F_TOP, 0.), (F_TOP+14, .35), (F_TOP+34, 1.), (F_HIT, 1.), (F_HIT+22, .25), (X_OUT-6, .0)]); put(g, lava, go.inputs["Lava"])
        put(g, keyed(g, "slash", [(F_ROOK-1, 0.), (F_ROOK, 1.), (F_ROOK2, 1.), (F_ROOK2+6, .86), (F_TOP-1, .84), (F_TOP+3, 1.), (F_TOP+14, .62), (F_TOP+30, .5)], "LINEAR"), go.inputs["Slash"]); put(g, keyed(g, "slashx", [(F_ROOK-1, 16.), (F_ROOK2, -18.)], "LINEAR"), go.inputs["SlashX"])
        put(g, keyed(g, "birds", [(F_HIT, 0.), (F_HIT+6, 1.)]), go.inputs["Birds"])
        PF = vm(g, "ADD", P, scale(g, out(node(g, "ShaderNodeNewGeometry"), 4), (dist-70).max(0))); low = (z.max(0)*(-1/6.)).exp()*1.5+1; put(g, 1-((dist-22).max(0)*low*-1/keyed(g, "foglen", [(F_OFF0-20, 520.), (F_OFF0, 330.), (F_OFF1, 210.), (F_HIT+6, 260.), (F_HIT+18, 1500.)])).exp(), go.inputs["Fog"])
        w1, w2 = noise(g, scale(g, PF, 1/70.), 1.3, 2.), noise(g, vm(g, "ADD", scale(g, PF, 1/85.), (7., 3., 1.)), 1.2, 2.); mist = mixc(g, w2.step(.46, .60), mixc(g, w1.step(.42, .58), (.012, .115, .085), (.055, .030, .19)), (.15, .014, .040))
        c = addv(g, mixc(g, far, (.0022, .0030, .0085), (.13, .090, .043)), scale(g, mist, far*.45+keyed(g, "mistk", [(F_OFF1, .06), (F_BLADE+6, .10), (F_CUT, .36), (F_THUD, .30), (F_TOP, .13), (F_HIT, .10), (F_HIT+16, 0.)]))); c = addv(g, c, scale(g, (.020, .024, .085), keyed(g, "night", [(F_HIT+15, 0.), (F_HIT+28, 1.)]))); put(g, addv(g, c, scale(g, (.046, .0040, .0016), lava*keyed(g, "lavafog", [(F_HIT, 1.), (F_HIT+20, .1)]))), go.inputs["FogCol"])
    n = nt.nodes.new("ShaderNodeGroup"); n.node_tree = g; return {o.name: E(nt, o) for o in n.outputs}
def fogmix(nt, sh, st, k=1.):
    m = nt.nodes.new("ShaderNodeMixShader"); em = node(nt, "ShaderNodeEmission", {0: st["FogCol"], 1: 1.}); put(nt, st["Fog"]*k, m.inputs[0]); nt.links.new(sh, m.inputs[1]); nt.links.new(em.outputs[0], m.inputs[2]); return m.outputs[0]
def finish(m, nt, st, col, em, rough=.1, metal=0., nrm=None, glass=None, edge=True, ior=1.5, k=1., lavag=.27, lg=None, trans=0.):
    """principled + the blade's line and its glow in the glass + the glowing edge of the cut + haze"""
    W = (1., .97, .90); tot = [em] if em is not None else []
    tot.append(scale(nt, W, st["Line"]*7)); g = glass if glass is not None else col; g = g[:3] if isinstance(g, tuple) else g; col = (*col[:3], 1.) if isinstance(col, tuple) else col
    if g is not None:
        gg = vm(nt, "ADD", vm(nt, "MULTIPLY", g, g), scale(nt, g, .25)); tot.append(scale(nt, gg if lg is None else addv(nt, scale(nt, gg, .55), scale(nt, lg, 1.1)), st["Near"]*1.7))
    if g is not None and lavag:
        px, py, pz = xyz(nt, pos(nt)); d2 = ((px+14)*(px+14)+(py+6)*(py+6)+(pz-7)*(pz-7))*(1/420.)
        tot.append(scale(nt, vm(nt, "ADD", vm(nt, "MULTIPLY", lg if lg is not None else g, (1.4, .36, .12)), scale(nt, lg if lg is not None else g, .06)), st["Lava"]*((1+d2)**-1.)*lavag))
    if edge:
        cd = attr(nt, "cd", False).abs(); dist = out(node(nt, "ShaderNodeCameraData"), 2); w = (dist*.0011).max(.05); ln = (((cd/w)**2.)*-1).exp()*st["Cut"]; tot.append(scale(nt, (1., .80, .46) if g is None else addv(nt, scale(nt, g, 1.15), (.20, .18, .13)), ln*2.3)); 
        if g is not None: tot.append(scale(nt, addv(nt, scale(nt, vm(nt, "MULTIPLY", g, g), .35), scale(nt, lg, 2.1)) if lg is not None else scale(nt, vm(nt, "ADD", vm(nt, "MULTIPLY", g, g), scale(nt, g, .3)), .9), (cd*-1/3.4).exp()*st["Cut"]*1.35))
    b = node(nt, "ShaderNodeBsdfPrincipled", {"Base Color": col, "Roughness": rough, "Metallic": metal, "IOR": ior, "Emission Color": addv(nt, *tot), "Emission Strength": 1.})
    if nrm is not None: put(nt, nrm, b.inputs["Normal"])
    if trans: put(nt, trans, b.inputs["Transmission Weight"])
    o = node(nt, "ShaderNodeOutputMaterial"); nt.links.new(fogmix(nt, b.outputs[0], st, k), o.inputs[0]); return m
def through(nt):
    """1 when we look through the glass at the sun"""
    i = out(node(nt, "ShaderNodeNewGeometry"), 4); return (vm(nt, "DOT_PRODUCT", i, tuple(SUN), o=1)*-1).max(0)**5.
def uvw(nt): return xyz(nt, attr(nt, "uvw", False, 1))

def leaf_mat(inst=True):
    m, nt = mat("BP_leaf" if inst else "BP_leaf_cut"); st = state(nt); u, v, _ = uvw(nt); au = u.abs(); col = attr(nt, "col", inst, 1); rid = attr(nt, "rid", inst)
    q = v*8.5-au*1.9; k = floor_(q); f = fract(q); side = u.gt(0); wn = lambda s: white(nt, k*1.37+rid*31.7, side*5.1+s, rid*17.3)
    e = (f-.5).abs(); lead = (e.step(.455, .478)).max(au.step(.045, .03)); lead = lead.max(au.step(.93, .95)); h1, h2 = wn(0), wn(3.3)
    p = vec(nt, u*1.2, v*9, rid*40); st1 = noise(nt, vm(nt, "MULTIPLY", p, (7., 1.1, 1.)), 1., 3., .6); bub = noise(nt, p, 9., 2.)
    rn = noise(nt, vec(nt, u*1.3, v*4.6, rid*40+3), 2.0, 2., .5, dist=1.7); rdg = (((rn-.5)*(1/.017))**2.*-1).exp(); ctr = 1-((e*2)**4.); s1 = st1.step(.34, .70)
    lum = ((.17+h1*h1*1.05)*(.42+s1*1.05)*(.30+ctr*.70)*(.75+v*.5)+rdg*(.10+h2*.42)*(.4+ctr*.6))*1.25; c2 = mixc(nt, (h2-.35).max(0)*.45, col, scale(nt, vm(nt, "ADD", col, (.07, .07, .07)), .85)); c2 = mixc(nt, (lum*1.15).clamp(), vm(nt, "ADD", scale(nt, vm(nt, "MULTIPLY", c2, c2), .9), scale(nt, c2, .22)), c2); g = scale(nt, c2, 1-lead)
    em = scale(nt, g, lum*(st["Light"]*(.85+through(nt)*3.4)+attr(nt, "boost", inst))); bump = node(nt, "ShaderNodeBump", {"Height": lead*1.2+bub*.55+rn*.9+st1*.25, "Strength": .6, "Distance": .06})
    return finish(m, nt, st, mixc(nt, lead, scale(nt, c2, .16), (.035, .036, .04)), em, .07+lead*.30, lead*.85, bump.outputs[0], g, edge=not inst)
def windows(nt, nrm, c):
    """what a glass rod shows of the hall: tall bright windows with bars, by the mirror direction and fresnel"""
    inc = out(node(nt, "ShaderNodeNewGeometry"), 4); rx, ry, rz = xyz(nt, vm(nt, "REFLECT", scale(nt, inc, -1.), nrm)); az = rx._m("ARCTAN2", ry)*(1/pi)+.31; far_ = out(node(nt, "ShaderNodeCameraData"), 2).step(130, 45)
    pane = (fract(az)-.5).abs().step(.115, .070)*rz.step(-.30, .02)*rz.step(.85, .45); return pane*(((1-c)**4.)*.55+.085)*far_
def shaft_mat():
    """ribs of real tinted glass: they refract the luminous heart of the column, only a little light of their own (thin bright edges, one caustic line)"""
    m, nt = mat("BP_shaft"); st = state(nt); a, l, i = uvw(nt); col = attr(nt, "bp_col", True, 1); x, y, z = xyz(nt, pos(nt)); ty = floor_(y/D)*3.1+floor_(x/H+.5)*1.7
    gi = node(nt, "ShaderNodeNewGeometry"); inc, nn = out(gi, 4), out(gi, 1); c = vm(nt, "DOT_PRODUCT", inc, nn, o=1).abs(); side = vm(nt, "DOT_PRODUCT", vm(nt, "CROSS_PRODUCT", inc, (0, 0, 1.)), nn, o=1); h = white(nt, i*7+ty, i, 3.)
    s = noise(nt, vec(nt, a*4, l*.22, i*9+ty), 1.7, 5., .62); bub = noise(nt, vec(nt, a*7, l*1.1, i*3+ty), 2.4, 2.); c2 = mixc(nt, h*.55, col, vm(nt, "ADD", vm(nt, "MULTIPLY", col, (.65, .95, .9)), (.0, .05, .09))); rim = (1-c)**3.
    cau = ((side+.62)*-1*(side+.62)*110.).exp(); core = ((side-.18)*-1*(side-.18)*16.).exp(); em = scale(nt, vm(nt, "ADD", c2, scale(nt, (1., 1., 1.), rim*.10)), st["Light"]*(.03+rim*.85*(.30+s)+(core*.10+cau*.80)*(.10+s.step(.38, .75)*1.2)))
    bump = node(nt, "ShaderNodeBump", {"Height": s*.5+bub*.35, "Strength": .35, "Distance": .06}); em = vm(nt, "ADD", em, scale(nt, (1., .95, .86), windows(nt, nn, c)*(s.step(.30, .62)*.8+.2)*(st["Light"]*4.0+1.0))); tint = vm(nt, "ADD", scale(nt, c2, 1.25), (.035, .035, .035))
    return finish(m, nt, st, tint, em, .03+bub*.05, 0., bump.outputs[0], c2, lg=scale(nt, c2, (.08+(core*.6+cau)*(.3+s*1.2)+rim*.5)*1.4), ior=1.47, trans=.93)
def lead_mat():
    m, nt = mat("BP_lead"); st = state(nt); n = noise(nt, pos(nt), 1.3, 3.); return finish(m, nt, st, mixc(nt, n, (.030, .031, .036), (.085, .080, .075)), None, .30, .9, None, (.10, .11, .13))
def gold_mat():
    m, nt = mat("BP_gold"); st = state(nt); return finish(m, nt, st, (1., .62, .18, 1.), scale(nt, (1., .50, .08), st["Light"]*.10), .20, 1., None, (.5, .3, .06))
def core_mat():
    """the heart of the column: solid coloured glass full of light. Streaks and bubbles, deeper colour where it is thick, more light towards the crown and in the foot"""
    m, nt = mat("BP_core"); st = state(nt); col = attr(nt, "bp_col", True, 1); x, y, z = xyz(nt, out(node(nt, "ShaderNodeTexCoord"), 3)); wx, wy, _ = xyz(nt, pos(nt)); sd = floor_(wy/D)*3.1+floor_(wx/H+.5)*1.7; an = y._m("ARCTAN2", x); ca, sa = an.cos(), an.sin()
    gi = node(nt, "ShaderNodeNewGeometry"); c = vm(nt, "DOT_PRODUCT", out(gi, 4), out(gi, 1), o=1).abs(); s1 = noise(nt, vec(nt, ca*1.7, sa*1.7, z*.085+sd), 2.2, 6., .64, dist=.7); s2 = noise(nt, vec(nt, ca*.8, sa*.8, z*.30+sd*2), 1.6, 3.)
    v = out(node(nt, "ShaderNodeTexVoronoi", {"Vector": vec(nt, x, y, z*.62+sd*7), "Scale": 2.9}), 0); bb = v.step(.13, .05); rib = (((an-(z.min(27.)-27)*.020)*NR).cos()*-.5+.5)**1.4*.86+.14; lum = rib*(c**1.6)*(.10+s1.step(.38, .76)*1.30)*(.40+s2*1.1)*(.36+(z*(1/34.)).clamp()*.75+(z*-1/2.2).exp()*.45); L = st["Light"].max(.030)
    deep = mixc(nt, lum.clamp(), vm(nt, "ADD", scale(nt, vm(nt, "MULTIPLY", col, col), 1.1), scale(nt, col, .22)), vm(nt, "ADD", col, (.05, .05, .04))); em = vm(nt, "ADD", scale(nt, deep, L*lum*1.55), scale(nt, vm(nt, "ADD", col, (.18, .18, .18)), L*bb*.22))
    return finish(m, nt, st, scale(nt, col, .06), em, .18, 0., None, col, lg=scale(nt, col, lum*1.5))
def cap_mat():
    """the cut face: rings like a tree in glowing glass, white hot at first"""
    m, nt = mat("BP_cap"); st = state(nt); x, y, sz = uvw(nt); cr = attr(nt, "cr", False); col = attr(nt, "bp_col", True, 1); n = noise(nt, vec(nt, x, y, 0), .9, 2.)
    ed = cr.max(0)**2.6; rim = cr.step(.86, .97); v = out(node(nt, "ShaderNodeTexVoronoi", {"Vector": vec(nt, x, y, sz*3), "Scale": 2.6}), 0); bub = v.step(.17, .11)*(v.step(.03, .13)*.75+.25); n2 = noise(nt, vec(nt, x, y, 5.), 2.2, 5., .62, dist=1.4)
    sh_ = (((cr*sz*2.1+n*4.6).sin()*.5+.5)**9.)*n2.step(.44, .60); g = mixc(nt, (ed*.75).clamp(), scale(nt, vm(nt, "ADD", vm(nt, "MULTIPLY", col, col), scale(nt, col, .35)), 1.), addv(nt, scale(nt, col, 1.15), (.12, .12, .10)))
    big = sz.step(.5, .9); wall = cr.step(.66, .90); em = addv(nt, scale(nt, g, (st["Cut"]*.85+st["Light"]*.4)*(big*(.035+ed*.55+wall*.75+n2.step(.42, .74)*.20+sh_*.55+bub*.75)+(1-big)*(.35+ed*1.1))), scale(nt, addv(nt, scale(nt, col, .9), (.30, .28, .22)), rim*st["Cut"]*.8), scale(nt, (1., .86, .62), st["Hot"]*2.2)); bmp = node(nt, "ShaderNodeBump", {"Height": sh_*1.1+n2*.8, "Strength": .6, "Distance": .16})
    return finish(m, nt, {**st, "Line": st["Line"]*0, "Near": st["Near"]*0}, scale(nt, col, .1), em, .05, 0., bmp.outputs[0], None, edge=False)

def checker(nt, P):
    """rotated board. -> (a, b in squares, white 0/1, chess seam distance, pane seam distance) ; (0,0) is the middle of a white square"""
    x, y, z = xyz(nt, P); a = (x+y)*(1/math.sqrt(2)/S)+.5; b = (y-x)*(1/math.sqrt(2)/S)+.5; ia, ib = floor_(a), floor_(b); w = 1-(((ia+ib)*.5)._m("FRACT")*2)._m("ROUND")
    ed = lambda q: .5-(fract(q)-.5).abs(); return a, b, w, ed(a).min(ed(b))*S, ed(a*3).min(ed(b*3))*(S/3)
def stone_cols(nt, P, w):
    """polished Carrara (soft grey clouds, a branching network of veins in three sizes, every slab cut from another place) and black Marquina with thin white lightning"""
    x, y, z = xyz(nt, P); a = (x+y)*(1/math.sqrt(2)/S)+.5; b = (y-x)*(1/math.sqrt(2)/S)+.5; ia, ib = floor_(a*3), floor_(b*3); off = vec(nt, white(nt, ia, ib, 1.)*37., white(nt, ia, ib, 2.)*37., 0)
    q = vm(nt, "ADD", scale(nt, P, .055), off); wr = scale(nt, vm(nt, "SUBTRACT", noise(nt, q, 1.6, 4., .6, col=True), (.5, .5, .5)), 1.1); W = vm(nt, "ADD", vm(nt, "MULTIPLY", q, (1., .55, 1.)), wr)
    def veins(k, width, detail, o): n = noise(nt, vm(nt, "ADD", W, (o, o*1.7, 0.)), k, detail, .58); return (((n-.5).abs()*(1/width))*-1).exp()
    v1, v2, v3 = veins(1.3, .020, 6., 3.1), veins(3.4, .013, 5., 7.7), veins(8.5, .016, 4., 1.3); cl = noise(nt, W, 1.9, 6., .62); fine = noise(nt, W, 22., 3., .6); mask = cl.step(.40, .66)
    grey = (v1*(.30+mask*.55)+v2*(.10+mask*.42)+v3*mask*.22).clamp(); wm = mixc(nt, noise(nt, q, .9, 2.).step(.38, .66), (.735, .725, .700), (.695, .712, .730)); wm = mixc(nt, cl.step(.44, .80)*.60, wm, (.47, .485, .515)); wm = mixc(nt, grey*.80, wm, (.20, .215, .245)); wm = scale(nt, wm, fine*.10+.95)
    bk = mixc(nt, (veins(1.9, .0055, 7., 5.2)*cl.step(.46, .60)*.75+veins(5.5, .004, 5., 9.4)*mask*.22).clamp(), scale(nt, (.0050, .0054, .0075), .6+cl*.9), (.26, .25, .235)); return mixc(nt, w, bk, wm)
def light_pattern(nt, P):
    """the crowns projected on the floor by the sun: coloured leaves of light. Neighbours overlap like real light, so there are no cut edges. -> colour"""
    x, y, z = xyz(nt, P); h = 46.; px, py = x+float(SUN[0]/SUN[2])*h, y+float(SUN[1]/SUN[2])*h; T = 2*H; gx, gy = px/T, (py-H)/T; cx0, cy0 = gx._m("ROUND"), gy._m("ROUND"); sx, sy = (gx-cx0)._m("SIGN"), (gy-cy0)._m("SIGN")
    def one(cx, cy):
        dx, dy = px-cx*T, py-(cy*T+H); r = vm(nt, "LENGTH", vec(nt, dx, dy, 0), o=1); a = dy._m("ARCTAN2", dx)*(NR/(2*pi))+NR; pal = (cy+cx)._m("FLOORED_MODULO", 3.)
        def ringm(r0, r1, W, off):
            v = ((r-r0)/(r1-r0)).clamp(); u = (fract(a+off)-.5).abs()*r*(2*pi/NR); hw = ((v**.78)*pi).sin()*W/2; return (hw-u).step(-.05, .28)
        def pick(j): return mixc(nt, pal.gt(1.5), mixc(nt, pal.gt(.5), PAL[0][j], PAL[1][j]), PAL[2][j])
        alt = ((floor_(a+.5)*.5)._m("FRACT")*2)._m("ROUND"); s1, s2, s3 = ringm(2.6, 9.3, 3.1, 0.), ringm(7.8, 15., 4.3, .5), ringm(10.2, 15.2, 2., 0.); c2 = mixc(nt, alt, pick(2), pick(3))
        c = scale(nt, pick(1), s1); c = mixc(nt, s2, c, c2); c = mixc(nt, s3, c, pick(4)); return scale(nt, c, (cx.abs()-.5).step(-.1, .1))
    return vm(nt, "MAXIMUM", vm(nt, "MAXIMUM", one(cx0, cy0), one(cx0+sx, cy0)), one(cx0, cy0+sy))
LAVA_XY = (-13., -1.)
def lava_on_floor(nt, P, st, base):
    """red light of the lava on the floor, with a real falloff: near the pool only, black squares stay black"""
    x, y, z = xyz(nt, P); d = (((x-LAVA_XY[0])**2.+(y-LAVA_XY[1])**2.)._m("SQRT")-7.5).max(0); return scale(nt, vm(nt, "MULTIPLY", base, (1., .125, .004)), st["Lava"]*.85*((1+(d/4.8)**2.)**-2.))
def floor_mat():
    m, nt = mat("BP_floor"); st = state(nt); P = pos(nt); a, b, w, e, e3 = checker(nt, P); seam = e.step(.17, .13); thin = e3.step(.045, .03)*.8; base = stone_cols(nt, P, w); dirt = noise(nt, scale(nt, P, .3), 1.2, 4., .6)
    col = mixc(nt, thin, base, (.05, .048, .05)); col = mixc(nt, seam, col, (1., .60, .17)); lp = light_pattern(nt, P); em = scale(nt, vm(nt, "MULTIPLY", lp, vm(nt, "ADD", base, (.055, .055, .055))), st["Light"]*(.34+noise(nt, scale(nt, P, .5), 1.5, 4., .65, dist=1.2).step(.30, .72)*.80))
    bump = node(nt, "ShaderNodeBump", {"Height": seam*1.+thin*-.5, "Strength": .5, "Distance": .05}); em = vm(nt, "ADD", em, lava_on_floor(nt, P, st, base)); return finish(m, nt, st, col, em, .045+(dirt-.4).max(0)*.22, seam, bump.outputs[0], vm(nt, "ADD", scale(nt, base, .5), (.02, .02, .03)), edge=False, lavag=0, k=1-st["Far"]*.75)

def bird_mat():
    """panes of the floor: polished black / white while they lie, stained glass when they fly. uvw = (distance to the rim, -, 0/1 lead)"""
    m, nt = mat("BP_bird"); st = state(nt); st["Fog"] = 1-((out(node(nt, "ShaderNodeCameraData"), 2)-30).max(0)*(-1/95.)).exp(); e, side, ld = uvw(nt); k = attr(nt, "k"); w = attr(nt, "wb"); bc = attr(nt, "bcol", True, 1); r = attr(nt, "rid"); lo = out(node(nt, "ShaderNodeTexCoord"), 3)
    RP = vm(nt, "ADD", attr(nt, "rest", True, 1), lo); base = stone_cols(nt, RP, w); s = noise(nt, vm(nt, "MULTIPLY", vm(nt, "ADD", lo, scale(nt, (9., 7., 5.), r*20)), (1., .25, 1.)), 1.3, 3., .6); lx, ly, lz = xyz(nt, lo)
    w_ = ly*.42-lx.abs()*.33+.5; rr = (fract(w_)-.5).abs(); rib = rr.step(.055, .035)*k; lead = ld.max(rib); fl = k*(1-k)*4; h = white(nt, floor_(w_+.5), r*37, side*3.); L3 = vm(nt, "ADD", lo, scale(nt, (9., 7., 5.), r*20)); rn = noise(nt, L3, .85, 2., .5, dist=1.8); rdg = (((rn-.5)*(1/.016))**2.*-1).exp()
    ctr = 1-((1-rr*2)**4.); lum = ((.16+h*h*1.15)*(.40+s.step(.32, .70)*1.15)*(.30+ctr*.70)*(.62+side*.55)+rdg*(.12+h*.45))*1.45; bc = mixc(nt, (lum*1.1).clamp(), vm(nt, "ADD", scale(nt, vm(nt, "MULTIPLY", bc, bc), .9), scale(nt, bc, .22)), bc); g = scale(nt, bc, 1-lead); bmp = node(nt, "ShaderNodeBump", {"Height": rn*.9+lead*.6+s*.3, "Strength": .5, "Distance": .10})
    em = addv(nt, scale(nt, g, k*lum), scale(nt, bc, fl*.9), lava_on_floor(nt, RP, st, base), scale(nt, vm(nt, "MULTIPLY", base, (.040, .058, .125)), (1-k)*(1-lead)*keyed(nt, "nightfloor", [(F_HIT, .3), (F_HIT+3, 1.), (F_HIT+14, 0.)]))); col = mixc(nt, lead, mixc(nt, k, base, scale(nt, bc, .18)), (.04, .04, .045)); return finish(m, nt, st, col, em, .05+lead*.2, lead*.8, bmp.outputs[0], None, edge=False, lavag=0, k=.9)

def rook_edge(m0, name):
    """army obsidian + the slash of light and its glow, through the attribute cd. Copy of the shared material with one emission added"""
    m = m0.copy(); m.name = name; nt = m.node_tree; st = state(nt); o = next(n for n in nt.nodes if n.type == "OUTPUT_MATERIAL"); sh = o.inputs[0].links[0].from_socket; cd = attr(nt, "cd", False).abs()
    x, y, z = xyz(nt, out(node(nt, "ShaderNodeTexCoord"), 3)); on = (x*KR-st["SlashX"]).step(0, 1.5); w = (out(node(nt, "ShaderNodeCameraData"), 2)*.0011).max(.05); s = st["Slash"]*on; hot = s.step(.70, .90)
    c = mixc(nt, hot, (1., .16, .008), (1., .95, .88))
    for p in [n for n in nt.nodes if n.type == "BSDF_PRINCIPLED"]:
        i = p.inputs["Emission Strength"]; k = keyed(nt, "cool", [(F_TOP, 1.), (F_TOP+14, .38)]); put(nt, (E(nt, i.links[0].from_socket)*k) if i.is_linked else k*i.default_value, i)
    em = node(nt, "ShaderNodeEmission", {0: c, 1: (((cd/w)**2.)*-1).exp()*(s*3.+hot*9)+(cd*-1/.55).exp()*s*(.10+hot*.55)}); a = nt.nodes.new("ShaderNodeAddShader")
    nt.links.new(sh, a.inputs[0]); nt.links.new(em.outputs[0], a.inputs[1]); nt.links.new(fogmix(nt, a.outputs[0], st, .55), o.inputs[0]); m.cycles.emission_sampling = "NONE"; return m
FIRE = [(0., (.004, .0012, .0008)), (.30, (.10, .005, .0008)), (.52, (.60, .034, .0015)), (.74, (1., .12, .003)), (1., (1., .50, .075))]
# final brightness on the picture (AgX): red above 1 without green turns pink, so orange stays below 1 and only yellow goes higher. / 6 because a colour ramp ends at 1
FIRE2 = [(p, tuple(c/6. for c in q)) for p, q in ((0., (.0030, .0009, .0006)), (.22, (.022, .0009, .0003)), (.40, (.13, .0050, .0004)), (.56, (.46, .045, .0016)), (.70, (.86, .14, .004)), (.82, (1.05, .30, .008)), (.90, (1.5, .64, .02)), (.95, (2.8, 1.7, .12)), (1., (6., 4.4, .9)))]
def ramp(nt, f, stops):
    n = node(nt, "ShaderNodeValToRGB", {0: f}); e = n.color_ramp.elements
    while len(e) < len(stops): e.new(.5)
    for i, (p, c) in enumerate(stops): e[i].position = p; e[i].color = (*c, 1)
    return out(n, 0)
def lava_mat(name="BP_lava", flow=True):
    """heavy lava: white-yellow where it leaves the cut, cools along the way through orange to deep red, black plates close over it and only their cracks glow"""
    m, nt = mat(name); st = state(nt); t = keyed(nt, "t", [(F_TOP, 0.), (X_OUT, float(X_OUT-F_TOP))], "LINEAR")
    if flow:                                                 # uvw = (angle in radians * 8, way along the flow, 0 curtain / 1 pool)
        a, sl, pr = uvw(nt); pool = pr.clamp(); u = (pr-1).clamp(); q = sl-t*.80; F = vec(nt, a*.55, q*.185, pool*5.); FF = vec(nt, a*.80, q*.170, pool*3.)
        fin = noise(nt, vec(nt, a*.42, q*.035, pool*3.), 1.4, 2., .5).step(.32, .68); age = ((sl-1.5)/(fin*15.+6.)).clamp()*(1-pool)+(u*u*.62+fin*.34+.16).clamp()*pool
    else: x, y, z = xyz(nt, out(node(nt, "ShaderNodeTexCoord"), 3)); F = vec(nt, x*KR*.22, y*KR*.22, t*.008); FF = scale(nt, F, 1.7); age = None; pool = 0.
    fs = noise(nt, FF, 1.4, 2., .5, dist=1.5); pl = noise(nt, F, 1.0, 5., .55, dist=.6); thr = (age*-.24+.65) if flow else .57
    cover = ((pl-thr)*(1/.07)+.3).clamp() if flow else pl.step(.55, .62); T = (age*-.56+.975+u.step(.88, 1.)*.20) if flow else .84
    v = out(node(nt, "ShaderNodeTexVoronoi", {"Vector": vm(nt, "ADD", F, scale(nt, noise(nt, F, 2.1, 4., col=True), .85)), "Scale": 1.75}, feature="DISTANCE_TO_EDGE"), 0); wd = noise(nt, vm(nt, "ADD", F, (4., 9., 2.)), 1.3, 3., .6).step(.36, .72); crack = (v*-1/(wd*.085+.006)).exp()*(wd*.95+.12)
    hot = (fs-.5)*.80+T; crust = crack*(fs*.60+.42)+.05+(fs-.5).max(0)*.18; heat = (hot*(1-cover)+crust*cover).clamp(); em = scale(nt, ramp(nt, heat, FIRE2), 6.)
    b = node(nt, "ShaderNodeBump", {"Height": cover*(1-crack*.8)*1.2+pl*.5+fs*.45, "Strength": .75, "Distance": .22}); return finish(m, nt, st, (.013, .010, .009, 1.), em, cover*.34+.16, 0., b.outputs[0], None, edge=False, k=.4)
def hotshard_mat():
    """broken rock with a molten heart: hot in the middle of every broken face, black towards the edges"""
    m, nt = mat("BP_hotshard"); st = state(nt); lo = out(node(nt, "ShaderNodeTexCoord"), 3); d = vm(nt, "LENGTH", vm(nt, "MULTIPLY", lo, (1/1.5, 1/.8, 1/.45)), o=1); n = noise(nt, lo, 1.3, 3., .55, dist=.8)
    h = (d.step(1.02, .50)*.70+(n-.5)*.75+.12).clamp(); bmp = node(nt, "ShaderNodeBump", {"Height": h*-.6+n*.4, "Strength": .5, "Distance": .06}); return finish(m, nt, st, (.013, .010, .009, 1.), scale(nt, ramp(nt, h, FIRE2), 6.), .26, 0., bmp.outputs[0], None, edge=False, k=.4)
def drop_mat():
    m, nt = mat("BP_drop"); st = state(nt); lo = out(node(nt, "ShaderNodeTexCoord"), 3); r = attr(nt, "rid"); P = vm(nt, "ADD", lo, scale(nt, (7., 3., 5.), r*9)); gi = node(nt, "ShaderNodeNewGeometry"); c = vm(nt, "DOT_PRODUCT", out(gi, 4), out(gi, 1), o=1).abs()
    n = noise(nt, P, 2.1, 5., .62, dist=1.1); skin = n.step(.50, .60); vein = (((n-.5)*(1/.035))**2.*-1).exp(); h = ((.17+c*.50+r*.18+(n-.5)*.30)*(1-skin)+(.10+vein*.40)*skin).clamp(); bmp = node(nt, "ShaderNodeBump", {"Height": skin*.8+n*.5, "Strength": .7, "Distance": .10})
    return finish(m, nt, st, (.013, .010, .009, 1.), scale(nt, ramp(nt, (h*1.08).clamp(), FIRE2), 6.), .25, 0., bmp.outputs[0], None, edge=False, k=.4)
def emit_mat(name, col, keys, fall=None):
    m, nt = mat(name); s = keyed(nt, "I", keys, "LINEAR"); em = node(nt, "ShaderNodeEmission", {0: (*col, 1), 1: s if fall is None else s*fall(nt)}); o = node(nt, "ShaderNodeOutputMaterial"); nt.links.new(em.outputs[0], o.inputs[0]); return m
def add_mat(name, build):
    """additive card: transparent + emission. build(nt) -> (colour, strength)"""
    m, nt = mat(name); c, s = build(nt); em = node(nt, "ShaderNodeEmission", {0: c, 1: s}); t = node(nt, "ShaderNodeBsdfTransparent"); a = nt.nodes.new("ShaderNodeAddShader"); nt.links.new(em.outputs[0], a.inputs[0]); nt.links.new(t.outputs[0], a.inputs[1])
    o = node(nt, "ShaderNodeOutputMaterial"); nt.links.new(a.outputs[0], o.inputs[0]); return m
def sheet_mat():
    def b(nt):
        st = state(nt); I = keyed(nt, "I", [(F_BLADE-1, 0.), (F_BLADE+1, 1.), (F_CUT-1, 1.), (F_CUT, 1.7), (F_CUT+4, 0.), (F_ROOK-6, 0.), (F_ROOK-1, 1.2), (F_ROOK2, 1.2), (F_ROOK2+4, 0.)], "LINEAR"); R = keyed(nt, "R", [(F_BLADE-1, 0.), (F_BLADE+9, 150.), (F_CUT+5, 150.), (F_CUT+6, 0.), (F_ROOK-6, 0.), (F_ROOK+1, 30.), (F_ROOK2, 60.)], "LINEAR")
        x, y, z = xyz(nt, out(node(nt, "ShaderNodeTexCoord"), 3)); r = vm(nt, "LENGTH", vec(nt, x, y, 0), o=1); a = y._m("ARCTAN2", x); g = node(nt, "ShaderNodeNewGeometry"); cosv = vm(nt, "DOT_PRODUCT", out(g, 1), out(g, 4), o=1).abs()
        ray = noise(nt, vec(nt, a*9, r*.01, 0), 2.2, 2., .7)**2.; dust = noise(nt, vec(nt, x*.12, y*.12, 0), 1., 3.); zc = xyz(nt, attr(nt, "off", False, 1))[2]; sl = ((zc*(1/.55))**2.*-1).exp(); return (.86, .92, 1., 1.), I*sl*(R-r).step(0, 10)*((r*-1/60.).exp()*.70+.10)*(.05+ray*1.6)*(.4+dust)*(((cosv+.05)**-1.)*.055).min(1.)
    return add_mat("BP_sheet", b)
def halo_mat():
    def b(nt):
        I = keyed(nt, "I", [(F_BLADE-1, 0.), (F_BLADE+1, 1.), (F_CUT-1, 1.), (F_CUT, 2.4), (F_CUT+4, 0.), (F_ROOK-6, 0.), (F_ROOK-1, 1.), (F_ROOK2, 1.), (F_ROOK2+4, 0.)], "LINEAR"); R = keyed(nt, "R", [(F_BLADE-1, 0.), (F_BLADE+9, 150.), (F_CUT+5, 150.), (F_CUT+6, 0.), (F_ROOK-6, 0.), (F_ROOK+1, 40.), (F_ROOK2, 70.)], "LINEAR"); t = keyed(nt, "t", [(900, 0.), (1200, 300.)], "LINEAR")
        x, y, z = xyz(nt, out(node(nt, "ShaderNodeTexCoord"), 3)); az = z.abs(); n = noise(nt, vec(nt, x*.11+t*.012, z*.45, y*.3+t*.01), 1.5, 3., .62); return (.84, .91, 1., 1.), I*(R-x.abs()).step(0, 10)*(x.abs()*(-1/70.)).exp()*(((az*(1/.42))**2.*-1).exp()*.34+(az*(-1/1.7)).exp()*.17*n.step(.30, .75))*(1-(az*(1/8.)).clamp())
    return add_mat("BP_halo", b)
def shaftlight_mat():
    def b(nt):
        st = state(nt); u, v, i = uvw(nt); n = noise(nt, vec(nt, u*2.5+i*7, i*3.3, 0), 1.3, 2.); return attr(nt, "col", False, 1), st["Light"]*(1-u.abs()).step(0, .8)*(.25+n*1.1)*(v.step(0., .12)*(1-v*.35)*v.step(.92, .45))*.15*keyed(nt, "in", [(934, 0.), (956, 1.)])
    return add_mat("BP_lightshaft", b)

def chip_mat():
    m, nt = mat("BP_chip"); c = attr(nt, "col", True, 1); f = out(node(nt, "ShaderNodeLayerWeight", {0: .45}), 1); b = node(nt, "ShaderNodeBsdfPrincipled", {"Base Color": scale(nt, c, .3), "Roughness": .04, "Emission Color": addv(nt, scale(nt, c, .45+f*1.6), scale(nt, (1., .9, .75), f**3.*.5)), "Emission Strength": 1.})
    o = node(nt, "ShaderNodeOutputMaterial"); nt.links.new(b.outputs[0], o.inputs[0]); return m
def mist_mat():
    """a layer of mist between two rows of columns: soft, coloured, thick at the feet, gone near the lens"""
    def b(nt):
        st = state(nt); P = pos(nt); x, y, z = xyz(nt, P); d = out(node(nt, "ShaderNodeCameraData"), 2); t = keyed(nt, "t", [(900, 0.), (1200, 300.)], "LINEAR"); n = noise(nt, vec(nt, x*.045+t*.004, y*.31, z*.11-t*.002), 1.6, 2., .58, dist=.5)
        k = keyed(nt, "k", [(930, 0.), (950, .40), (F_OFF0, .40), (F_OFF1, .10), (F_BLADE+6, .22), (F_CUT, 1.), (F_THUD, .80), (F_TOP, .42), (F_HIT-6, .40), (F_HIT, 0.)]); return addv(nt, st["FogCol"], (.004, .005, .010)), n.step(.36, .80)*(z*(-1/7.5)).exp()*z.step(0, 3.2)*1.25*d.step(14, 46)*(1-(x.abs()*(1/120.)).clamp())*k*1.5
    return add_mat("BP_mist", b)
def dove_mat():
    """white feathers: shaded by the real light, sun shines a little through the wings, fine lines between the feathers. uvw = (span, chord, 0 body / 1 wing or tail)"""
    m, nt = mat("BP_dove"); st = state(nt); u, v, w = uvw(nt); ln = (fract(u*21)-.5).abs().step(.36, .49)*v.step(.18, .45)*w; row = (v-.42).abs().step(.05, .0)*w; tone = 1-(ln*.42+row*.22).clamp()*.8; col = scale(nt, mixc(nt, v.step(.55, 1.)*w*.5, (.84, .82, .78), (.62, .62, .66)), tone)
    gi = node(nt, "ShaderNodeNewGeometry"); nz = xyz(nt, out(gi, 1))[2]; up = (nz*.5+.5).clamp()
    p = node(nt, "ShaderNodeBsdfPrincipled", {"Base Color": col, "Roughness": .62, "Emission Color": vm(nt, "MULTIPLY", col, mixc(nt, up, (.13, .10, .22), (1., .95, .86))), "Emission Strength": (up*up*.62+.10)*keyed(nt, "dl", [(958, .55), (978, .34), (F_BLADE+6, .42), (F_CUT, .60), (F_THUD, .30)])}); t = node(nt, "ShaderNodeBsdfTranslucent", {"Color": scale(nt, col, .9)}); x = nt.nodes.new("ShaderNodeMixShader"); put(nt, w*.42, x.inputs[0]); nt.links.new(p.outputs[0], x.inputs[1]); nt.links.new(t.outputs[0], x.inputs[2])
    o = node(nt, "ShaderNodeOutputMaterial"); nt.links.new(fogmix(nt, x.outputs[0], st, .35), o.inputs[0]); return m
def world(sc):
    w = bpy.data.worlds.get("BP_world") or bpy.data.worlds.new("BP_world"); sc.world = w; w.use_nodes = True; nt = w.node_tree; nt.nodes.clear(); st = state(nt); d = out(node(nt, "ShaderNodeTexCoord"), 0); x, y, z = xyz(nt, d)
    sun = (vm(nt, "DOT_PRODUCT", d, tuple(SUN), o=1)).max(0); lob = vm(nt, "DOT_PRODUCT", d, (0., .990, .141), o=1).max(0); sky = mixc(nt, z.step(-.02, .55), (.20, .125, .050), (.018, .045, .19)); sky = addv(nt, scale(nt, sky, st["Far"]), scale(nt, (1., .50, .12), st["Far"]*((lob**10.)*.75+(lob**90.)*1.6)), scale(nt, st["FogCol"], 1-st["Far"])); sky = addv(nt, sky, scale(nt, (1., .85, .55), st["Far"]*(sun**24.)*2.2), scale(nt, (.012, .018, .05), z.step(-.1, .7)))
    def stars(sc_, thr, px, lo, hi, pw):
        """px = radius on the picture in pixels at 1080, brightness follows a steep power law -> colour"""
        v = node(nt, "ShaderNodeTexVoronoi", {"Vector": d, "Scale": sc_, "Randomness": 1.}); hh = node(nt, "ShaderNodeSeparateColor", {0: out(v, 1)}); h, hue = out(hh, 0), out(hh, 1); size = px*1.1e-3*sc_; b = ((h-thr)*(1/(1-thr))).clamp()
        return scale(nt, mixc(nt, hue, mixc(nt, (hue*2.5).clamp(), (1., .66, .40), (1., .93, .84)), (.62, .76, 1.)), out(v, 0).step(size, size*.15)*b.gt(0)*(lo+(b**pw)*(hi-lo)))
    neb = noise(nt, vm(nt, "ADD", d, (3., 1., 2.)), 2.3, 6., .6, dist=.6); band = neb.step(.48, .78); deep = addv(nt, (.0035, .006, .022), scale(nt, (.05, .035, .16), band), scale(nt, (.02, .09, .17), noise(nt, d, 3.1, 5., .6).step(.55, .8)*.7))
    gd = GATE_DIR/np.linalg.norm(GATE_DIR); up_ = np.cross((1., 0, 0), gd); up_ = up_*np.sign(up_[1]); n2 = np.cross(gd, np.array([.80, 0, 0])+up_*.60); n2 = n2/np.linalg.norm(n2); low = z.step(.0, -.10)
    q = noise(nt, vm(nt, "ADD", d, (5., 2., 7.)), 2.6, 7., .62, dist=.5); nd = vm(nt, "DOT_PRODUCT", d, tuple(float(c) for c in NRM), o=1)*(1-low)+vm(nt, "DOT_PRODUCT", d, tuple(float(c) for c in n2), o=1)*low*.62+(q-.5)*.22; g1 = ((nd*nd)*(-1/.030)).exp(); g2 = ((nd*nd)*(-1/.0042)).exp(); lane = noise(nt, vm(nt, "ADD", d, (1., 8., 3.)), 5.5, 7., .66, dist=.9).step(.60, .44)
    opened = keyed(nt, "open", [(F_CUT-1, 0.), (F_CUT+3, 1.), (F_THUD-3, 1.), (F_THUD+2, .30), (F_HIT, .22), (F_HIT+5, 0.)]); mw = scale(nt, addv(nt, scale(nt, (.012, .085, .60), g1*.40), scale(nt, (.62, .030, .30), g1*q.step(.42, .75)*.26), scale(nt, (1., .40, .10), g2*(.20+q.step(.35, .8)*.9)*.62)), .10+(lane**1.6)*1.10)
    s = addv(nt, stars(300., .70, 1.0, .10, 1.5, 3.), stars(130., .86, 1.25, .5, 4.5, 3.), stars(38., .90, 1.9, 4., 16., 2.)); sky = addv(nt, sky, scale(nt, addv(nt, mw, scale(nt, s, .40+g1*1.5)), opened)); down = addv(nt, deep, scale(nt, mw, .85), scale(nt, s, .36+g1*1.4)); cam = out(node(nt, "ShaderNodeLightPath"), 0)
    see = mixc(nt, z.step(.04, -.12), sky, down); amb = addv(nt, scale(nt, (.85, .90, .95), st["Far"]*.10), (.012, .017, .036)); glossy = out(node(nt, "ShaderNodeLightPath"), 3); bx = lambda v, p: vm(nt, "DOT_PRODUCT", d, tuple(float(q) for q in np.array(v)/np.linalg.norm(v)), o=1).max(0)**p
    box = scale(nt, addv(nt, scale(nt, (1., .88, .70), bx((-.5, -.45, .75), 9.)*2.4), scale(nt, (.35, .60, 1.), bx((.7, .35, .45), 7.)*1.3)), glossy*keyed(nt, "boxes", [(F_OFF0-6, 1.), (F_OFF0+6, 0.), (F_HIT, 0.), (F_HIT+9, 1.)])); c = addv(nt, mixc(nt, cam.max(glossy), amb, scale(nt, see, 1-glossy*.55)), box)
    b = node(nt, "ShaderNodeBackground", {0: c, 1: 1.}); o = node(nt, "ShaderNodeOutputWorld"); nt.links.new(b.outputs[0], o.inputs[0]); w.cycles.sampling_method = "NONE" if hasattr(w.cycles, "sampling_method") else w.cycles.sampling_method; return w
