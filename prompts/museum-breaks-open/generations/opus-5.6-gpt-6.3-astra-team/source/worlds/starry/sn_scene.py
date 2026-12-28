"""STARRY: the scene parts. Every function adds its objects to the open scene."""
from sn_lib import *
import sn_plan as PL, sn_house as HS, sn_mats as MT, time
from mathutils import Vector, Matrix, Quaternion
Z = np.load(W+r"\plan.npz"); F = Z["f"].astype(float); S1 = Z["S1"]; ss = PL.ss
def smooth_tangent_frames(d, up=(0, 0, 1.)):
    d = d/np.linalg.norm(d, axis=-1, keepdims=True); x = np.cross(np.broadcast_to(up, d.shape), d); x /= np.maximum(np.linalg.norm(x, axis=-1, keepdims=True), 1e-6); return d, x, np.cross(d, x)
# ---------------------------------------------------------------- ground
LANES = [np.array(p, float) for p in ([(2, 44), (5, 70), (8, 96), (14, 118), (18, 150), (22, 190), (26, 240)], [(8, 96), (30, 100), (50, 92), (66, 70)], [(14, 118), (-12, 122), (-30, 112)], [(18, 150), (44, 152), (70, 146)], [(5, 70), (26, 68), (44, 62), (60, 48)], [(2, 44), (-4, 32), (0, 20), (4, 2), (2, -30), (-7, -48), (-24, -62), (-34, -80), (-30, -96)])]
def lane_dist(x, y):
    d = np.full(np.shape(x), 1e9)
    for L in LANES:
        for a, b in zip(L[:-1], L[1:]): u = b-a; t = np.clip(((x-a[0])*u[0]+(y-a[1])*u[1])/(u@u), 0, 1); d = np.minimum(d, np.hypot(x-a[0]-t*u[0], y-a[1]-t*u[1]))
    return d
def ground():
    ax = np.unique(np.concatenate([np.linspace(-1600, -160, 60), np.linspace(-160, -50, 70), np.linspace(-50, 110, 320), np.linspace(110, 230, 80), np.linspace(230, 1700, 70)])); ay = np.unique(np.concatenate([np.linspace(-1200, -90, 40), np.linspace(-90, -10, 60), np.linspace(-10, 170, 360), np.linspace(170, 330, 100), np.linspace(330, 1900, 110)]))
    X, Y = np.meshgrid(ax, ay); r = np.random.default_rng(2); D = np.hypot(X-20, Y-90); z = PL.ground(X, Y); L = lane_dist(X, Y); from mathutils import noise
    P = np.stack([X/90, Y/90, 0*X], -1).reshape(-1, 3); n1 = np.array([noise.fractal(Vector(p), 1., 2.1, 5) for p in P]).reshape(X.shape); amp = np.clip((D-130)/260, 0, 1); z = z+n1*(amp*13+.0)+n1*.35-.16*np.exp(-(L/1.8)**2)
    v = np.stack([X, Y, z], -1).reshape(-1, 3); a, b = X.shape; i = np.arange(a*b).reshape(a, b); f = np.stack([i[:-1, :-1], i[:-1, 1:], i[1:, 1:], i[1:, :-1]], -1).reshape(-1, 4)
    m, nt = mat("SN_ground"); P = E(nt, node(nt, "ShaderNodeNewGeometry").outputs["Position"]); ln = attr(nt, "lane"); fr = attr(nt, "far"); uv = sc(nt, P, 1/2.6); ug = sc(nt, P, 1/3.1); n1, n2 = fbm(nt, P, .07, 6.), fbm(nt, P, .9, 6.)
    cob = E(nt, tex(nt, ph("cobblestone_floor_04", "diff"), uv, False).outputs[0]); gr = E(nt, tex(nt, ph("leafy_grass", "diff"), ug, False).outputs[0]); so = E(nt, tex(nt, ph("farm_soil", "diff"), ug, False).outputs[0]); k = (ln+(n2-.5)*.9).step(1.9, 1.35)
    cell = node(nt, "ShaderNodeTexVoronoi", {0: P, "Scale": .021, "Randomness": .9}, voronoi_dimensions="2D"); rc = xyz(nt, E(nt, cell.outputs[1])); th_ = rc[0]*3.14159; X_, Y_, _z = xyz(nt, P); row = ((X_*th_.cos()+Y_*th_.sin()+(n2-.5)*.7)*2.6).sin()*.5+.5; vine = rc[1].gt(.42)*(1-(ln-4.).step(2., 0.)*0-(ln*-1+7.).step(0., 3.))*attr(nt, "field")
    base = mixc(nt, (n1+(n2-.5)*.5).step(.36, .66), sc(nt, so, .30), sc(nt, mixc(nt, 1., gr, (.62, .84, .60), "MULTIPLY"), .26)); vin = mixc(nt, row.step(.42, .72), sc(nt, so, .26), mixc(nt, 1., gr, (.26, .46, .28), "MULTIPLY")); c = mixc(nt, vine, base, vin); fo = node(nt, "ShaderNodeTexVoronoi", {0: P, "Scale": .16}); tr_ = E(nt, fo.outputs[0]); far = ramp(nt, (fbm(nt, P, .035, 9., .68)*.8+(1-tr_*.9)*.25), [(.32, (.006, .012, .016)), (.5, (.020, .036, .036)), (.68, (.055, .078, .064))]); c = mixc(nt, fr, c, far); c = mixc(nt, k, c, sc(nt, cob, keyed(nt, "road", [(391, .20), (433, .20), (442, .50)]))); wet = k*n2.step(.30, .55); torn = (attr(nt, "pk")+(n2-.5)*.9).step(.35, .62); c = mixc(nt, torn, c, vm(nt, "MULTIPLY", sc(nt, so, 1.), sc(nt, (.27, .185, .125), n2.step(.25, .75)*.8+.45)))
    nm = node(nt, "ShaderNodeNormalMap", {"Strength": 1.2, "Color": tex(nt, ph("cobblestone_floor_04", "nor_gl"), uv).outputs[0]}); bp = node(nt, "ShaderNodeBump", {"Height": n2*(1-fr)*.12+torn*fbm(nt, P, 1.3, 8., .7)*.55+(fbm(nt, P, .05, 10., .7)*14.-tr_*6.)*fr, "Strength": 1., "Distance": 1.}); nx = node(nt, "ShaderNodeMix", data_type="VECTOR", factor_mode="UNIFORM"); put(nt, k, nx.inputs[0]); nt.links.new(bp.outputs[0], nx.inputs[4]); nt.links.new(nm.outputs[0], nx.inputs[5])
    hz = E(nt, node(nt, "ShaderNodeCameraData").outputs["View Distance"]).step(150, 1500)*.62; late = keyed(nt, "late", [(560, 0.), (590, 1.)]); gl = attr(nt, "glow")*keyed(nt, "lamps", [(391, 15.), (424, 12.), (433, 7.), (446, .8), (488, .8), (512, 1.7), (596, 3.), (608, 9.), (623, 8.), (640, 0.)]); s = bsdf(nt, Base_Color=c, Roughness=.92-wet*.80, Normal=nx.outputs[1], Emission_Color=mixc(nt, 1., c, (1., .50, .14), "MULTIPLY"), Emission_Strength=gl*3.*(1-torn*.9)*(1-late+late*(k*.60+attr(nt, "pm")*n2.step(.34, .58)*keyed(nt, "foot", [(560, .20), (616, .20), (624, .40)])))); mx = node(nt, "ShaderNodeMixShader", {0: hz}); nt.links.new(s.outputs[0], mx.inputs[1]); nt.links.new(emis(nt, (.007, .026, .13), 1.).outputs[0], mx.inputs[2]); vd = E(nt, node(nt, "ShaderNodeCameraData").outputs["View Distance"]); eat = keyed(nt, "eat", [(553, 0.), (567, 1.), (602, 1.), (608, 0.), (634, 0.), (652, 1.)])*(vd+(n1-.5)*320.).step(330., 760.); m2 = node(nt, "ShaderNodeMixShader", {0: eat}); nt.links.new(mx.outputs[0], m2.inputs[1]); nt.links.new(node(nt, "ShaderNodeBsdfTransparent").outputs[0], m2.inputs[2]); surf(nt, m2)
    H = PL.village(); rg = np.random.default_rng(3); gw = np.zeros(X.shape); nr = D < 220
    for h in H: d_ = np.hypot(X[nr]-h[0], Y[nr]-h[1]); gw[nr] += rg.uniform(.2, 1.)*np.exp(-np.maximum(d_-5.5, 0)/3.6)
    d_ = np.hypot(X-PL.CHURCH[0], Y-PL.CHURCH[1]); gw += 1.6*np.exp(-np.maximum(d_-10, 0)/6.)
    dz, tp, pm = pits(X, Y); g, gi, go = gtree("SN_pits_gn"); fk = ((gframe(g)-ga(g, "tp")+1.5)/4.).step(0., 1.); s_ = store(g, gi.outputs[0], "pk", ga(g, "pm")*fk); sp = node(g, "GeometryNodeSetPosition"); g.links.new(s_, sp.inputs[0]); put(g, vec(g, 0., 0., ga(g, "dz")*fk), sp.inputs["Offset"]); g.links.new(sp.outputs[0], go.inputs[0])
    o = obj("SN_ground", mesh("SN_ground", v, f, [m], attrs={"dz": ("POINT", dz.ravel()), "tp": ("POINT", tp.ravel()), "pm": ("POINT", pm.ravel()), "glow": ("POINT", np.minimum(gw, 2.2).ravel()), "field": ("POINT", ss(np.abs(gw), .30, .05).ravel()), "lane": ("POINT", np.minimum(L, 20).ravel()), "far": ("POINT", ss(D, 150, 330).ravel())}, smooth=True)); mod(o, g); return o
# ---------------------------------------------------------------- everything that is torn off flies with one formula (= sn_plan.orbit)
def flock_tree(name, coll):
    g, gi, go = gtree(name); f = gframe(g); a = lambda n, v=False: ga(g, n, v); age = (f-a("t0")).max(0.); k = (age/a("T")).step(0, 1); an = a("a0")-a("turns")*(age/60.)*(age*.012+1); sh = 1-(f.step(664, 694))*.62; y = a("yy")+(a("yy")*-1+(S1[1]-4))*f.step(660, 700)*.75; r = (a("rho")*sh).max(a("rmin")*f.step(648, 674))
    q = vec(g, r*an.cos()+S1[0], y, r*an.sin()+S1[2]); p0 = E(g, node(g, "GeometryNodeInputPosition").outputs[0]); up = age*age*.055*(1-age.step(14, 40))*(1-k); d = add(g, add(g, sc(g, p0, 1-k), sc(g, q, k)), vec(g, 0., 0., up))
    sp = node(g, "GeometryNodeSetPosition"); g.links.new(gi.outputs[0], sp.inputs[0]); put(g, d, sp.inputs["Position"])
    e = node(g, "FunctionNodeAxisAngleToRotation", {"Axis": a("sax", True), "Angle": a("spin")*(age*age/(age+14))}); rz = node(g, "FunctionNodeEulerToRotation", {0: vec(g, 0., 0., a("yaw"))}); ro = node(g, "FunctionNodeRotateRotation", {0: rz.outputs[0], 1: e.outputs[0]}, rotation_space="GLOBAL")
    geo = sp.outputs[0]
    n = instancer(g, geo, coll, node(g, "FunctionNodeFloatToInt", {0: a("idx")}).outputs[0], ro.outputs[0], vec(g, a("size"), a("size"), a("size"))); g.links.new(n, go.inputs[0]); return g
def flock(name, P, coll, idx, yaw, size, seed, extra=None, spin=.02, **over):
    n = len(P); r = np.random.default_rng(seed); O = dict(zip(("t0", "rho", "yy", "a0", "turns", "T"), PL.orbits(P, seed))); O.update(over); sax = r.normal(0, 1, (n, 3)); sax /= np.linalg.norm(sax, axis=1)[:, None]
    O.setdefault("rmin", 33.); A = {**{k: np.broadcast_to(np.asarray(v, float), (n,)) for k, v in O.items()}, "idx": idx, "yaw": yaw, "size": np.broadcast_to(np.asarray(size, float), (n,)), "spin": r.uniform(.5, 1.5, n)*spin, "sax": sax, **(extra or {})}
    return mod(points(name, P, A), flock_tree(name+"_gn", coll))
def village():
    M_ = MT.houses(); H = PL.village(); r = np.random.default_rng(8); lib = hidden("SN_houses"); dims = [(8, 11, 5.4), (9, 12, 5.8), (7.4, 9.4, 4.8), (8.6, 13, 6.4), (7, 10, 6.6), (9.6, 11, 5.2), (8.2, 9.6, 5.9), (7.8, 12.4, 5.0)]
    for i, d in enumerate(dims):
        m, ch = HS.house(*d, seed=i+1); v, f, mi, uv, rn = m.arrays(); obj("SN_house_%d" % i, mesh("SN_house_%d" % i, v, f, M_, mi, uv, {"rnd": ("FACE", rn)}), lib)
    m = HS.church(); v, f, mi, uv, rn = m.arrays(); ch = hidden("SN_churches"); obj("SN_church_0", mesh("SN_church", v, f, M_, mi, uv, {"rnd": ("FACE", rn)}), ch)
    n = len(H); P = np.stack([H[:, 0], H[:, 1], PL.ground(H[:, 0], H[:, 1])-.05], -1); idx = np.array([int(np.argmin([(a-h[2])**2+(b-h[3])**2+3*(c-h[4])**2 for a, b, c in dims])) for h in H]); idx[9:] = (idx[9:]+r.integers(0, 8, n-9)) % 8
    G = PL.star_track("G")[0]; I = PL.star_track("I")[0]; dG = np.hypot(G[None, :, 0]-P[:, None, 0], G[None, :, 1]-P[:, None, 1]); on = F[np.argmin(np.where(F[None] < 480, 1e9, dG), 1)]+r.uniform(-3, 5, n); on = np.minimum(on, 474+np.hypot(P[:, 0]-50, P[:, 1]-230)*.16+r.uniform(0, 8, n)+12)
    hero = {q[0]: q for q in PL.HERO}; keep = np.array([i not in hero for i in range(n)]); lit = (r.random(n) < .62)*r.uniform(.5, 1.2, n)
    flock("SN_village", P, lib, idx, H[:, 5], np.where(keep, 1., 0.), 5, {"lit": lit, "t_on": on}, spin=.022)
    for i, tp, sd, up in PL.HERO:                                            # five houses that pass close to the lens while the village is torn off
        L_, A_, t0 = PL.hero_track(i); o = points("SN_hero_%d" % i, np.zeros((1, 3)), dict(idx=np.array([idx[i]]), lit=np.ones(1), t_on=np.array([on[i]]))); g, gi, go = gtree("SN_hero_gn_%d" % i); g.links.new(instancer(g, gi.outputs[0], lib, node(g, "FunctionNodeFloatToInt", {0: ga(g, "idx")}).outputs[0], (0., 0., 0.), (1., 1., 1.)), go.inputs[0]); mod(o, g); bake(o, "location", F, L_); bake(o, "rotation_euler", F, A_); show(o, 391, int(tp)+6)
    c = np.array([[*PL.CHURCH, float(PL.ground(*PL.CHURCH))]]); flock("SN_church", c, ch, np.zeros(1), np.array([.10]), 1., 6, {"lit": np.ones(1), "t_on": np.array([496.])}, spin=.016, rmin=np.array([56.]), t0=np.array([624.]), rho=np.array([62.]), yy=np.array([268.]), a0=np.array([3.9]), turns=np.array([PL.TURNS]), T=np.array([30.]))
    return M_, H
# ---------------------------------------------------------------- leaves
def spray(name, seed, L=1., n=58, lf=9, w=.020, mats=()):
    """a cypress spray: stem with upswept branchlets full of small scales"""
    r = np.random.default_rng(seed); V, Q, k = [], [], 0; tone = []
    for i in range(n):
        t = (i+.5)/n; a = i*2.39996+r.normal(0, .3); up = np.radians(r.uniform(28, 52)); d = np.array([np.cos(a)*np.sin(up), np.sin(a)*np.sin(up), np.cos(up)]); b = np.array([0, 0, t*L*.82]); ln = L*(.34*(1-t)**.7+.10)*r.uniform(.7, 1.2); s = np.cross(d, [0, 0, 1.]); s /= np.linalg.norm(s)+1e-9; u = np.cross(s, d); tn = r.random()
        for j in range(lf):
            q = (j+.5)/lf; c = b+d*ln*q+np.array([0, 0, .06*q*q*L]); wd = w*L*(1.15-q*.75)*r.uniform(.8, 1.25); hl = ln/lf*1.25; ph_ = r.uniform(0, 3.14); e = s*np.cos(ph_)+u*np.sin(ph_)
            V += [c-d*hl*.5, c+e*wd, c+d*hl*.75, c-e*wd]; Q.append((k, k+1, k+2, k+3)); k += 4; tone += [tn*.6+.4*q]*4
    V += [(.012*L, 0, -.1), (-.006*L, .01*L, -.1), (-.006*L, -.01*L, -.1), (0, 0, L*.8)]; tone += [0]*4; me = mesh(name, np.array(V), Q+[(k, k+1, k+3), (k+1, k+2, k+3), (k+2, k, k+3)], mats, attrs={"tone": ("POINT", np.array(tone))}); return me
def leaf_mat(name, dark, mid, tip, gold=False):
    m, nt = mat(name); t = attr(nt, "tone"); rn = E(nt, node(nt, "ShaderNodeObjectInfo").outputs["Random"]); c = ramp(nt, t*.75+rn*.25, [(0, dark), (.55, mid), (1, tip)]); d = bsdf(nt, Base_Color=c, Roughness=.5, Specular_IOR_Level=.35); tr = node(nt, "ShaderNodeBsdfTranslucent", {0: sc(nt, c, 1.6)}); mx = node(nt, "ShaderNodeMixShader", {0: .30}); nt.links.new(d.outputs[0], mx.inputs[1]); nt.links.new(tr.outputs[0], mx.inputs[2]); s = mx
    if gold:                                                           # embers: the front of the fire runs up with the tip
        b = attr(nt, "burn", "INSTANCER"); b = (b+(rn-.5)*.45*b.step(0., .25)).step(.28, .92); e = emis(nt, mixc(nt, b, (.75, .045, 0.), (2.7, 1.15, 0.)), b*(b*.7+.3)*(t*.8+.2)); ad = node(nt, "ShaderNodeAddShader"); nt.links.new(mx.outputs[0], ad.inputs[0]); nt.links.new(e.outputs[0], ad.inputs[1]); s = ad
    surf(nt, s); return m
def cyp_shape(g, L, l, ph, fr):
    """radius of the skin and sideways swing of the axis at arc length l: twisted tongues that writhe upwards while it grows"""
    d = L-l; tl = L.step(26, 120, 24., 66.); rm = L.step(26, 70, 2.35, 6.6); sh = (d/tl).max(0.).min(1.); wr = keyed(g, "writhe", [(391, 0.), (528, 0.), (580, 13.), (691, 20.)], "LINEAR"); big = L.step(27, 60)
    nz = fbm(g, vec(g, ph.cos()*1.3, ph.sin()*1.3, l*.085-wr*.22), 1.4, 3.); foot = l.step(0., 7., .55, 1.); prof = (sh*14).min(1.)*.08+sh.step(.03, L.step(26, 90, 1.22, .92))*.95; tongue = ((ph*3+l*(.35-big*.17)+nz*4-wr*.8).sin()*.5+.5)**2.
    R_ = rm*prof*foot*(nz*.95+.26-big*.14+tongue*(big*.42+.80)*prof); sw = big*(d/70.).step(0., .35)*(1-(d/110.).step(.5, 1.)*.6)*3.4; w = vec(g, (l*.075-wr*.9).sin()*sw, (l*.06-wr*.7+1.).cos()*sw, 0.); return d, R_, w, prof, tongue
GROW = [(391, 26.), (527, 26.), (532, 31.), (538, 62.), (545, 118.), (552, 180.), (559, 228.), (564, 244.), (569, 248.), (576, 248.), (582, 26.)]
def cypress():
    lib = hidden("SN_sprays"); m = leaf_mat("SN_cypress", (.008, .016, .010), (.028, .060, .032), (.075, .125, .055), True)
    for i in range(4): obj("SN_spray_%d" % i, spray("SN_spray_%d" % i, i, mats=[m]), lib)
    r = np.random.default_rng(4); s = np.linspace(0, 1, 2000); A = PL.cyp_axis(s); arc = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(A, axis=0), axis=1))]); LT = arc[-1]; print("cypress axis", LT)
    dens = lambda l: np.where(l < 30, 260., 330.); N = int(30*260+(LT-30)*330); l = np.sort(np.concatenate([r.uniform(0, 30, int(30*260)), r.uniform(30, LT, int((LT-30)*330))])); n = len(l); sv = np.interp(l, arc, s); P = PL.cyp_axis(sv); Tn = PL.cyp_axis(np.minimum(sv+.002, 1))-PL.cyp_axis(np.maximum(sv-.002, 0)); Tn /= np.linalg.norm(Tn, axis=1)[:, None]
    x = np.array([1., 0, 0])-Tn*Tn[:, :1]; x /= np.linalg.norm(x, axis=1)[:, None]; y = np.cross(Tn, x); ph_ = r.uniform(0, 2*np.pi, n); dr = np.cos(ph_)[:, None]*x+np.sin(ph_)[:, None]*y; rr = r.uniform(.12, 1., n)**.6
    A_ = dict(l=l, ph=ph_, rr=rr, dr=dr, tn=Tn, s0=np.where(l < 30, r.uniform(.7, 1.25, n), r.uniform(1.5, 2.7, n)), lift=0*l, off=0*P); nb, m_ = 84, 430          # side tongues that curl off the trunk like the flames of the painting
    lb = np.repeat(np.linspace(30, LT-16, nb)+r.normal(0, 1.5, nb), m_); u = r.random(nb*m_)**.8; Lb = np.repeat(r.uniform(13, 27, nb), m_); l2 = np.minimum(lb+u*Lb, LT-.5); pb = np.repeat(np.arange(nb)*2.39996+r.normal(0, .3, nb), m_)+u*np.repeat(r.normal(.35, .25, nb), m_); sv = np.interp(l2, arc, s); P2 = PL.cyp_axis(sv); T2 = PL.cyp_axis(np.minimum(sv+.002, 1))-PL.cyp_axis(np.maximum(sv-.002, 0)); T2 /= np.linalg.norm(T2, axis=1)[:, None]; x2 = np.array([1., 0, 0])-T2*T2[:, :1]; x2 /= np.linalg.norm(x2, axis=1)[:, None]; y2 = np.cross(T2, x2); d2 = np.cos(pb)[:, None]*x2+np.sin(pb)[:, None]*y2; t2 = np.cross(T2, d2); q = r.uniform(0, 6.283, nb*m_); rb = np.repeat(r.uniform(1.1, 1.9, nb), m_)*np.minimum(1, u*5)*(1-u)**.65*r.uniform(.3, 1, nb*m_)**.5
    B_ = dict(l=l2, ph=pb, rr=np.full(nb*m_, .55), dr=d2, tn=T2+d2*(.75*u-.25)[:, None], s0=r.uniform(1.1, 2.1, nb*m_)*(1-.45*u), lift=.6+np.repeat(r.uniform(4.5, 8.5, nb), m_)*u**1.7, off=(np.cos(q)[:, None]*d2+np.sin(q)[:, None]*t2)*rb[:, None]); P = np.concatenate([P, P2]); A_ = {k: np.concatenate([A_[k], B_[k]]) for k in A_}; n = len(P)
    o = points("SN_cypress", P, dict(A_, idx=r.integers(0, 4, n), yaw=r.uniform(0, 6.28, n)))
    g, gi, go = gtree("SN_cypress_gn"); a = lambda q, v=False: ga(g, q, v); L = keyed(g, "tip", GROW); fr = gframe(g); p0 = E(g, node(g, "GeometryNodeInputPosition").outputs[0]); d, R_, wv, prof, tong = cyp_shape(g, L, a("l"), a("ph"), fr); R_ = R_*a("rr")+a("lift")*prof; p0 = add(g, p0, wv); dirv = a("dr", True)
    geo = node(g, "GeometryNodeDeleteGeometry", {"Selection": node(g, "FunctionNodeCompare", {0: d, 1: 0.}, data_type="FLOAT", operation="LESS_THAN").outputs[0]}, domain="POINT"); g.links.new(gi.outputs[0], geo.inputs[0]); sp = node(g, "GeometryNodeSetPosition"); g.links.new(geo.outputs[0], sp.inputs[0]); put(g, add(g, add(g, p0, sc(g, dirv, R_)), sc(g, a("off", True), prof)), sp.inputs["Position"])
    sw = fbm(g, add(g, p0, vec(g, fr*.6, 0., fr*-.5)), .16, 2.)-.5; up = add(g, add(g, a("tn", True), sc(g, dirv, .42)), vec(g, sw*.7, sw*.5, 0.)); al = node(g, "FunctionNodeAlignRotationToVector", {"Vector": up}, axis="Z"); ro = node(g, "FunctionNodeRotateRotation", {0: node(g, "FunctionNodeEulerToRotation", {0: vec(g, 0., 0., a("yaw"))}).outputs[0], 1: al.outputs[0]}, rotation_space="GLOBAL")
    hot = keyed(g, "fire", [(524, 0.), (531, 1.), (585, 1.), (600, 0.)]); lick = fbm(g, vec(g, a("ph").cos()*2.6, a("ph").sin()*2.6, a("l")*.16-fr*.10), 1., 4., .62).step(.40, .60); inner = (tong*-1+1).step(.52, .90)*(1-a("lift").step(.2, 1.2))*lick; burn = hot*inner*((1-(d/150.).step(.1, 1.))*.8+((a("ph")+a("l")*.11-fr*.42).sin()*.5+.5)*.35).min(1.); s2 = store(g, sp.outputs[0], "burn", burn); si = a("s0")*(d/3.).step(0, 1); g.links.new(instancer(g, s2, lib, node(g, "FunctionNodeFloatToInt", {0: a("idx")}).outputs[0], ro.outputs[0], vec(g, si, si, si)), go.inputs[0]); mod(o, g)
    # the smaller flames round the foot, as in the painting: static
    B = []; base = PL.CYP
    for k_, (dx, dy, h, rad) in enumerate(((1.7, -1.0, 17.0, 1.05), (3.2, -.8, 14.2, 1.15), (4.5, -1.2, 11.6, 1.2), (5.8, -.9, 9.2, 1.15), (7.0, -.7, 6.8, 1.05), (8.1, -.4, 4.6, .9), (2.4, .7, 12.4, 1.3), (3.9, .5, 9.8, 1.3), (5.2, .3, 7.4, 1.3), (6.5, .2, 5.2, 1.2), (.6, -2.2, 12.5, 1.3), (2.1, -2.3, 9.4, 1.3), (3.6, -2.2, 7.0, 1.3), (5.0, -2.1, 5.0, 1.2), (-1.9, .5, 18.5, .95), (-3.3, -.5, 13.6, 1.05), (-4.6, -.2, 9.4, 1.05), (-5.7, .1, 6.0, .95), (-1.2, -1.6, 12.6, 1.3), (-2.6, -1.8, 8.8, 1.3), (1.0, 1.8, 13., 1.2))):          # pointed flames that lean on each other, highest at the trunk
        n = int(h*170); l = h*r.uniform(0, 1, n)**1.12; ph_ = r.uniform(0, 6.28, n); q = 1-l/h; tw = np.sin(ph_*2+l*1.1+k_*1.3); R0 = rad*(np.minimum(1, q*1.30)**1.25+.012)*np.where(l < 2, .72+.14*l, 1)*(1+.42*tw)*r.uniform(.4, 1, n)**.5; w = (.62*np.sin(l*.46+k_*1.7)+.26*np.sin(l*1.05+k_*2.9))*(l/h)**.9*(1+.05*h)+.055*np.sign(dx)*l*(l/h); w2 = .45*np.sin(l*.5+k_*2.3)*(l/h); B.append(np.stack([base[0]+dx*.86+w+R0*np.cos(ph_), base[1]+dy+w2+R0*np.sin(ph_), 0*l+l, np.cos(ph_)*(.15+.85*np.minimum(1, q*2.6)), np.sin(ph_)*(.15+.85*np.minimum(1, q*2.6)), .30+.70*np.minimum(1, q*2.9)], -1))
    B = np.concatenate(B); n = len(B); gz = PL.ground(B[:, 0]*0+base[0], B[:, 1]*0+base[1])-.6; o = points("SN_cypress_side", np.stack([B[:, 0], B[:, 1], B[:, 2]+gz], -1), dict(dr=np.stack([B[:, 3], B[:, 4], 0*gz], -1), idx=r.integers(0, 4, n), s0=r.uniform(.7, 1.25, n)*B[:, 5], yaw=r.uniform(0, 6.28, n)))
    g, gi, go = gtree("SN_cypress_side_gn"); a = lambda q, v=False: ga(g, q, v); al = node(g, "FunctionNodeAlignRotationToVector", {"Vector": add(g, sc(g, a("dr", True), .4), (0., 0., 1.))}, axis="Z"); ro = node(g, "FunctionNodeRotateRotation", {0: node(g, "FunctionNodeEulerToRotation", {0: vec(g, 0., 0., a("yaw"))}).outputs[0], 1: al.outputs[0]}, rotation_space="GLOBAL"); hot = keyed(g, "fire", [(524, 0.), (531, .75), (545, .5), (585, .2)]); g.links.new(instancer(g, store(g, gi.outputs[0], "burn", hot*(fbm(g, node(g, "GeometryNodeInputPosition").outputs[0], .5, 3.)).step(.52, .72)*.5), lib, node(g, "FunctionNodeFloatToInt", {0: a("idx")}).outputs[0], ro.outputs[0], vec(g, a("s0"), a("s0"), a("s0"))), go.inputs[0]); mod(o, g)
def cypress_piece(coll, K_):
    """static cypress for the other worlds, foot in the origin"""
    lib = hidden("SNP_sprays"); m = leaf_mat("SNP_cypress", (.008, .016, .010), (.028, .060, .032), (.075, .125, .055))
    for i in range(4): obj("SNP_spray_%d" % i, spray("SNP_spray_%d" % i, i, mats=[m]), lib)
    g, gi, go = gtree("SNP_cypress_gn"); a = lambda q, v=False: ga(g, q, v); al = node(g, "FunctionNodeAlignRotationToVector", {"Vector": add(g, sc(g, a("dr", True), .4), (0., 0., 1.))}, axis="Z"); ro = node(g, "FunctionNodeRotateRotation", {0: node(g, "FunctionNodeEulerToRotation", {0: vec(g, 0., 0., a("yaw"))}).outputs[0], 1: al.outputs[0]}, rotation_space="GLOBAL"); g.links.new(instancer(g, gi.outputs[0], lib, node(g, "FunctionNodeFloatToInt", {0: a("idx")}).outputs[0], ro.outputs[0], vec(g, a("s0"), a("s0"), a("s0"))), go.inputs[0])
    for lod, (q, w) in K_.items():
        r = np.random.default_rng(4); B = []
        for k_, (dx, dy, h, rad) in enumerate(((0, 0, 26., 2.4), (1.6, -1.2, 15.5, 1.5), (2.6, -.4, 12., 1.45), (-1.9, .6, 17., 1.4), (-2.6, -.6, 11., 1.4), (.6, 1.9, 13., 1.5), (.4, -2.2, 9.5, 1.4))):
            n = int(h*(300 if k_ == 0 else 150)*q); l = r.uniform(0, h, n); ph_ = r.uniform(0, 6.283, n); t = 1-l/h; R0 = rad*np.minimum(1, t*1.8)**.7*np.where(l < 3, .6+.133*l, 1)*(1+.30*np.sin(ph_*2+l*.7+k_)+.18*np.sin(ph_*3-l*1.3))*r.uniform(.5, 1, n)**.5; ww = .7*np.sin(l*.33+k_)*(l/h); B.append(np.stack([dx*(1-.4*l/h)+ww+R0*np.cos(ph_), dy+R0*np.sin(ph_), l, np.cos(ph_), np.sin(ph_)], -1))
        B = np.concatenate(B); n = len(B); c = coll("cypress", lod); o = mod(points("SNP_cypress_%d" % lod, B[:, :3], dict(dr=np.stack([B[:, 3], B[:, 4], 0*B[:, 0]], -1), idx=r.integers(0, 4, n), s0=r.uniform(.7, 1.25, n)*min(w, 1.9), yaw=r.uniform(0, 6.28, n))), g); col().objects.unlink(o); c.objects.link(o)
def bushes(H):
    """olive trees and round bushes between the houses"""
    lib = hidden("SN_trees"); m = leaf_mat("SN_olive", (.016, .026, .022), (.055, .080, .062), (.16, .20, .16)); r = np.random.default_rng(12); bark, nt = mat("SN_bark"); P = E(nt, node(nt, "ShaderNodeTexCoord").outputs["Object"]); n1 = fbm(nt, P, 5., 6.); surf(nt, bsdf(nt, Base_Color=ramp(nt, n1, [(.3, (.03, .022, .016)), (.7, (.13, .10, .075))]), Roughness=.9, Normal=node(nt, "ShaderNodeBump", {"Height": n1, "Strength": 1., "Distance": .1}).outputs[0]))
    for i in range(4):
        n = 5200; h = 3.1; c = np.array([[r.normal(0, 1.0), r.normal(0, 1.0), h+r.uniform(-.5, 1.1)] for _ in range(9)]); rad = r.uniform(.9, 1.6, 9); w = r.integers(0, 9, n); d = r.normal(0, 1, (n, 3)); d /= np.linalg.norm(d, axis=1)[:, None]; p = c[w]+d*(rad[w]*r.uniform(.55, 1.05, n)**.5)[:, None]; t = d+r.normal(0, .6, (n, 3)); t /= np.linalg.norm(t, axis=1)[:, None]; s = np.cross(t, r.normal(0, 1, (n, 3))); s /= np.linalg.norm(s, axis=1)[:, None]; L_ = r.uniform(.10, .19, n)[:, None]; wd = L_*.20; V = np.stack([p-t*L_, p+s*wd, p+t*L_, p-s*wd], 1).reshape(-1, 3); Q = np.arange(4*n).reshape(n, 4); k = 4*n; tone = np.repeat(np.clip((d[:, 2]*.5+.5)*.7+r.random(n)*.3, 0, 1), 4)
        tv, tq = [], [];
        for j in range(7):
            for q in range(10): a_ = 2*np.pi*q/10; R_ = .26*(1-j/9)*(1+.18*np.sin(3*a_+j)); tv.append((R_*np.cos(a_)+.12*np.sin(j*.9+i), R_*np.sin(a_)+.1*np.cos(j*.7+i), j*.5-.3))
        tq = [(k+j*10+q, k+j*10+(q+1) % 10, k+(j+1)*10+(q+1) % 10, k+(j+1)*10+q) for j in range(6) for q in range(10)]; me = mesh("SN_tree_%d" % i, np.concatenate([V, tv]), np.concatenate([Q, np.array(tq)]), [m, bark], np.r_[np.zeros(n), np.ones(60)], attrs={"tone": ("POINT", np.r_[tone, np.zeros(70)])}); obj("SN_tree_%d" % i, me, lib)
    N = 9000; x, y = r.normal(25, 62, N), r.uniform(22, 330, N); d = np.min(np.hypot(x[:, None]-H[None, :, 0], y[:, None]-H[None, :, 1]), 1); ok = (d > 7.2) & (lane_dist(x, y) > 3.4) & (np.hypot(x-PL.CHURCH[0], y-PL.CHURCH[1]) > 14) & (np.hypot(x-PL.CYP[0], y-PL.CYP[1]) > 13) & (np.hypot(x-20, y-22) > 15); x, y = x[ok], y[ok]; keep = []
    for i in range(len(x)):
        if len(keep) >= 330: break
        if all((x[i]-x[j])**2+(y[i]-y[j])**2 > 22 for j in keep[-330:]): keep.append(i)
    x, y = x[keep], y[keep]; n = len(x); P = np.stack([x, y, PL.ground(x, y)-.1], -1); flock("SN_bushes", P, lib, r.integers(0, 4, n), r.uniform(0, 6.28, n), r.uniform(.75, 1.45, n), 21, spin=.04)
def tuft(name, seed, mats, n=46, h=.55, spread=.30, lav=False):
    """grass tuft, or a lavender bush: grey-green dome with violet spikes"""
    r = np.random.default_rng(seed); V, Q, mi, tone = [], [], [], []; k = 0
    for i in range(n):
        a = r.uniform(0, 6.283); o = np.array([np.cos(a), np.sin(a), 0]); b = o*spread*r.random()**.6; ln = h*r.uniform(.55, 1.15); lean = r.uniform(.15, .75 if not lav else .95); w = (.011 if not lav else .008)*r.uniform(.8, 1.4); s_ = np.cross(o, [0, 0, 1.]); tn = r.random(); pts = [b+np.array([0, 0, 1.])*ln*t*(1-.25*lean*t)+o*lean*ln*t*t*.8 for t in (0, .4, .75, 1.)]
        for j, p in enumerate(pts): ww = w*(1-(j/3)**2*.85); V += [p-s_*ww, p+s_*ww]; tone += [tn*.6+.4*j/3]*2
        for j in range(3): Q.append((k+2*j, k+2*j+1, k+2*j+3, k+2*j+2)); mi.append(0)
        k += 8
        if lav:
            c = pts[-1]
            for j in range(4):
                z = np.array([0, 0, .034*j]); q = .017*(1-.18*j); an = j*.8; e1 = np.array([np.cos(an), np.sin(an), 0])*q; e2 = np.array([-np.sin(an), np.cos(an), 0])*q; V += [c+z-e1, c+z+e2, c+z+[0, 0, .04]+e1, c+z-e2]; Q.append((k, k+1, k+2, k+3)); mi.append(1); k += 4; tone += [r.random()]*4
    return mesh(name, np.array(V), np.array(Q), mats, mi, attrs={"tone": ("POINT", np.array(tone))})
def meadow(H):
    """grass near the lens and three lavender fields, rows 1.9 m apart"""
    r = np.random.default_rng(72); lib = hidden("SN_tufts"); g_ = leaf_mat("SN_grass", (.018, .030, .012), (.055, .085, .032), (.16, .17, .075)); lv = leaf_mat("SN_lavender", (.07, .035, .16), (.16, .085, .34), (.30, .18, .52)); st = leaf_mat("SN_lavleaf", (.03, .045, .035), (.07, .10, .075), (.13, .16, .12))
    for i in range(3): obj("SN_tuft_%d" % i, tuft("SN_tuft_%d" % i, i, [g_]), lib)
    for i in range(3, 5): obj("SN_tuft_%d" % i, tuft("SN_tuft_%d" % i, i, [st, lv], 90, .55, .16, True), lib)
    n = 95000; rad = 4+88*r.random(n)**.72; a = r.uniform(0, 6.283, n); keep = r.random(n) > ss(rad, 40, 90); rad, a = rad[keep], a[keep]; n = len(a); x, y = 14+rad*np.cos(a), 38+rad*np.sin(a); pts = [(x, y, r.integers(0, 3, n), r.uniform(.6, 1.5, n))]
    for cx, cy, w, d, an in ((-46, 62, 44, 62, .35), (74, 40, 46, 52, -.5), (-34, 8, 30, 34, 1.1), (92, 96, 34, 40, .2)):
        u, v = np.meshgrid(np.arange(-w/2, w/2, 1.9), np.arange(-d/2, d/2, .62)); u, v = u.ravel()+r.normal(0, .07, u.size), v.ravel()+r.normal(0, .10, u.size); c, s_ = np.cos(an), np.sin(an); pts.append((cx+u*c-v*s_, cy+u*s_+v*c, r.integers(3, 5, u.size), r.uniform(1.0, 1.5, u.size)))
    x, y, idx, k = [np.concatenate(q) for q in zip(*pts)]; dh = np.min(np.maximum(np.abs(x[:, None]-H[None, :, 0]), np.abs(y[:, None]-H[None, :, 1])), 1); ok = (dh > 6.3) & (lane_dist(x, y) > 1.7) & (np.hypot(x-PL.CHURCH[0], y-PL.CHURCH[1]) > 13); x, y, idx, k = x[ok], y[ok], idx[ok], k[ok]; n = len(x); print("meadow", n)
    from mathutils import noise; dd = np.hypot(x-20, y-90); nn = np.array([noise.fractal(Vector((u/90, v/90, 0.)), 1., 2.1, 5) for u, v in zip(x, y)]); P = np.stack([x, y, PL.ground(x, y)+nn*.35-.02], -1)
    g, gi, go = gtree("SN_meadow_gn"); q = ga(g, "size"); g.links.new(instancer(g, gi.outputs[0], lib, node(g, "FunctionNodeFloatToInt", {0: ga(g, "idx")}).outputs[0], node(g, "FunctionNodeEulerToRotation", {0: vec(g, 0., 0., ga(g, "yaw"))}).outputs[0], vec(g, q, q, q)), go.inputs[0]); o = mod(points("SN_meadow", P, dict(idx=idx, yaw=r.uniform(0, 6.28, n), size=k)), g); o.visible_shadow = True; return o
def show_gap(o, a, b):
    """hidden from frame a to b: the current has closed round the lens and swallowed the land"""
    for f, h in ((391, False), (a, True), (b+1, False)):
        for p in ("hide_render", "hide_viewport"): setattr(o, p, h); o.keyframe_insert(p, frame=f)
def groves(H):
    """woods and hedges on the slopes, tens of thousands of instances of the same four trees"""
    from mathutils import noise
    r = np.random.default_rng(44); lib = bpy.data.collections["SN_trees"]; n = 90000; rad = 90+1250*r.random(n)**.75; a = r.uniform(0, 6.283, n); x, y = 20+rad*np.cos(a), 110+rad*np.sin(a); d = np.min(np.hypot(x[:, None]-H[None, :, 0], y[:, None]-H[None, :, 1]), 1); q = np.array([noise.fractal(Vector((u/120, v/120, 4.)), 1., 2., 4) for u, v in zip(x, y)]); far = ss(rad, 200, 420); hedge = np.abs(np.sin(x*.035+np.sin(y*.02)*1.5)) < .05; ok = (d > 13) & (lane_dist(x, y) > 4) & (np.hypot(x-PL.CYP[0], y-PL.CYP[1]) > 26) & ((q > .30-.42*far) | (hedge & (far < .5)))
    x, y, rad = x[ok][:26000], y[ok][:26000], rad[ok][:26000]; n = len(x); P = np.stack([x, y, PL.ground(x, y)-.4], -1); gz = P[:, 2].copy(); dd = np.hypot(x-20, y-90); amp = np.clip((dd-130)/260, 0, 1); nn = np.array([noise.fractal(Vector((u/90, v/90, 0.)), 1., 2.1, 5) for u, v in zip(x, y)]); P[:, 2] = gz+nn*amp*13+nn*.35; print("groves", n)
    g, gi, go = gtree("SN_groves_gn"); ci = node(g, "GeometryNodeInputActiveCamera"); oi = node(g, "GeometryNodeObjectInfo", transform_space="RELATIVE"); g.links.new(ci.outputs[0], oi.inputs[0]); dl = vm(g, "LENGTH", vm(g, "SUBTRACT", E(g, node(g, "GeometryNodeInputPosition").outputs[0]), E(g, oi.outputs["Location"])), o=1); k = ga(g, "size")*(1-keyed(g, "eat", [(634, 0.), (652, 1.)])*dl.step(300., 620.)); g.links.new(instancer(g, gi.outputs[0], lib, node(g, "FunctionNodeFloatToInt", {0: ga(g, "idx")}).outputs[0], node(g, "FunctionNodeEulerToRotation", {0: vec(g, 0., 0., ga(g, "yaw"))}).outputs[0], vec(g, k, k, k*1.15)), go.inputs[0]); o_ = mod(points("SN_groves", P, dict(idx=r.integers(0, 4, n), yaw=r.uniform(0, 6.28, n), size=r.uniform(1.1, 2.1, n)*(1+.9*ss(rad, 400, 1200)))), g); o = bpy.data.objects["SN_groves"]; show_gap(o, 569, 603); return o
def pit_places():
    """house and church places with the frame in which each one lets go"""
    H = PL.village(); t0 = PL.orbits(np.stack([H[:, 0], H[:, 1], PL.ground(H[:, 0], H[:, 1])-.05], -1), 5)[0].copy()
    for q in PL.HERO: t0[q[0]] = PL.hero_track(q[0])[2]
    return np.vstack([H, [[*PL.CHURCH, 11., 22., 8., .10]]]), np.append(t0, 624.)
def pits(X, Y):
    """the holes the houses leave: offset of the ground, start frame, mask (0..1) for every ground point"""
    from mathutils import noise
    HH, T = pit_places(); r = np.random.default_rng(57); best = np.full(X.shape, 9.); dz = np.zeros(X.shape); tp = np.full(X.shape, 999.)
    for n, (h, t) in enumerate(zip(HH, T)):
        J = np.nonzero((np.abs(X-h[0]) < 22) & (np.abs(Y-h[1]) < 22)); x, y = X[J]-h[0], Y[J]-h[1]; c, s = np.cos(h[5]), np.sin(h[5]); a, b = h[2]/2+.55, h[3]/2+.55; u, v = x*c+y*s, -x*s+y*c; q = ((np.abs(u)/a)**5+(np.abs(v)/b)**5)**.2; m = q < 2.1; J = (J[0][m], J[1][m]); q = q[m]; x, y = X[J], Y[J]
        n1, n2 = [np.array([noise.fractal(Vector((p*f_, w*f_, n*3.+k)), .9, 2.1, 5) for p, w in zip(x, y)]) for f_, k in ((.17, 0), (.75, 9.))]; q = q+(.13*n2+.10*n1)*np.clip((q-.9)*4, 0, 1); d = r.uniform(2.3, 3.2); z = (-d+.55*np.abs(n2)+.5*n1)*(1-ss(q, .86, 1.0))+(.55+.55*n1+.35*n2)*np.exp(-((q-1.17)/.15)**2); w = q < best[J]; J = (J[0][w], J[1][w]); best[J] = q[w]; dz[J] = z[w]; tp[J] = t
    return dz, tp, 1-ss(best, 1.12, 1.55)
def cellars():
    """the cellar walls that stay in the pits, broken off at the ground, and stones that fell in and out"""
    from mathutils import noise
    HH, T = pit_places(); r = np.random.default_rng(58); V, FC, UV, TT = [], [], [], []; n0 = 0
    for n, (h, t) in enumerate(zip(HH, T)):
        w, d = h[2], h[3]; pe = np.linspace(0, 2*(w+d), int(2*(w+d)/.27)+1); sx = np.where(pe < w, pe-w/2, np.where(pe < w+d, w/2, np.where(pe < 2*w+d, w/2-(pe-w-d), -w/2))); sy = np.where(pe < w, -d/2, np.where(pe < w+d, pe-w-d/2, np.where(pe < 2*w+d, d/2, d/2-(pe-2*w-d)))); c, s = np.cos(h[5]), np.sin(h[5]); e = len(pe)
        top = np.array([noise.fractal(Vector((p*.17, n*7., 0.)), 1., 2., 3) for p in pe])*2.0-.15; top = np.round(np.clip(top, -2.2, 1.5)/.27)*.27+r.normal(0, .035, e); top[-1] = top[0]; k_ = 1-.42/np.maximum(np.hypot(sx, sy), 2.)*1.25
        R = [(k_, np.full(e, -3.4)), (k_, top), (1+0*k_, top+r.normal(0, .03, e)), (1+0*k_, np.minimum(top, 0)-1.4)]; P = np.concatenate([np.stack([h[0]+(sx*c-sy*s)*g_, h[1]+(sx*s+sy*c)*g_, PL.ground(h[0]+sx*c-sy*s, h[1]+sx*s+sy*c)+z], -1) for g_, z in R]); i = np.arange(4*e).reshape(4, e); f = np.stack([i[:-1, :-1], i[:-1, 1:], i[1:, 1:], i[1:, :-1]], -1).reshape(-1, 4); vv = np.stack([np.full(e, 0.), top+3.4, top+3.8, top+5.2]); uu = np.broadcast_to(pe, (4, e)); V.append(P); FC.append(f+n0); UV.append(np.stack([uu.ravel()+n*1.7, vv.ravel()], -1)[f.ravel()]); TT.append(np.full(4*e, t)); n0 += 4*e
        e = 95; an = r.uniform(0, 6.283, e); rr = np.where(r.random(e) < .6, r.uniform(.1, .80, e), r.uniform(1.0, 1.7, e)); g_ = r.uniform(.16, .60, e)*r.random(e)**.4; x, y = rr*np.cos(an)*w/2, rr*np.sin(an)*d/2; z = np.where(rr < .85, -2.45+g_*.2, .35*np.exp(-((rr-1.17)/.2)**2)+g_*.15); cu = np.array([[-1, -1, -1], [1, -1, -1], [1, 1, -1], [-1, 1, -1], [-1, -1, 1], [1, -1, 1], [1, 1, 1], [-1, 1, 1]])*.5; C = cu[None]*np.stack([g_*1.4, g_, g_*.75], -1)[:, None]*(1+r.normal(0, .13, (e, 8, 3))); q = r.normal(0, 1, (e, 4)); q[:, 0] += 1.5; q /= np.linalg.norm(q, axis=1)[:, None]; a, b = q[:, None, :1], q[:, None, 1:]; C = C+2*np.cross(b, np.cross(b, C)+a*C); P = np.stack([h[0]+x*c-y*s, h[1]+x*s+y*c, PL.ground(h[0]+x*c-y*s, h[1]+x*s+y*c)+z], -1)[:, None]+C; cf = np.array([[0, 3, 2, 1], [4, 5, 6, 7], [0, 1, 5, 4], [1, 2, 6, 5], [2, 3, 7, 6], [3, 0, 4, 7]]); f = (cf[None]+np.arange(e)[:, None, None]*8).reshape(-1, 4); V.append(P.reshape(-1, 3)); FC.append(f+n0); uv = np.tile(np.array([[0, 0], [1, 0], [1, 1], [0, 1]]), (len(f), 1))*np.repeat(g_, 24)[:, None]*1.2+np.repeat(r.uniform(0, 9, (e, 2)), 24, 0); UV.append(uv); TT.append(np.full(8*e, t)); n0 += 8*e
    g, gi, go = gtree("SN_cellars_gn"); k = (gframe(g)-ga(g, "t0")+1.).gt(0.); dl = node(g, "GeometryNodeDeleteGeometry", {"Selection": node(g, "FunctionNodeCompare", {0: k, 1: .5}, data_type="FLOAT", operation="LESS_THAN").outputs[0]}, domain="POINT"); g.links.new(gi.outputs[0], dl.inputs[0]); g.links.new(dl.outputs[0], go.inputs[0]); V = np.concatenate(V); o = mod(obj("SN_cellars", mesh("SN_cellars", V, np.concatenate(FC), [bpy.data.materials["SN_stone"]], uv=np.concatenate(UV), attrs={"t0": ("POINT", np.concatenate(TT))}, smooth=False)), g); show(o, 612, 691); print("cellars", len(V))
def rubble():
    """tiles, stones and clods that are torn up with the village"""
    r = np.random.default_rng(31); lib = hidden("SN_rubble"); M_ = [bpy.data.materials[q] for q in ("SN_earth", "SN_trim", "SN_tile")]; import bmesh
    for i in range(9):
        b = bmesh.new()
        if i < 6:
            for _ in range(26): v = Vector(r.normal(0, 1, 3)).normalized()*r.uniform(.6, 1.); b.verts.new((v.x*r.uniform(.8, 1.2), v.y, v.z*.75))
            bmesh.ops.convex_hull(b, input=list(b.verts)); bmesh.ops.delete(b, geom=[v for v in b.verts if not v.link_faces], context="VERTS")
        else:
            for t in (0, 1):
                for q in range(6): a_ = np.pi*q/5; b.verts.new((np.cos(a_)*.3, t*1.2-.6, np.sin(a_)*.26))
            b.verts.ensure_lookup_table(); [b.faces.new([b.verts[q], b.verts[q+1], b.verts[q+7], b.verts[q+6]]) for q in range(5)]
        me = bpy.data.meshes.new("SN_rub_%d" % i); b.to_mesh(me); b.free(); me.materials.append(M_[0 if i < 3 else 1 if i < 6 else 2]); obj("SN_rub_%d" % i, me, lib)
    H = PL.village(); n = 9000; j = r.integers(0, len(H), n); P = np.stack([H[j, 0]+r.normal(0, 5, n), H[j, 1]+r.normal(0, 5, n), 0*j], -1); P[:, 2] = PL.ground(P[:, 0], P[:, 1])-.8; O = PL.orbits(P, 33, 1.); flock("SN_debris", P, lib, r.integers(0, 9, n), r.uniform(0, 6, n), .10*fat(r, n, .42), 33, spin=.12, t0=O[0]+r.uniform(-2, 16, n), rho=O[1], yy=O[2], a0=O[3]); cellars()
# ---------------------------------------------------------------- stars and moon
def ring_strands(name, m, n, R, seed, k=13, spread=.055, thick=.06, w=(.0022, .0075), arc=(.25, 1.1), heat=None, out=0., hs=.10):
    """arcs of sparks round the Y axis. R = list of ring radii (outer = 1)"""
    r = np.random.default_rng(seed); j = r.integers(0, len(R), n); rad = np.array(R)[j]+r.normal(0, spread, n)*np.array(R)[j]**.5; th = r.uniform(0, 2*np.pi, n); ln = r.uniform(*arc, n)*np.minimum(1.6, .45/np.maximum(rad, .1)); u = np.linspace(0, 1, k); a = th[:, None]+ln[:, None]*u; rr = rad[:, None]*(1+out*u**2*r.uniform(.3, 1, n)[:, None]+.008*np.sin(a*3+j[:, None])); y = r.normal(0, thick, n)[:, None]*(1.1-.6*rad[:, None])+.012*np.sin(a*4+th[:, None]*3)
    P = np.stack([rr*np.cos(a), y, rr*np.sin(a)], -1); tp = np.sin(np.pi*np.clip(u*.94+.03, 0, 1))**.6; wd = (w[0]*(w[1]/w[0])**r.random(n))[:, None]*tp; h = np.clip((heat or (lambda q: 1-q*.86))(rad)+r.normal(0, hs, n), 0, 1)
    return curves(name, P, {"radius": wd}, {"heat": h}, m)
def lens_fade(o, a, b):
    """strands of o get thin near the lens (a..b in the units of o), so nothing thick ever sweeps over the picture"""
    g, gi, go = gtree(o.name+"_fade"); ci = node(g, "GeometryNodeInputActiveCamera"); oi = node(g, "GeometryNodeObjectInfo", transform_space="RELATIVE"); g.links.new(ci.outputs[0], oi.inputs[0]); p = E(g, node(g, "GeometryNodeInputPosition").outputs[0]); d = vm(g, "LENGTH", vm(g, "SUBTRACT", p, E(g, oi.outputs["Location"])), o=1); n = node(g, "GeometryNodeSetCurveRadius"); g.links.new(gi.outputs[0], n.inputs[0]); put(g, E(g, node(g, "GeometryNodeInputRadius").outputs[0]).min(d*.0012)*d.step(a, b), n.inputs["Radius"]); g.links.new(n.outputs[0], go.inputs[0]); return mod(o, g)
def stars():
    fire, core, glow = MT.star(); ih = ring_strands("SN_star_in", fire, 1500, [.21, .25, .30, .35, .40, .45], 1, arc=(.5, 1.9), thick=.045, spread=.022, w=(.0009, .0034), heat=lambda q: 1.02-q*.95)
    oh = ring_strands("SN_star_out", fire, 3600, [.50, .55, .61, .67, .74, .80, .87, .94], 2, w=(.0007, .0027), thick=.04, spread=.021, arc=(.2, 1.1), heat=lambda q: .90-q*.68, hs=.17); fl = ring_strands("SN_star_fly", fire, 900, [.40, .62, .82, 1.0], 3, arc=(.45, 1.3), w=(.0006, .0020), spread=.04, out=.30, heat=lambda q: .78-q*.30)
    import bmesh
    def ball(name, rad, m, sub):
        b = bmesh.new(); bmesh.ops.create_icosphere(b, subdivisions=sub, radius=rad); me = bpy.data.meshes.new(name); b.to_mesh(me); b.free(); me.materials.append(m); me.polygons.foreach_set("use_smooth", np.ones(len(me.polygons), bool)); return me
    cm, gm = ball("SN_star_core", .17, core, 5), ball("SN_star_glow", 1.15, glow, 4); T_ = {"I": (.95, 1.2, 2.2), "J": (.9, 1.1, 1.6), "G": (1.1, 1.0, .8), "B": (1.05, .75, .5), "D": (1.05, .8, .5)}
    for n in PL.STARS:
        p, R_, ax, sp = PL.star_track(n); e = obj("SN_st_%s" % n, None); bake(e, "location", F, p); bake(e, "scale", F, np.stack([R_]*3, -1)); e.rotation_mode = "QUATERNION"; q = []; prev = None
        for a in ax:
            y = Vector(a).normalized(); z = Vector((0, 0, 1)); x = y.cross(z).normalized(); z = x.cross(y); u = Matrix((x, y, z)).transposed().to_quaternion()
            if prev and prev.dot(u) < 0: u.negate()
            prev = u; q.append(tuple(u))
        bake(e, "rotation_quaternion", F, np.array(q)); last = 548 if n != "G" else 536
        for nm, d, k in (("core", cm, 1.), ("in", ih, 1.), ("out", oh, .62), ("fly", fl, 1.25), ("glow", gm, 0.)):
            o = obj("SN_st_%s_%s" % (n, nm), d); o.parent = e; o.color = (*T_.get(n, (1., 1., 1.)), 1); [(setattr(o, "color", (*T_.get(n, (1., 1., 1.)), a_)), o.keyframe_insert("color", index=3, frame=f_)) for f_, a_ in ((391, .62), (468, .62), (490, 1.))]; o.visible_shadow = False; o.visible_diffuse = False
            if k: s0 = PL.STARS[n][1][0]*.7; bake(o, "rotation_euler", F, np.stack([0*sp, s0-sp*k, 0*sp], -1))
            show(o, 391, last)
def disc(n, k=12):
    th = np.linspace(0, 2*np.pi, n, endpoint=False); v = [(r*np.cos(a), 0, r*np.sin(a)) for r in np.linspace(.05, 1, k) for a in th]; return v, np.array([(j*n+i, j*n+(i+1) % n, (j+1)*n+(i+1) % n, (j+1)*n+i) for j in range(k-1) for i in range(n)])
def palette_moon(nt, t): return MT.palette(nt, t, [(0, (.42, .045, .0)), (.35, (1.02, .26, .0)), (.7, (1.7, .95, .0)), (1, (4.6, 4.0, .08))])
MOONTURN = -np.radians(49)*ss(F, 500, 552)              # the moon and its shells turn with the lens, so it stays a crescent in the mouth of the river
def moon(round_=True):
    W = (1-ss(F, 512, 530))*float(round_); cam_ = PL.camera(); D_, C_ = cam_[2], cam_[1]; yw = np.arctan2(-D_[:, 0], D_[:, 1])*W+MOONTURN*(1-W); pt = np.arcsin(np.clip(D_[:, 2], -1, 1))*W          # the discs face the picture plane, so they stay round in the corner of the picture
    fire, core, glow = [bpy.data.materials[q] for q in ("SN_moon_fire", "SN_star_core", "SN_star_glow")]; import bmesh; b = bmesh.new(); bmesh.ops.create_icosphere(b, subdivisions=6, radius=1); me = bpy.data.meshes.new("SN_moon"); b.to_mesh(me); b.free(); me.polygons.foreach_set("use_smooth", np.ones(len(me.polygons), bool)); o = obj("SN_moon", me); o.location = Z["moon"]; o.scale = [float(Z["moonr"])]*3
    m, nt = mat("SN_moon"); P = E(nt, node(nt, "ShaderNodeTexCoord").outputs["Object"]); sd = np.array([-.82, .26, -.42]); v = lambda q, det=2.: E(nt, node(nt, "ShaderNodeTexVoronoi", {0: add(nt, P, sc(nt, vec(nt, wn, wn2, wn), .22)), "Scale": q, "Detail": det}, feature="DISTANCE_TO_EDGE").outputs[0]); F_ = clock(nt); wn = fbm(nt, P, 2.6, 6., .6)-.5; wn2 = fbm(nt, add(nt, P, (3., 1., 7.)), 2.6, 6., .6)-.5; n1 = fbm(nt, P, 3.4, 10., .68, F_*.012); n2 = fbm(nt, P, 17., 8., .66, F_*.03); lit = (vm(nt, "DOT_PRODUCT", P, tuple(sd/np.linalg.norm(sd)), o=1)+wn*.16).step(-.05, .10)
    crack = v(3.2).step(.055, .0)+v(8.5).step(.035, .0)*.55; crust = palette_moon(nt, (crack*(n1*1.4-.28)).max(0.).min(1.)); crust = sc(nt, crust, crack.min(1.)*.9); oi = node(nt, "ShaderNodeObjectInfo"); vt = lambda v, kind="POINT", a_="WORLD", b_="CAMERA": (lambda n: (put(nt, v, n.inputs[0]), E(nt, n.outputs[0]))[-1])(node(nt, "ShaderNodeVectorTransform", vector_type=kind, convert_from=a_, convert_to=b_)); sq = lambda v: vm(nt, "DOT_PRODUCT", v, v, o=1)          # the sickle is drawn in the picture plane: always as in the painting, thick at the lower left, horns to the upper right
    R2 = (sq(vt((1., 0., 0.), "VECTOR", "OBJECT", "WORLD"))+sq(vt((0., 1., 0.), "VECTOR", "OBJECT", "WORLD"))+sq(vt((0., 0., 1.), "VECTOR", "OBJECT", "WORLD")))/((lambda g_: g_*g_+2.)(xyz(nt, E(nt, oi.outputs["Color"]))[1])); C_v = vt(E(nt, oi.outputs["Location"])); L2 = sq(C_v); X, Y, Z_ = xyz(nt, vt(E(nt, node(nt, "ShaderNodeNewGeometry").outputs["Position"]))); mx_, my_, mz_ = xyz(nt, C_v); k_ = mz_.abs()*((L2-R2).max(1e-4)/(L2*R2)).sqrt(); u = (X/Z_.abs().max(1e-3)-mx_/mz_.abs().max(1e-3))*k_; v_ = (Y/Z_.abs().max(1e-3)-my_/mz_.abs().max(1e-3))*k_
    q = ((u-.27)*(u-.27)+(v_-.19)*(v_-.19)+1e-5).sqrt()+wn*.05; sick = q.step(.735, .775); r_ = (u*u+v_*v_+1e-5).sqrt(); limb = r_.step(.86, 1.); rim = sick*(1-q.step(.775, .88)); gran = ((n1-.5)*3.0+(n2-.5)*2.4+.60).max(0.).min(1.)
    fire_ = MT.palette(nt, gran, [(0, (2.0, 1.05, .0)), (.35, (4.0, 2.75, .0)), (.7, (6.6, 5.4, .12)), (1, (9.5, 8.4, .7))]); fire_ = mixc(nt, (rim*.85).max(limb*.92), fire_, (1.9, .66, .0)); arc = fbm(nt, vec(nt, u/r_*1.5+wn*.2, v_/r_*1.5, r_*13.), 1., 6., .62, F_*.02); lv = ((arc-.5)*2.6+.38-(u*.82+v_*.57)*.34+limb*.25).max(0.).min(1.); veil = add(nt, mixc(nt, lv, (.86, .37, .0), (2.7, 1.80, .02)), sc(nt, crust, .10)); e = emis(nt, mixc(nt, sick, veil, fire_), 1.); surf(nt, e); me.materials.append(m); o.visible_shadow = o.visible_diffuse = False; bake(o, "rotation_euler", F, np.stack([0*F, 0*F, MOONTURN], -1))
    if round_:                                                                # a ball in the corner of a wide picture becomes an egg: pressed flat along the direction of the stretch by exactly that much
        a_, b_ = obj("SN_mnsq_a", None), obj("SN_mnsq_b", None); Q1, Q2, S_ = [], [], []; a_.rotation_mode = b_.rotation_mode = "QUATERNION"; pv = None
        for i in range(len(F)):
            d = np.array(Z["moon"], float)-C_[i]; d /= np.linalg.norm(d); c = float(d@D_[i]); e = D_[i]-d*c; e = e/np.linalg.norm(e) if np.linalg.norm(e) > 1e-4 else np.cross(d, [0, 0, 1.]); e /= np.linalg.norm(e); u = Matrix(np.stack([e, np.cross(d, e), d], -1).tolist()).to_quaternion()
            if pv is not None and pv.dot(u) < 0: u.negate()
            pv = u; Q1.append(tuple(u)); t_ = tuple(u); Q2.append((t_[0], -t_[1], -t_[2], -t_[3])); S_.append([1+(np.clip(c, .3, 1)-1)*W[i], 1., 1.])
        a_.location = Z["moon"]; bake(a_, "rotation_quaternion", F, np.array(Q1)); bake(a_, "scale", F, np.array(S_)); bake(b_, "rotation_quaternion", F, np.array(Q2)); b_.parent = a_; o.parent = b_; o.location = (0, 0, 0)
        o.color = (1., 1., 1., 1.); [(setattr(o, "color", (1., float(S_[i][0]), 1., 1.)), o.keyframe_insert("color", index=1, frame=int(F[i]))) for i in range(len(F))]          # tells the material how flat the ball is pressed
    R0 = float(150*PL.K*270); h = lambda q: np.interp(q, [.42, .50, .62, .74, .84, .95, 1.05], [1.02, .95, .74, .52, .26, .07, .0]); a = ring_strands("SN_moon_ring", fire, 3600, [.47, .52, .58, .64, .70, .77, .84, .91, .98], 9, w=(.0005, .0020), heat=h, thick=.035, spread=.021, arc=(.25, 1.0), hs=.15); g = obj("SN_moon_ring", a); lens_fade(g, .07, .40); g.location = Z["moon"]; g.scale = (R0,)*3; g.color = (1., 1., 1., 1); g.rotation_mode = "YXZ"; bake(g, "rotation_euler", F, np.stack([pt, -(F-391)*.012, yw], -1)); g.visible_shadow = g.visible_diffuse = False
    for j, (y_, r_) in enumerate(((-.05, 1.), (.0, .82), (.06, 1.12))): h_ = obj("SN_moon_halo_%d" % j, bpy.data.meshes.get("SN_halo") or mesh("SN_halo", *disc(96), [MT.halo()])); h_.location = Z["moon"]; h_.scale = (R0*r_,)*3; h_.rotation_mode = "YXZ"; bake(h_, "rotation_euler", F, np.stack([pt+y_, 0*F, yw], -1)); h_.color = (1., 1., j*7.3, 1); h_.visible_shadow = h_.visible_diffuse = False
    q = obj("SN_moon_glow", bpy.data.meshes["SN_star_glow"]); q.location = Z["moon"]; q.scale = (R0*1.05,)*3; q.color = (.10, .10, .10, 1); q.visible_shadow = q.visible_diffuse = False
# ---------------------------------------------------------------- sky
def sheet():
    d = PL.DOM; nx, ny = 300, 220; px = np.linspace(d[0], d[1], nx); py = np.linspace(d[2], d[3], ny); X, Y = np.meshgrid(px, py); P = PL.sky(X, Y+PL.Q0); i = np.arange(nx*ny).reshape(ny, nx); f = np.stack([i[:-1, :-1], i[:-1, 1:], i[1:, 1:], i[1:, :-1]], -1).reshape(-1, 4); U = np.stack([(X-d[0])/(d[1]-d[0]), (Y-d[2])/(d[3]-d[2])], -1).reshape(-1, 2); o = obj("SN_sheet", mesh("SN_sheet", P.reshape(-1, 3), f, [MT.sheet()], uv=U[f.ravel()], attrs={"wall": ("POINT", PL.sky(X, Y+PL.Q0, 0*X+330.).reshape(-1, 3))}, smooth=True)); o.visible_shadow = o.visible_diffuse = False
    g, gi, go = gtree("SN_sheet_gn"); k = keyed(g, "unroll", [(549, 0.), (566, 1.)]); sp = node(g, "GeometryNodeSetPosition"); g.links.new(gi.outputs[0], sp.inputs[0]); put(g, add(g, add(g, sc(g, E(g, node(g, "GeometryNodeInputPosition").outputs[0]), 1-k), sc(g, ga(g, "wall", True), k)), vec(g, 0., keyed(g, "back", [(600, 0.), (636, 1.5)]), 0.)), sp.inputs["Position"]); g.links.new(sp.outputs[0], go.inputs[0]); return mod(o, g)          # the far low part of the sky swings down and stands as a wall under the swirl
def flow_fields():
    z = np.load(W+r"\flow.npz"); return z["vx"], z["vy"], z["col"]
def trace(px, py, n, step):
    vx, vy, _ = FL; H, Wd = vx.shape; d = PL.DOM
    def v(a, b):
        x = np.clip((a-d[0])/(d[1]-d[0])*(Wd-1), 0, Wd-1.01); y = np.clip((d[3]-b)/(d[3]-d[2])*(H-1), 0, H-1.01); i, j = x.astype(int), y.astype(int); s, t = x-i, y-j; g = lambda q: (q[j, i]*(1-s)+q[j, i+1]*s)*(1-t)+(q[j+1, i]*(1-s)+q[j+1, i+1]*s)*t; u, w = g(vx), g(vy); m = np.hypot(u, w)+1e-4; return u/m, w/m
    P = [(px, py)]
    for _ in range(n-1): a, b = P[-1]; u, w = v(a, b); u, w = v(a+u*step/2, b+w*step/2); P.append((a+u*step, b+w*step))
    return np.array([p[0] for p in P]).T, np.array([p[1] for p in P]).T
def pulse_tree(name, keys, on=None, soft=False, cap=.0014, aim=None):
    """radius = r0 x a comet that runs along the strand; stores pw for the glow"""
    g, gi, go = gtree(name); a = lambda q: ga(g, q); t = keyed(g, "flow", keys, "LINEAR"); x = a("u")*a("fr")-t*a("sp")+a("ph"); x = x-E(g, node(g, "ShaderNodeMath", {0: x}, operation="FLOOR").outputs[0]); p = (x*6.28318).sin()*.17+.62 if soft else (x**2.6)*(1-x.step(.90, 1.)); s = store(g, gi.outputs[0], "pw", p); n = node(g, "GeometryNodeSetCurveRadius"); g.links.new(s, n.inputs[0]); ci = node(g, "GeometryNodeInputActiveCamera"); oi = node(g, "GeometryNodeObjectInfo", transform_space="RELATIVE"); g.links.new(ci.outputs[0], oi.inputs[0]); dl = vm(g, "LENGTH", vm(g, "SUBTRACT", E(g, node(g, "GeometryNodeInputPosition").outputs[0]), E(g, oi.outputs["Location"])), o=1)
    cut = 1.
    if aim:
        ps = E(g, node(g, "GeometryNodeInputPosition").outputs[0]); v = vm(g, "NORMALIZE", vm(g, "SUBTRACT", ps, E(g, oi.outputs["Location"]))); perp = lambda q: vm(g, "NORMALIZE", vm(g, "SUBTRACT", q, sc(g, v, vm(g, "DOT_PRODUCT", q, v, o=1)))); ax = vec(g, *[keyed(g, "aim_"+c_, [(f_, float(q_[i_])) for f_, q_ in aim], "LINEAR") for i_, c_ in enumerate("xyz")])
        co = vm(g, "DOT_PRODUCT", perp(E(g, node(g, "GeometryNodeInputTangent").outputs[0])), perp(vm(g, "SUBTRACT", ax, ps)), o=1); cut = 1-keyed(g, "nocurl", [(580, 1.), (585, 0.)], "LINEAR")*((1-co.step(.80, .97))*dl.step(18, 30)).max(dl.step(45, 80))
    put(g, a("r0").min(dl*cap)*(p*1.5+.02)*a("en")*(keyed(g, "on", on) if on else 1.)*dl.step(2., 34., .12, 1.)*cut, n.inputs["Radius"]); g.links.new(n.outputs[0], go.inputs[0]); return g
def river():
    """strands of light in the depth of the current, for the ride and the end"""
    global FL; FL = flow_fields(); r = np.random.default_rng(17); N, k = 8000, 44; px, py = r.uniform(-.62, .72, N*6), r.uniform(-.12, .74, N*6); d = PL.DOM; vx, vy, c = FL; H, Wd = vx.shape; Y = c@np.array([.25, .6, .15]); i = ((px-d[0])/3*(Wd-1)).astype(int); j = ((d[3]-py)/2.1*(H-1)).astype(int); w = np.clip((Y[j, i]-.18)/.4, .05, 1)**1.5; s1 = np.hypot(px-S1[0]/330, py-(S1[2]-14)/330+PL.Q0); w = w*(1+2.2*np.exp(-(s1/.2)**2)); q = np.nonzero(r.random(N*6) < w/w.max()*1.0)[0][:N]; px, py = px[q], py[q]; N = len(px); st = r.uniform(.0032, .0062, N)[:, None]
    A, B = trace(px, py, k, 1.) if False else trace(px, py, k, .0048); lo = B.mean(1) < .075; D = np.where(lo[:, None], 330., PL.depth(A, B+PL.Q0)); ln_ = np.linalg.norm(np.diff(np.stack([A, B], -1), axis=1), axis=2).sum(1)*330; wo = np.clip(ln_/75, 0, 1)[:, None]; off = np.clip(r.normal(-6, 17, N), -46, 34)[:, None]+2.5*wo*np.sin(np.linspace(0, 5, k)[None]+r.uniform(0, 6, N)[:, None]); near = ss(D, 520, 380); P = np.stack([A*D, D+off*near, 14+(B+PL.Q0)*D], -1); P[..., 0] += 1.2*wo*np.sin(np.linspace(0, 7, k)[None]+r.uniform(0, 6, N)[:, None]); lens_ = clear_of_lens(P, Z["loc"][440-391::2], 7., 2); sg = np.diff(P, axis=1); sl = np.linalg.norm(sg, axis=2); tu = np.arccos(np.clip((sg[:, 1:]*sg[:, :-1]).sum(2)/np.maximum(sl[:, 1:]*sl[:, :-1], 1e-6), -1, 1)); calm = (tu.sum(1) < 5.) & (tu.max(1) < .7) & (sl.sum(1) > 14); print("river: calm strands", int(calm.sum()), "of", N); ok = lens_ & calm & (np.min(np.where(P[..., 1] < 336, np.hypot(P[..., 0]-S1[0], P[..., 2]-S1[2]), 1e3), 1) > 25); P0, lo = P[ok], lo[ok]; en = np.sin(np.pi*np.linspace(0, 1, k))**.5; m = MT.pulse()
    for nm, sel, first in (("SN_river", ~lo, 534), ("SN_river_low", lo, 550)):
        P = P0[sel]; N = len(P); u = np.concatenate([np.zeros((N, 1)), np.cumsum(np.linalg.norm(np.diff(P, axis=1), axis=2), 1)], 1); heat = np.where(r.random(N) < .20, r.uniform(.62, 1, N), .46*r.random(N)**1.4)
        c_ = curves(nm, P, {"u": u, "en": np.broadcast_to(en, u.shape)}, {"heat": heat, "r0": .035*fat(r, N, .45), "fr": 1/r.uniform(14, 42, N), "sp": r.uniform(.7, 1.4, N), "ph": r.random(N)}, m); o = obj(nm, c_); mod(o, pulse_tree(nm+"_gn", [(f_, v*2.6) for f_, v in MT.FLOW], [(550, 0. if sel is lo else 1.), (566, 1.), (654, 1.), (674, .30), (691, .22)])); o.visible_shadow = o.visible_diffuse = False; show(o, first, 691)
def tunnel():
    """391-432: the spiral of light we fall out of, clockwise into the eye. Every thread is a logarithmic spiral AS THE LENS SEES IT (angle = arm + B ln(radius / distance)), so its points run along the thread
    itself whatever the speed: nothing sweeps sideways and nothing flickers"""
    r = np.random.default_rng(23); N, k = 7800, 30; ax = PL.D421; right, up_, _z = PL.basis(ax, 0.); s = -330+430*r.random(N)**.9; arm = r.integers(0, 2, N)*np.pi+np.where(r.random(N) < .20, r.uniform(0, 6.28, N), r.normal(0, .40, N)); u = np.linspace(0, 1, k); L = r.uniform(80, 200, N); wd = 1+np.abs(r.normal(0, .34, N))
    S_ = np.minimum(s[:, None]+L[:, None]*u, 98-20*r.random(N)[:, None]*u); R_ = (21+150*np.clip((95-S_)/425, 0, 1)**1.35)*wd[:, None]; s0 = (Z["loc"]-PL.R421)@ax; B = .9; an = arm[:, None]+B*np.log(R_/np.maximum(S_-s0[30], 7.)); P = ax*S_[..., None]+R_[..., None]*(np.cos(an)[..., None]*right+np.sin(an)[..., None]*up_)+PL.R421
    q = np.concatenate([np.zeros((N, 1)), np.cumsum(np.linalg.norm(np.diff(P, axis=1), axis=2), 1)], 1); en = np.sin(np.pi*np.clip(u, .0, 1.))**.6*np.ones((N, 1)); br = (np.where(r.random(N) < .10, r.uniform(1.1, 1.9, N), .17+.72*r.random(N)**2.)*np.exp(-1.5*(wd-1)))[:, None]*(1+1.*ss(S_, 10, 95)); gold = ss(S_, -40, 85)*r.uniform(.12, 1.2, N)[:, None]+(r.random(N) < .07)[:, None]*1.; hb = (.56*r.random(N)**1.4)[:, None]; hg = r.uniform(.80, .93, N)[:, None]; gk = np.clip((gold-.55)*3, 0, 1); ht = hb+(hg-hb)*gk; br = br*(1-gk)+np.maximum(br, .62)*gk
    c = curves("SN_tunnel", P, {"u": q, "en": en, "ht": ht, "s": S_, "R": R_, "br": br}, {"arm": arm, "r0": .062*fat(r, N, .45), "fr": 1/r.uniform(60, 140, N), "sp": r.uniform(.8, 1.3, N), "ph": r.random(N)}, MT.pulse("SN_pulse_t", False, 1.35, br=True)); o = obj("SN_tunnel", c)
    g, gi, go = gtree("SN_tunnel_pos"); a = lambda n_: ga(g, n_); sc_ = keyed(g, "lens", [(int(f_), float(v)) for f_, v in zip(F, s0) if f_ <= 434], "LINEAR"); d = (a("s")-sc_).max(7.); an = a("arm")+E(g, node(g, "ShaderNodeMath", {0: a("R")/d, 1: math.e}, operation="LOGARITHM").outputs[0])*B
    sp = node(g, "GeometryNodeSetPosition"); g.links.new(gi.outputs[0], sp.inputs[0]); put(g, add(g, add(g, sc(g, tuple(ax), a("s")), tuple(PL.R421)), add(g, sc(g, tuple(right), a("R")*an.cos()), sc(g, tuple(up_), a("R")*an.sin()))), sp.inputs["Position"]); g.links.new(sp.outputs[0], go.inputs[0]); mod(o, g); mod(o, pulse_tree("SN_tunnel_gn", [(391, 0.), (435, .8)], soft=True, cap=.0013)); o.visible_shadow = o.visible_diffuse = False; show(o, 385, 433); return o
def world():
    w = bpy.data.worlds.new("SN_world"); bpy.context.scene.world = w; w.use_nodes = True; nt = w.node_tree; nt.nodes.clear(); d = E(nt, node(nt, "ShaderNodeTexCoord").outputs["Generated"]); X, Y, Z_ = xyz(nt, d); lp = node(nt, "ShaderNodeLightPath"); cam = E(nt, lp.outputs["Is Camera Ray"]).max(E(nt, lp.outputs["Is Glossy Ray"])).max(E(nt, lp.outputs["Is Transmission Ray"]))
    h = (X*X+Y*Y+1e-6).sqrt(); th = E(nt, node(nt, "ShaderNodeMath", {0: Z_}, operation="ARCCOSINE").outputs[0]); th = th.min((th*-1.7+math.radians(88.75*2.7)).max(th*keyed(nt, "flat", [(552, 1.), (553, 0.), (607, 0.), (608, 1.), (634, 1.), (635, 0.)]))); r = th*(1/math.radians(105)); uv = vec(nt, r*X/h*-.5+.5, r*Y/h*.5+.5); ba = xyz(nt, E(nt, tex(nt, T+r"\dome_base.exr", uv, ext="EXTEND").outputs[0])); front = vm(nt, "DOT_PRODUCT", d, tuple(np.array([0, 1, .75])/1.25), o=1).step(.62, .86); b_ = ba[0]*(1-front*keyed(nt, "mask", [(391, .8), (530, .8), (546, 0.), (640, 0.), (657, .92)]))
    t, gd = MT.flow_t(nt, uv, T+r"\dome_lic.png", T+r"\dome_shift.exr", b_, MT.FLOW); sky = mixc(nt, (ba[1]*.8+gd).min(1.), MT.palette(nt, t, MT.SKY_BLUE), MT.palette(nt, t, MT.SKY_GOLD)); red = (keyed(nt, "red", [(664, 0.), (686, 1.)])*2.3+vm(nt, "DOT_PRODUCT", d, (0., 1., 0.), o=1)-1.15+(fbm(nt, d, 5., 3.)-.5)*.25).step(0, .10); sky = MT.burnt(nt, red, sky, MT.palette(nt, t, MT.SKY_RED), MT.palette(nt, t, MT.SKY_GOLD)); low = (Z_*-1+.02).step(0., .10)*(1-keyed(nt, "eat", [(553, 0.), (567, 1.), (602, 1.), (608, 0.), (634, 0.), (652, 1.)])); sky = mixc(nt, low, sky, (.002, .005, .02))
    v = node(nt, "ShaderNodeTexVoronoi", {0: d, "Scale": 95.}); st = E(nt, v.outputs[0]).step(.050, .012); rnd = xyz(nt, E(nt, v.outputs[1])); star_ = sc(nt, mixc(nt, rnd[1], (.6, .85, 1.3), (1.2, .95, .5)), st*(rnd[0]**7.)*3.)
    amb = ramp(nt, Z_*.5+.5, [(0, (.006, .014, .040)), (.5, (.034, .085, .25)), (1, (.050, .13, .40))]); rd = keyed(nt, "warm", [(650, 0.), (690, 1.)]); b = node(nt, "ShaderNodeBackground", {0: mixc(nt, cam, sc(nt, mixc(nt, rd, amb, (.20, .045, .02)), 2.4), add(nt, sky, star_)), 1: 1.}); o = node(nt, "ShaderNodeOutputWorld"); nt.links.new(b.outputs[0], o.inputs[0])
def lights():
    L = lambda n, t, e, c, **k: (lambda l: (setattr(l, "energy", e), setattr(l, "color", c), [setattr(l, a, b) for a, b in k.items()], obj(n, l))[-1])(bpy.data.lights.new(n, t))
    s = L("SN_moonlight", "SUN", 1.15, (.62, .78, 1.), angle=.03); from scipy_free import interp_keys; bake(s.data, "energy", F, interp_keys([(391, 3.4), (430, 3.4), (446, 1.15), (600, 1.15), (610, 2.6), (630, 2.0), (650, 1.15)], F)); s.rotation_euler = Vector((.42, .50, .76)).to_track_quat("Z", "Y").to_euler()
    s = L("SN_skyfill", "SUN", .42, (.42, .62, 1.), angle=1.2); s.rotation_euler = Vector((-.45, -.70, .62)).to_track_quat("Z", "Y").to_euler()
    for n, e, rad in (("G", 90000., 5.), ("I", 130000., 7.)):
        p, R_, ax, sp = PL.star_track(n); o = L("SN_lamp_"+n, "POINT", 0., (1., .62, .26), shadow_soft_size=rad); bake(o, "location", F, p); k = ss(F, PL.ROLL[n][0][0]-10, PL.ROLL[n][0][0])*(1-ss(F, 530, 548)); bake(o.data, "energy", F, e*k)
    s_ = np.linspace(0, 1, 2000); A = PL.cyp_axis(s_); arc = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(A, axis=0), axis=1))]); from scipy_free import interp_keys; tip = interp_keys(GROW, F); c = np.stack([np.interp(np.maximum(tip-26, 0), arc, A[:, i]) for i in range(3)], -1); C = Z["loc"]; a = C-c; a /= np.maximum(np.linalg.norm(a, axis=1), 1)[:, None]
    o = L("SN_lamp_tip", "POINT", 0., (1., .30, .045), shadow_soft_size=4.); bake(o, "location", F, c-a*12+np.array([0, 0, 6.])); bake(o.data, "energy", F, (4800.+7000*(1-ss(F, 534, 546)))*ss(F, 526, 533)*(1-ss(F, 576, 588)))
    k = L("SN_rim", "AREA", 0., (.55, .78, 1.), size=16.); k.location = (9, 40, 34); k.rotation_euler = (Vector((9, 40, 34))-Vector((-8, 18, 20))).to_track_quat("Z", "Y").to_euler(); bake(k.data, "energy", F, 170000.*ss(F, 426, 438)*(1-ss(F, 476, 500)))
    k = L("SN_rim2", "AREA", 0., (1., .62, .22), size=10.); k.location = (-26, 30, 24); k.rotation_euler = (Vector((-26, 30, 24))-Vector((-8, 18, 18))).to_track_quat("Z", "Y").to_euler(); bake(k.data, "energy", F, 22000.*ss(F, 426, 438)*(1-ss(F, 476, 500)))
    k = L("SN_throat", "POINT", 0., (1., .60, .20), shadow_soft_size=10.); k.location = (16, 104, 96); bake(k.data, "energy", F, 420000.*(1-ss(F, 424, 437)))          # the light of the golden throat on roofs and lanes
    k = L("SN_graze", "AREA", 0., (.50, .74, 1.), size=14.); k.location = (-34, 6, 26); k.rotation_euler = (Vector((-34, 6, 26))-Vector((-6, 18, 9))).to_track_quat("Z", "Y").to_euler(); bake(k.data, "energy", F, 34000.*ss(F, 430, 442)*(1-ss(F, 470, 492)))          # skims over the black tree so that its foliage reads
    for i, (x, y) in enumerate(((8, 70), (30, 97), (52, 90), (4, 122), (36, 150), (18, 186), (-14, 96), (60, 128))):        # lanterns in the lanes
        l_ = L("SN_lantern_%d" % i, "POINT", 0., (1., .52, .16), shadow_soft_size=.5); l_.location = (x, y, float(PL.ground(x, y))+6.5); bake(l_.data, "energy", F, 1500.*(.35+.65*np.maximum(1-ss(F, 428, 446), 2.2*ss(F, 596, 606)))*(1-ss(F, 625, 640)))
    kp = np.array([44., -46., 58.]); k = L("SN_fill_lift", "AREA", 0., (1., .64, .34), size=70.); k.location = kp; k.rotation_euler = Vector(kp-np.array([24., 130., 42.])).to_track_quat("Z", "Y").to_euler(); bake(k.data, "energy", F, 190000.*ss(F, 626, 634)*(1-ss(F, 640, 652)))          # the glow of the sparks on the walls that face the lens
    kp = np.array([-70., 60., 330.]); k = L("SN_key_swirl", "AREA", 0., (.60, .78, 1.), size=90.); k.location = kp; k.rotation_euler = Vector(kp-np.array([16, 230, 200.])).to_track_quat("Z", "Y").to_euler(); bake(k.data, "energy", F, 620000.*ss(F, 612, 634)*(1-.65*ss(F, 664, 684)))
    kp = np.array([110., 120., 120.]); k = L("SN_key_gold", "AREA", 0., (1., .55, .16), size=60.); k.location = kp; k.rotation_euler = Vector(kp-np.array([16, 240, 215.])).to_track_quat("Z", "Y").to_euler(); bake(k.data, "energy", F, 260000.*ss(F, 616, 640)*(1-.4*ss(F, 668, 688)))
    r = L("SN_lamp_red", "POINT", 0., (1., .20, .05), shadow_soft_size=14.); r.location = S1-[0, 14, 0]; bake(r.data, "energy", F, 42000.*ss(F, 658, 684)); q = L("SN_lamp_swirl", "AREA", 0., (.35, .62, 1.), size=120.); q.location = S1-[0, 6, 0]; q.rotation_euler = (math.radians(90), 0, math.pi); q.rotation_euler = Vector((0, 1, .25)).to_track_quat("Z", "Y").to_euler(); bake(q.data, "energy", F, 260000.*ss(F, 612, 640)*(1-.6*ss(F, 662, 686)))
def camera():
    cd = bpy.data.cameras.new("SN_cam"); o = obj("SN_cam", cd); bpy.context.scene.camera = o; cd.sensor_width = 36; cd.sensor_fit = "AUTO"; cd.clip_start = .01; cd.clip_end = 9000; o.rotation_mode = "QUATERNION"; q, prev = [], None
    for D, r_ in zip(Z["D"], Z["roll"]):
        x, y, z = PL.basis(D, r_); u = Matrix((x, y, z)).transposed().to_quaternion()
        if prev and prev.dot(u) < 0: u.negate()
        prev = u; q.append(tuple(u))
    bake(o, "location", F, Z["loc"]); bake(o, "rotation_quaternion", F, np.array(q)); bake(cd, "lens", F, Z["lens"]); bake(cd, "shift_y", F, Z["shift"]); return o
def gates(cam):
    root, win, rim = gate.add_gate(691, tuple(S1), PL.GW, (0, -1, 0), (0, 0, 1), cam=cam, lod=1); gate.add_paint(cam, 421, 1.)
    for o in [root, *root.children_recursive]:
        if o.name != win.name and o.type != "EMPTY": show(o, 636, 700)
    return root
