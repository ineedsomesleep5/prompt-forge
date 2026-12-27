"""Desert, bow wave, spray, shock, and the sand that turns to glass."""
from rk_lib import *
GX, GY = 0., -30.                                             # centre of the shock
def rg(f): t = max(0., f-RING); return 0. if t <= 0 else 26+2.9*t**1.9
def ridge(x, y, lam, H, seed, turn):
    """wind made dunes: a long gentle back, a sharp winding crest, a steep slip face"""
    c, s_ = math.cos(turn), math.sin(turn); a, b = (x*c+y*s_), (-x*s_+y*c); p = np.stack([x, y, np.zeros_like(x)], -1); w = fnoise(p, 1/(lam*2.3), 3, seed, .5)*2.1+fnoise(p, 1/(lam*.75), 2, seed+5, .5)*.22
    u = (b/lam+w) % 1.; k = .74; up = np.clip(u/k, 0, 1); f = np.where(u < k, up*up*(3-2*up)*.35+up**1.35*.65, 1-np.clip((u-k)/(1-k), 0, 1)**.92); am = np.clip(.62+1.15*fnoise(p, 1/(lam*1.9), 2, seed+9, .5), .10, 1.25); return f*am*H
def dune(x, y):
    p = np.stack([x, y, np.zeros_like(x)], -1); d = np.hypot(x, y); ax = np.abs(x); c = .05+.95*army_ss(ax, 34, 210); far = 1+.75*army_ss(d, 500, 1500); near0 = .12+.88*army_ss(d, 130, 330)
    return (ridge(x, y, 235., 40., 21, .35)*far+ridge(x, y, 71., 6.5, 33, .10)*(.35+.65*army_ss(d, 100, 600))+fnoise(p, 1/45., 3, 41)*1.3)*c*near0-1.0
def army_ss(x, a, b): t = np.clip((x-a)/(b-a), 0, 1); return t*t*(3-2*t)
def axis(lo, hi, a, b, d, grow=1.03, dmax=9.5):
    c = list(np.arange(a, b+1e-6, d)); s = d
    while c[-1] < hi: s = min(s*grow, dmax); c.append(c[-1]+s)
    s = d; L = [a]
    while L[-1] > lo: s = min(s*grow, dmax); L.append(L[-1]-s)
    return np.array(L[::-1][:-1]+c)
def fire(nt, h):
    n = node(nt, "ShaderNodeValToRGB"); put(nt, h, n.inputs[0]); e = n.color_ramp
    while len(e.elements) < 5: e.elements.new(.5)
    for i, (p, c) in enumerate(army.FIRE): e.elements[i].position = p; e.elements[i].color = (*c, 1)
    return E(nt, n.outputs[0])
def m_sand(wave=False):
    m, nt = mat("RK_wave" if wave else "RK_sand"); P = out(node(nt, "ShaderNodeNewGeometry"), "Position"); x, y, z = xyz(nt, P); gl = geoat(nt, "glass"); ht = geoat(nt, "rk_heat"); sh = geoat(nt, "shock")
    wn = nz(nt, P, .030, 3.); wx = nz(nt, P, .09, 4., .6)-.5; sx = x/Q+.5+wx*.10*(1-gl); sy = y/Q+.5+wx*.10*(1-gl)
    par = (sx._m("FLOOR")+sy._m("FLOOR"))._m("FLOORED_MODULO", 2.); fx = (sx._m("FRACT")-.5).abs(); fy = (sy._m("FRACT")-.5).abs(); ed = .5-fx.max(fy)           # 0 at the seam; par 0 = light (d7 is a light square)
    par_s = par*ed.step(0., .022)+(1-ed.step(0., .022))*.5; cd = out(node(nt, "ShaderNodeCameraData"), "View Distance"); near = (cd*-1/120.).exp()
    # sand: ripples across the wind, grains, darker red squares
    wp = vm(nt, "ADD", P, vm(nt, "SCALE", nz(nt, P, .05, 2., col=True), 14.)); rx, ry, _ = xyz(nt, wp); rip = ((rx*.30+ry*.95)*2.6).sin(); rip = rip*.5+.5; big = ((rx*.42+ry*.9)*.55).sin()*.5+.5
    fine = nz(nt, P, 1.6, 4., .7); c1 = mixc(nt, wn.step(.3, .7), (.80, .50, .235), (.70, .385, .15)); c2 = mixc(nt, wn.step(.3, .7), (.33, .105, .035), (.25, .070, .022)); c = mixc(nt, par_s, c1, c2)
    c = mixc(nt, (rip*.42+fine*.45)*(near*.7+.3), c, vm(nt, "SCALE", c, .58)); h = rip*.30*near+big*.55+fine*.24*near+wx*.9
    if not wave:                                                                 # sand snakes: thin streams of sand that the wind drives low over the ground
        fr = keyed(nt, "t", [(600, 0), (1000, 400)], "LINEAR"); dw = nz(nt, vec(nt, x*.15+wx*4., (y+fr*2.6)*.018, 0.), 1., 4., .64).step(.50, .70)*nz(nt, vec(nt, x*.022, (y+fr*1.8)*.010, 5.), 1., 2.).step(.40, .62)*(cd*-1/240.).exp()*keyed(nt, "wind", [(HIT, 1), (HIT+12, 0)]); c = mixc(nt, dw*.62, c, (.95, .68, .40)); h = h*(1-dw*.5)
    if wave:                                                                     # running sand: lobes and rills that pour up the face and over the lip
        u = geoat(nt, "u"); sv = geoat(nt, "s"); fr = keyed(nt, "t", [(600, 0), (1000, 400)], "LINEAR"); tk = sv.step(76., 60.); mea = (nz(nt, vec(nt, u, sv-fr*.9, 3.), .10, 3., col=False)-.5)*9.; U_ = u+mea*.35; V_ = sv-fr*1.15
        s1 = nz(nt, vec(nt, U_, V_*.13, 0.), .95, 5., .62); s2 = nz(nt, vec(nt, U_, V_*.10, 9.), 3.4, 4., .65); gr = nz(nt, vec(nt, u, V_, 4.), 5.0, 3., .8); r1 = 1-((s1-.5).abs()*5).min(1); r2 = 1-((s2-.5).abs()*5).min(1)
        tr_ = ((V_+mea*1.6+nz(nt, vec(nt, u, V_*.2, 1.), .35, 3.)*7.)/8.5)._m("FRACT"); lipl = tr_.step(.90, .985)*(1-tr_.step(.985, 1.)); und = 1-tr_.step(.0, .22)                       # small avalanches: a lit lip and a shadow below it
        w = mixc(nt, s1.step(.30, .70), (.62, .35, .14), (.93, .62, .31)); w = mixc(nt, r1*.36, w, vm(nt, "SCALE", w, .34)); w = mixc(nt, r2*.32, w, vm(nt, "SCALE", w, .42)); w = mixc(nt, und*.34, w, vm(nt, "SCALE", w, .42)); w = mixc(nt, gr.step(.46, .72)*.42, w, vm(nt, "SCALE", w, .45)); w = mixc(nt, gr.step(.52, .34)*.45, w, (.98, .70, .40)); w = mixc(nt, lipl*nz(nt, vec(nt, u, V_*.3, 6.), .16, 3.).step(.42, .60)*.55, w, (1., .72, .40)); c = mixc(nt, tk, c, w)
        h = h*(1-tk)+(s1*1.6-r1*.8-r2*.35+gr*.25+tr_*.9)*tk
    sand = bsdf(nt, Base_Color=c, Roughness=.85, Normal=bump(nt, h, .75, .9), Sheen_Weight=.25, Sheen_Roughness=.5, Sheen_Tint=(1., .75, .45))
    if wave:
        tl = node(nt, "ShaderNodeBsdfTranslucent", {0: vm(nt, "MULTIPLY", c, (1.25, .92, .58))}); mx = node(nt, "ShaderNodeMixShader", {0: geoat(nt, "thin")*.5}); nt.links.new(sand, mx.inputs[1]); nt.links.new(tl.outputs[0], mx.inputs[2]); finish(nt, mx.outputs[0]); return m
    # glass: light squares pale gold glass, dark squares black mirror, gold seams
    seam = 1-ed.step(.0055, .0075); gw = nz(nt, P, .02, 2.); gc = mixc(nt, par, (.88, .78, .60), (.17, .175, .19)); gc = mixc(nt, gw.step(.4, .7)*.35, gc, vm(nt, "SCALE", gc, .72)); gc = mixc(nt, seam, gc, GOLD); crack = nz(nt, P, .10, 5., .62, 1.); em = (ht**1.5*(crack.step(.32, .66)*.62+.22)+(ht-.86).max(0)*4.2).min(1)
    # what the heat left behind: honey and smoke in the pale squares, gold lightning (fulgurite) in the black ones, still glowing for a while
    def crk(sc, w, d_, o_=0.):
        v = node(nt, "ShaderNodeTexVoronoi", {"Scale": sc}, feature="DISTANCE_TO_EDGE"); put(nt, vm(nt, "ADD", vm(nt, "ADD", P, (o_, o_*.7, 0.)), vm(nt, "SCALE", vm(nt, "SUBTRACT", nz(nt, P, sc*1.7, 6., .68, col=True), (.5, .5, .5)), d_)), v.inputs["Vector"]); return out(v).step(w, w*.25)
    ck = (crk(.030, .012, 26.)).max(crk(.095, .010, 9., 31.)*.75).max(crk(.30, .008, 3., 77.)*.4*(cd*-1/170.).exp()); hon = nz(nt, P, .022, 6., .62, 1.3); bub = node(nt, "ShaderNodeTexVoronoi", {"Scale": .55}); put(nt, P, bub.inputs["Vector"]); bb = out(bub).step(.13, .09)*nz(nt, P, .06, 2.).step(.50, .60)
    lt = mixc(nt, hon.step(.42, .62), (.90, .83, .70), (.84, .68, .45)); lt = mixc(nt, (ck*.8).max(bb*.6), lt, (.98, .95, .88)); dk = mixc(nt, hon.step(.45, .7), (.005, .026, .080), (.009, .060, .130)); dk = mixc(nt, ck.max(bb*.4), dk, (1., .70, .26)); gc = mixc(nt, par, lt, dk); gc = mixc(nt, seam, gc, GOLD); cool = keyed(nt, "cool", [(RING, 1), (GATE-6, .75), (GATE+22, 0)], "LINEAR"); em = em.max(ck*cool*.62*(1-seam)*par)
    # the wind drives thin streams of sand over the cooled glass
    fs = keyed(nt, "film", [(890, 0), (898, 1)], "LINEAR"); ft = keyed(nt, "ft", [(600, 0), (1000, 400)], "LINEAR"); al_, ac_ = x*.62+y*.78, x*-.78+y*.62; wq = (nz(nt, P, .035, 2.)-.5)*9.
    film = nz(nt, vec(nt, ac_*.13+wq*.35, (al_+ft*2.5)*.017, 0.), 1., 5., .66).step(.485, .64)*nz(nt, vec(nt, ac_*.022, (al_+ft*1.8)*.011, 5.), 1., 2.).step(.38, .60)*nz(nt, vec(nt, ac_*2.6, (al_+ft*2.5)*.55, 2.), 1., 3., .8).step(.34, .60)
    film = (film.max(ed.step(.030, .004)*nz(nt, P, 1.4, 3., .8).step(.45, .62)*.6)*fs).min(.88)*(1-em.step(.02, .2))
    gb = bsdf(nt, Base_Color=mixc(nt, film, mixc(nt, em.step(.1, .6), gc, (.02, .01, .008)), (.74, .49, .25)), Metallic=seam.max(ck*par).max((1-par)*.55)*(1-film), Roughness=(seam*.2+.010+ck*.10).max(film*.8), IOR=2.1, Normal=bump(nt, gw*3.+nz(nt, P, .11, 1.)*.2, .05, 1.), Emission_Color=mixc(nt, em.step(.015, .10), (.03, .22, .60), fire(nt, em)), Emission_Strength=(em**1.6*3.6).max(par*(1-seam)*(hon.step(.40, .70)*.17+.04)*(1-em.step(.015, .10))))
    mx = node(nt, "ShaderNodeMixShader", {0: gl}); nt.links.new(sand, mx.inputs[1]); nt.links.new(gb, mx.inputs[2]); finish(nt, mx.outputs[0]); return m
def terrain(cam, col_, hi=True):
    d = 1.15 if hi else 3.; X_ = axis(-2600, 2600, -125, 125, d); Y_ = axis(-2900, 2600, -330, 130, d); x, y = np.meshgrid(X_, Y_, indexing="ij"); z = dune(x.ravel(), y.ravel()); V = np.stack([x.ravel(), y.ravel(), z], 1); m, n = x.shape
    i, j = np.meshgrid(np.arange(m-1), np.arange(n-1), indexing="ij"); q = (i*n+j).ravel(); me = army.mesh("RK_sand", V, [np.stack([q, q+n, q+n+1, q+1], -1)], [m_sand()], sharp=None); o = obj("RK_sand", me, col_)
    g, gi, go = gtree("RK_sand_move"); f = frame(g); px, py, pz = xyz(g, out(node(g, "GeometryNodeInputPosition"))); F_ = keyed(g, "drive", [(k, F(k)) for k in range(FIRST-2, SNAP+3)], "LINEAR"); y = py-F_
    # trench behind the fort, berms at its sides, heap in front
    ax_ = px.abs(); beh = y.step(6., -30.); fade = y.step(-900., -120.); tr = beh*(ax_.step(36., 27.)*-1*(pz.max(0)*.8+3.5)+((ax_-41)/6.5)._m("POWER", 2.).__mul__(-1).exp()*8.)*(fade*.8+.2)*keyed(g, "fill", [(HIT+20, 1), (SNAP-2, 0)])
    dd = (px*px+(py-GY)*(py-GY)).sqrt(); R = keyed(g, "shock", [(HIT, 0), (HIT+4, 60), (HIT+14, 150), (HIT+60, 420)], "LINEAR"); amp = keyed(g, "shock_amp", [(HIT, 0), (HIT+1, 13), (HIT+14, 9), (HIT+60, 0)], "LINEAR")
    sw = (((dd-R)/11.)**2*-1).exp()*amp
    GR = keyed(g, "ring", [(k, rg(k)) for k in range(RING-1, X+1)], "LINEAR"); dg = (px*px+py*py).sqrt(); wob = E(g, node(g, "ShaderNodeTexNoise", {"Vector": out(node(g, "GeometryNodeInputPosition")), "Scale": .035}).outputs[0]); dg = dg+(wob-.5)*22
    gl = (GR-dg).step(-1., 5.)*GR.gt(1.); ridge = (((dg-GR)/6.)**2*-1).exp()*GR.gt(1.)*5.5; heat = ((dg-GR)*(1/34.)).min(0).exp()*gl
    nz_ = pz+tr+sw; nz_ = nz_*(1-gl)+ridge; sp = node(g, "GeometryNodeSetPosition"); g.links.new(gi.outputs[0], sp.inputs[0]); put(g, vec(g, px, py, nz_), sp.inputs["Position"])
    s = store(g, sp.outputs[0], "glass", gl); s = store(g, s, "rk_heat", heat); s = store(g, s, "shock", sw/13.); g.links.new(s, go.inputs[0]); o.modifiers.new("sand", "NODES").node_group = g; print("SAND verts", len(V), flush=True); return o

# ------------------------------------------------------------------ the bow wave
HULL = 31.0
def crest(u):
    """u -1..1 along the crest -> position (x, y) in the fort's frame, outward normal, height. Around the prow it follows the hull, then it trails back as a wake"""
    a = np.asarray(u, float)*3.4; s = np.sign(a); b = np.abs(a); a1 = 1.45; c = np.minimum(b, a1); t = np.maximum(b-a1, 0); x = np.sin(c)*HULL; y = np.cos(c)*HULL; dx, dy = np.cos(a1-.30), -np.sin(a1-.30)*1.; L = t*92
    dx, dy = math.cos(a1+.0)*1+.24, -math.sin(a1); n = math.hypot(dx, dy); dx, dy = dx/n, dy/n; x = x+dx*L; y = y+dy*L; k = np.clip(t/.25, 0, 1); nx = np.sin(c)*(1-k)+(-dy)*k; ny = np.cos(c)*(1-k)+dx*k; q = np.hypot(nx, ny)
    h = (21.5+9*np.exp(-((b-.72)/.42)**2))*np.exp(-np.maximum(b-1.1, 0)*.95); return x*s, y, nx/q*s, ny/q, h, b
PROF = [(0., .62), (.6, .82), (2.2, .97), (5., 1.03), (8.2, 1.0), (10.6, .90), (11.4, .78), (10.2, .70), (8.6, .60), (8.8, .46), (11., .31), (15.5, .18), (23., .08), (34., .02), (50., -.06)]
def wave(cam, col_, fort, hi=True):
    N, M = (1500, 240) if hi else (240, 50); u = np.linspace(-1, 1, N); x, y, nx, ny, h, b = crest(u); pr = np.array(PROF); L = np.r_[0, np.cumsum(np.hypot(np.diff(pr[:, 0]), np.diff(pr[:, 1]*26)))]; s = np.linspace(0, L[-1], M)
    from numpy import interp; k = 9; d = interp(s, L, pr[:, 0]); z = interp(s, L, pr[:, 1]); ker = np.hanning(k); ker /= ker.sum(); sm = lambda v: np.convolve(np.r_[np.full(k//2, v[0]), v, np.full(k//2, v[-1])], ker, "valid"); d, z = sm(d), sm(z)
    wd = (.75+.75*np.clip(b/1.6, 0, 1.6))[:, None]; hh = h[:, None]; D = d[None]*wd*(.55+.45*hh/26); X_ = x[:, None]+nx[:, None]*D; Y_ = y[:, None]+ny[:, None]*D; Z = z[None]*hh; V = np.stack([X_, Y_, Z], -1); du = np.gradient(V, axis=0); ds = np.gradient(V, axis=1); nn = np.cross(ds, du); nn /= np.linalg.norm(nn, axis=-1)[..., None]+1e-9
    i, j = np.meshgrid(np.arange(N-1), np.arange(M-1), indexing="ij"); q = (i*M+j).ravel(); me = army.mesh("RK_wave", V.reshape(-1, 3), [np.stack([q, q+1, q+M+1, q+M], -1)], [m_sand(True)], sharp=None)
    ul = np.r_[0, np.cumsum(np.linalg.norm(np.diff(V[:, M//3], axis=0), axis=1))]; attr(me, "u", np.repeat(ul, M)); attr(me, "s", np.tile(s, N)); lip = np.exp(-((s-L[5])/9.)**2); attr(me, "thin", np.tile(np.exp(-((s-L[5])/5.5)**2), N)); attr(me, "k", (np.tile(.42+lip, N)*np.repeat(h/26, M)*np.tile(army_ss(s, L[-1]-2, L[-1]-24.), N))); attr(me, "nn", nn.reshape(-1, 3), "FLOAT_VECTOR")
    o = obj("RK_wave", me, col_, fort); g, gi, go = gtree("RK_wave_move"); f = frame(g); P = out(node(g, "GeometryNodeInputPosition")); px, py, pz = xyz(g, P); a, b_, kk = att(g, "u"), att(g, "s"), att(g, "k")
    def N_(sx, ss, v, sc, w): n = node(g, "ShaderNodeTexNoise", {"Vector": vec(g, a*sx, b_*ss-f*v, w), "Scale": sc, "Detail": 3.}); return (out(n)-.5).abs()*2
    e = (1-N_(1., .55, .60, .15, 0.))*4.0-1.9+(1-N_(1., .6, .75, .42, 7.))*1.9-.8+(1-N_(1., .7, .85, 1.25, 3.))*.55; am = keyed(g, "amp", [(HIT, 1), (HIT+9, .12), (HIT+14, .0)]); spread = keyed(g, "spread", [(HIT, 0), (HIT+20, 1)])
    p2 = vm(g, "ADD", P, vm(g, "SCALE", att(g, "nn", "FLOAT_VECTOR"), e*kk)); x2, y2, z2 = xyz(g, p2); gu = ((f*.13+a*.09).sin()*.06+1); sp = node(g, "GeometryNodeSetPosition"); g.links.new(gi.outputs[0], sp.inputs[0]); put(g, vec(g, x2*(1+spread*.5), y2*(1+spread*.5), z2*am*gu-spread*3), sp.inputs["Position"]); g.links.new(sp.outputs[0], go.inputs[0]); o.modifiers.new("w", "NODES").node_group = g; visible(o, FIRST, HIT+20); return o
def m_grain():
    m, nt = mat("RK_grain"); r = E(nt, node(nt, "ShaderNodeObjectInfo").outputs["Random"]); c = geoat(nt, "gc"); finish(nt, bsdf(nt, Base_Color=mixc(nt, c, (.62, .34, .13), (.92, .62, .32)), Roughness=.9)); return m
def spray(cam, col_, fort, jets=640, fil=13, per=560):
    """curtains of sand thrown off the lip: jets of fine filaments, ballistic, left behind by the fort"""
    g_ = np.random.default_rng(8); uj = np.sign(g_.uniform(-1, 1, jets))*g_.uniform(0, 1, jets)**.8*.66; x, y, nx, ny, h, b = crest(uj); nf = jets*fil; n = nf*per; J = np.repeat(np.arange(jets), fil); FI = np.repeat(np.arange(nf), per)
    pw = g_.uniform(.35, 1.0, jets)**1.2*(h/26)*1.15; tang = np.stack([ny, -nx], 1)*np.sign(uj)[:, None]; vj = np.zeros((jets, 3)); vj[:, :2] = np.stack([nx, ny], 1)*(.66*pw)[:, None]+tang*(.28*g_.uniform(0, 1, jets))[:, None]; vj[:, 2] = .98*pw
    vf = vj[J]*g_.uniform(.62, 1.12, nf)[:, None]+g_.normal(0, .045, (nf, 3)); bf = np.stack([x+nx*8, y+ny*8, h*.95], 1)[J]+g_.normal(0, 1., (nf, 3))*np.array([1.3, 1.3, .4]); q = g_.random(n)
    v = vf[FI]*(1-.38*q[:, None]**2)+g_.normal(0, .016, (n, 3))*(1+2.5*q[:, None]); base = bf[FI]+g_.normal(0, .22, (n, 3)); T = g_.uniform(42, 74, jets); ph = g_.random(jets); s_ = .026+.040*g_.random(n)+.15*g_.random(n)**26
    me = points("RK_spray", base, vel=v, T=T[J][FI], ph=(ph[J][FI]+(q-.5)*.16+g_.normal(0, .012, n)) % 1., rr=s_, gc=g_.random(n)); o = obj("RK_spray", me, col_, fort); g, gi, go = gtree("RK_spray_move"); f = frame(g); T_ = att(g, "T"); age = (f/T_+att(g, "ph"))._m("FRACT")*T_; P = out(node(g, "GeometryNodeInputPosition"))
    drag = (age-(1-(age*-.05).exp())/.05)*-V0*.8; p = vm(g, "ADD", P, vm(g, "ADD", vm(g, "SCALE", att(g, "vel", "FLOAT_VECTOR"), age), vec(g, 0., drag, age*age*-.0165))); am = keyed(g, "on", [(HIT+2, 1), (HIT+16, 0)]); z = xyz(g, p)[2]
    mp = node(g, "GeometryNodeMeshToPoints"); sl = node(g, "GeometryNodeSeparateGeometry"); g.links.new(gi.outputs[0], sl.inputs[0]); put(g, z.gt(-1.), sl.inputs[1]); g.links.new(sl.outputs[0], mp.inputs["Mesh"]); put(g, p, mp.inputs["Position"]); dl = vm(g, "LENGTH", vm(g, "SUBTRACT", p, cam_local(g, cam)), o=1); put(g, att(g, "rr").min(dl*.0012)*((age/6).min(1))*am, mp.inputs["Radius"]); sm = node(g, "GeometryNodeSetMaterial", {"Material": m_grain()}); g.links.new(mp.outputs[0], sm.inputs[0]); g.links.new(sm.outputs[0], go.inputs[0]); me.materials.append(bpy.data.materials["RK_grain"])
    o.modifiers.new("s", "NODES").node_group = g; visible(o, FIRST, HIT+16); print("SPRAY grains", n, flush=True); return o

def blast(cam, col_, fil=6400, per=420):
    """the hit in the sand: thin curtains and tongues that shoot out sideways and up between the two giants and then hang (same slow clock as the shards)"""
    from rk_horse import TK
    g_ = np.random.default_rng(21); nj = 230; th = g_.uniform(.10, pi-.10, nj); sp = g_.uniform(1.1, 3.4, nj)*(1-.25*np.abs(np.cos(th))); vy = g_.normal(.25, .75, nj); J = g_.integers(0, nj, fil); n = fil*per; FI = np.repeat(np.arange(fil), per); k = g_.uniform(.45, 1.08, fil)**.8; q = g_.random(n)
    vf = np.stack([np.cos(th[J]+g_.normal(0, .035, fil))*sp[J]*k, vy[J]*k+g_.normal(0, .05, fil), np.sin(th[J])*sp[J]*k*.92+.2], 1); v = vf[FI]*(1-.72*q[:, None]**1.3)+g_.normal(0, .020, (n, 3))*(1+2*q[:, None]); x0 = np.cos(th[J])*24+g_.normal(0, 4., fil); base = np.stack([x0, -20+g_.normal(0, 4., fil), g_.uniform(0, 5, fil)], 1)[FI]+g_.normal(0, .5, (n, 3))
    s_ = .035+.055*g_.random(n)+.30*g_.random(n)**30; me = points("RK_blast", base, vel=v, rr=s_, gc=g_.random(n)); o = obj("RK_blast", me, col_); g, gi, go = gtree("RK_blast_move"); T = keyed(g, "T", TK); P = out(node(g, "GeometryNodeInputPosition")); p = vm(g, "ADD", P, vm(g, "ADD", vm(g, "SCALE", att(g, "vel", "FLOAT_VECTOR"), T), vec(g, 0., 0., T*T*-.026))); z = xyz(g, p)[2]
    dl = vm(g, "LENGTH", vm(g, "SUBTRACT", p, cam_local(g, cam)), o=1); mp = node(g, "GeometryNodeMeshToPoints"); sl = node(g, "GeometryNodeSeparateGeometry"); g.links.new(gi.outputs[0], sl.inputs[0]); near = keyed(g, "near", [(HIT, 7), (HIT+12, 10), (HIT+20, 75), (SNAP+6, 75)]); put(g, z.gt(-1.)*(dl-near).gt(0.), sl.inputs[1]); g.links.new(sl.outputs[0], mp.inputs["Mesh"]); put(g, p, mp.inputs["Position"]); put(g, att(g, "rr").min(dl*.0013)*(T/2).min(1), mp.inputs["Radius"]); sm = node(g, "GeometryNodeSetMaterial", {"Material": bpy.data.materials["RK_grain"]}); g.links.new(mp.outputs[0], sm.inputs[0]); g.links.new(sm.outputs[0], go.inputs[0]); me.materials.append(bpy.data.materials["RK_grain"])
    o.modifiers.new("s", "NODES").node_group = g; visible(o, HIT, SNAP+6); print("BLAST grains", n, flush=True); return o

def m_veil(name, clock):
    """thrown sand: streaks along the flight, torn edges, light shines through"""
    m, nt = mat(name); u, tu, sd, w_, k = (geoat(nt, q) for q in ("su", "tau", "seed", "sw", "kk")); x = u*w_+sd*97.; te = clock(nt)-tu
    n1 = nz(nt, vec(nt, x*.42, te*.10, sd*31.), 1., 2., .55); n2 = nz(nt, vec(nt, x*2.6, te*.20, sd*17.), 1., 3., .70); n3 = nz(nt, vec(nt, x*8., te*1.5, sd*5.), 1., 1., .8); th = k*.30+.30; al = (n1*.52+n2*.34+n3*.14).step(th, th+.24)*(1-u.abs()._m("POWER", 2.2)).max(0)*(1-k)._m("POWER", .8)*(k*12.).min(1)*geoat(nt, "op")
    c = mixc(nt, n2.step(.32, .68), (.46, .25, .105), (.86, .57, .30)); c = mixc(nt, n3.step(.45, .75)*.5, c, (.97, .72, .43)); d = node(nt, "ShaderNodeBsdfDiffuse", {0: c}); t = node(nt, "ShaderNodeBsdfTranslucent", {0: c}); mx = node(nt, "ShaderNodeMixShader", {0: .50}); nt.links.new(d.outputs[0], mx.inputs[1]); nt.links.new(t.outputs[0], mx.inputs[2]); tr = node(nt, "ShaderNodeBsdfTransparent"); m2 = node(nt, "ShaderNodeMixShader"); put(nt, al, m2.inputs[0]); nt.links.new(tr.outputs[0], m2.inputs[1]); nt.links.new(mx.outputs[0], m2.inputs[2]); o_ = node(nt, "ShaderNodeOutputMaterial"); nt.links.new(m2.outputs[0], o_.inputs[0]); return m
def _ribbon(name, nr, cols_, rows, pw, mats, **per):
    n = cols_*rows; q = np.arange(nr*n).reshape(nr, cols_, rows); F_ = np.stack([q[:, :-1, :-1], q[:, 1:, :-1], q[:, 1:, 1:], q[:, :-1, 1:]], -1).reshape(-1, 4); R = np.repeat(np.arange(nr), n); me = army.mesh(name, np.zeros((nr*n, 3)), [F_], mats, sharp=None)
    attr(me, "su", np.tile(np.repeat(np.linspace(-1, 1, cols_), rows), nr)); attr(me, "kk", np.tile(np.tile(np.linspace(0, 1, rows)**pw, cols_), nr))
    for k, v in per.items(): attr(me, k, v[R], "FLOAT_VECTOR" if v.ndim == 2 else "FLOAT")
    return me
def spray_veils(cam, col_, fort, nr=210):
    """the same jets as the grains, as torn sheets"""
    g_ = np.random.default_rng(18); uj = np.sign(g_.uniform(-1, 1, nr))*g_.uniform(0, 1, nr)**.8*.64; x, y, nx, ny, h, b = crest(uj); pw = g_.uniform(.40, 1.0, nr)**1.2*(h/26)*1.1; tg = np.stack([ny, -nx], 1)*np.sign(uj)[:, None]; v = np.zeros((nr, 3)); v[:, :2] = np.stack([nx, ny], 1)*(.60*pw)[:, None]+tg*(.24*g_.random(nr))[:, None]; v[:, 2] = .95*pw; B = np.stack([x+nx*8, y+ny*8, h*.93], 1); sd = np.concatenate([tg, np.zeros((nr, 1))], 1)
    mt = m_veil("RK_veil_spray", lambda nt: keyed(nt, "f", [(600, 600), (1000, 1000)], "LINEAR")); me = _ribbon("RK_spray_veils", nr, 8, 34, 1.1, [mt], vel=v, base=B, side=sd, seed=g_.random(nr), sw=g_.uniform(3., 9., nr), TM=g_.uniform(38, 62, nr)); o = obj("RK_spray_veils", me, col_, fort); g, gi, go = gtree("RK_spray_veils_move"); f = frame(g); k, sw, sd_ = att(g, "kk"), att(g, "sw"), att(g, "seed"); age = k*att(g, "TM"); V3 = "FLOAT_VECTOR"
    drag = (age-(1-(age*-.05).exp())/.05)*-V0*.8; wig = ((age*.16+sd_*40-f*.16).sin()*.5+(age*.31+sd_*90-f*.29).sin()*.25)*age*.035; P = vm(g, "ADD", vm(g, "ADD", att(g, "base", V3), vm(g, "SCALE", att(g, "vel", V3), age)), vm(g, "ADD", vm(g, "SCALE", att(g, "side", V3), att(g, "su")*sw*(k*1.9+.6)+wig), vec(g, 0., drag, age*age*-.0165+wig*.5))); s = store(g, gi.outputs[0], "tau", age); s = store(g, s, "op", keyed(g, "op", [(HIT+1, .80), (HIT+12, 0)])*((vm(g, "LENGTH", vm(g, "SUBTRACT", P, cam_local(g, cam)), o=1)-6)/14.).max(0).min(1))
    sp = node(g, "GeometryNodeSetPosition"); put(g, s, sp.inputs[0]); put(g, P, sp.inputs["Position"]); dg = node(g, "GeometryNodeDeleteGeometry", domain="POINT"); g.links.new(sp.outputs[0], dg.inputs[0]); put(g, xyz(g, P)[2].gt(-3)*-1+1, dg.inputs[1]); g.links.new(dg.outputs[0], go.inputs[0]); o.modifiers.new("v", "NODES").node_group = g; visible(o, FIRST, HIT+12); return o
def blast_veils(cam, col_, nr=190):
    """curtains of the hit, on the slow clock"""
    from rk_horse import TK
    g_ = np.random.default_rng(24); th = g_.uniform(.12, pi-.12, nr); sp_ = g_.uniform(1.0, 3.2, nr)*(1-.25*np.abs(np.cos(th))); v = np.stack([np.cos(th)*sp_, g_.normal(.25, .75, nr), np.sin(th)*sp_*.92+.2], 1); B = np.stack([np.cos(th)*24+g_.normal(0, 4., nr), -20+g_.normal(0, 4., nr), g_.uniform(-2, 4, nr)], 1); sd = np.cross(v, [0, 0, 1.]); sd /= np.linalg.norm(sd, axis=1)[:, None]
    mt = m_veil("RK_veil_blast", lambda nt: E(nt, node(nt, "ShaderNodeValue").outputs[0])); me = _ribbon("RK_blast_veils", nr, 8, 34, 1.0, [mt], vel=v, base=B, side=sd, seed=g_.random(nr), sw=g_.uniform(3., 10., nr)); o = obj("RK_blast_veils", me, col_); g, gi, go = gtree("RK_blast_veils_move"); T = keyed(g, "T", TK); k, sw, sd_ = att(g, "kk"), att(g, "sw"), att(g, "seed"); V3 = "FLOAT_VECTOR"; wig = ((k*7+sd_*40).sin()*.5+(k*15+sd_*90).sin()*.25)*k*T*.12
    P = vm(g, "ADD", vm(g, "ADD", att(g, "base", V3), vm(g, "SCALE", att(g, "vel", V3), T*(k*.80+.20))), vm(g, "ADD", vm(g, "SCALE", att(g, "side", V3), att(g, "su")*sw*(k*T*.06+.5)+wig), vec(g, 0., 0., T*T*-.026))); near = keyed(g, "near", [(HIT, 7), (HIT+12, 10), (HIT+20, 75), (SNAP+6, 75)]); dl = vm(g, "LENGTH", vm(g, "SUBTRACT", P, cam_local(g, cam)), o=1)
    s = store(g, gi.outputs[0], "tau", k*30); s = store(g, s, "op", keyed(g, "op", [(HIT, 0), (HIT+1, .85), (HIT+16, .7), (HIT+45, .0)])*((dl-near)/12.).max(0).min(1)); sp = node(g, "GeometryNodeSetPosition"); put(g, s, sp.inputs[0]); put(g, P, sp.inputs["Position"]); dg = node(g, "GeometryNodeDeleteGeometry", domain="POINT"); g.links.new(sp.outputs[0], dg.inputs[0]); put(g, xyz(g, P)[2].gt(-3)*(dl-near).gt(0)*-1+1, dg.inputs[1]); g.links.new(dg.outputs[0], go.inputs[0]); o.modifiers.new("v", "NODES").node_group = g; visible(o, HIT, HIT+45); return o
def air(cam, col_, n=90000, L=84.):
    """the storm in front of the wall: single grains that the wind whips past the lens (a box of air that travels with the camera, the grains themselves fly through the world)"""
    g_ = np.random.default_rng(55); p = g_.uniform(-L/2, L/2, (n, 3)); u = g_.random(n); wd = np.stack([g_.normal(.10, .16, n), -g_.uniform(1.0, 2.3, n), g_.normal(.02, .07, n)], 1); me = points("RK_air", p, wd=wd, ks=.00030+.00085*u**5, ph=g_.uniform(0, 6.28, n), gc=g_.random(n)); o = obj("RK_air", me, col_); g, gi, go = gtree("RK_air_move"); f = frame(g); c = cam_local(g, cam); P0 = out(node(g, "GeometryNodeInputPosition")); ph = att(g, "ph")
    q = vm(g, "ADD", vm(g, "ADD", P0, vm(g, "SCALE", att(g, "wd", "FLOAT_VECTOR"), f-600)), vec(g, (f*.13+ph).sin()*1.4, 0., (f*.17+ph*2).sin()*.9)); q = vm(g, "ADD", vm(g, "WRAP", vm(g, "SUBTRACT", q, c), (L/2,)*3, (-L/2,)*3), c); d = vm(g, "LENGTH", vm(g, "SUBTRACT", q, c), o=1); z = xyz(g, q)[2]; low = (z*-1/15.).exp()
    sl = node(g, "GeometryNodeSeparateGeometry"); g.links.new(gi.outputs[0], sl.inputs[0]); put(g, z.gt(.2)*(d-3.).gt(0)*(low-(ph/6.28)).gt(0), sl.inputs[1]); mp = node(g, "GeometryNodeMeshToPoints"); g.links.new(sl.outputs[0], mp.inputs["Mesh"]); put(g, q, mp.inputs["Position"]); put(g, d*att(g, "ks")*((L/2-d)/12.).max(0).min(1)*keyed(g, "on", [(720, 1), (733, 0)]), mp.inputs["Radius"])
    sm = node(g, "GeometryNodeSetMaterial", {"Material": bpy.data.materials["RK_grain"]}); g.links.new(mp.outputs[0], sm.inputs[0]); g.links.new(sm.outputs[0], go.inputs[0]); me.materials.append(bpy.data.materials["RK_grain"]); o.modifiers.new("s", "NODES").node_group = g; visible(o, FIRST, 733); return o
