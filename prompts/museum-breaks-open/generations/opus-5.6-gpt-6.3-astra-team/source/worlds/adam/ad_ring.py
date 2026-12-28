"""ADAM: in the ring of colour, for one blink, all the worlds we came through: left the wave, on top the burning stars, on the right the red bands, below the lilies (seen from above, picture up = +Y)"""
from ad_core import *
import importlib.util as IU
PC = os.path.join(SH, "pieces")
def piece(name):
    k = "adam_uses_"+name
    if k in sys.modules: return sys.modules[k]
    if PC not in sys.path: sys.path.append(PC)
    sp = IU.spec_from_file_location(k, os.path.join(PC, name+".py")); m = IU.module_from_spec(sp); sys.modules[k] = m; sp.loader.exec_module(m); return m
K = RING; Rr = lambda f: float(np.interp(f, *zip(*K)))
A0, A1 = 1429, 1460
def ride(par, a, k, size, zo=0., grow=1.):
    """an empty that rides on the ring at angle a, its +X looks outwards; size at radius 700"""
    for f in range(A0, A1+1): r = Rr(f)*k; s = size*(.30+.70*(r/700.)**grow); par.location = (r*math.cos(a), r*math.sin(a), SEA+zo*s); par.scale = (s, s, s); par.keyframe_insert("location", frame=f); par.keyframe_insert("scale", frame=f)
    set_interp(par, "LINEAR", "location"); set_interp(par, "LINEAR", "scale")
def tree(o): return [o]+[c for k in o.children for c in tree(k)]
def hide(o):
    for q in tree(o): show(q, A0, A1); q.visible_shadow = False
def emp(name): return obj(name, None, "ring")
def wave_scales():
    """-> V, F, colour: rows of Japanese wave scales (fans of rounded paint ribbons, Prussian blue, foam, pale blue) on the left of the unit ring, foam claws on the outer edge"""
    g = np.random.default_rng(12); C = np.array([(.86, .84, .75), (.010, .040, .135), (.10, .25, .44), (.86, .84, .75), (.012, .055, .17), (.20, .38, .54), (.86, .84, .75), (.010, .040, .135)]); W = np.array([.10, .16, .13, .08, .17, .12, .08, .16]); e = np.concatenate([[0], np.cumsum(W/W.sum())]); nr, na = 8*7+1, 61; VV, FF, CC = [], [], []; n0 = 0
    for row in range(6):
        k = 1.05-.070*row; cnt = 11
        for j in range(-cnt, cnt+1):
            t = (j+.5*(row % 2))*.150/k*.92
            if abs(t) > .74: continue
            fade = max(0., math.cos(t/.80*math.pi/2))**.45; rho = .093*fade*g.uniform(.93, 1.07); a0 = math.pi+t+g.normal(0, .006); cx, cy = k*math.cos(a0), k*math.sin(a0)
            u = np.linspace(0, 1, nr); an = np.linspace(-1.95, 1.95, na); U, A = np.meshgrid(u, an, indexing="ij"); d = 1-U; idx = np.clip(np.searchsorted(e, d, side="right")-1, 0, 7); s_ = (d-e[idx])/(e[idx+1]-e[idx])
            claw = np.abs(np.sin(A*7.5+g.uniform(0, 6)))**.6*.075+.03*np.sin(A*19+g.uniform(0, 6)); wob = .016*np.sin(A*5+g.uniform(0, 6)+U*3)+.008*np.sin(A*13+U*9); r = rho*U*(1+claw*U**5+wob*U)
            z = .016+.0135*row+.018*(1-U**2)*fade+.010*np.sqrt(np.clip(1-(2*s_-1)**2, 0, 1))-.02*np.clip(np.abs(A)-1.5, 0, 1); x, y = cx+r*np.cos(a0+A), cy+r*np.sin(a0+A)
            VV.append(np.stack([x, y, z], -1).reshape(-1, 3)); CC.append((C[idx]*g.uniform(.88, 1.12)).reshape(-1, 3)); i = np.arange(nr*na).reshape(nr, na)+n0; FF.append(np.stack([i[:-1, :-1], i[1:, :-1], i[1:, 1:], i[:-1, 1:]], -1).reshape(-1, 4)); n0 += nr*na
    return np.concatenate(VV), np.concatenate(FF), np.concatenate(CC)
def waves():
    """the wave of the first world, left on the ring (they read at once from above; the real crest is only a black rag from there)"""
    m, nt = mat("wavearc"); P = geom(nt, 0); c = attr(nt, "cr", 1); R = keyed(nt, "ring3", [(f, max(1., Rr(f))) for f in range(A0, A1+1)], "LINEAR"); q = vm(nt, "SCALE", P, R**-1.)
    n = noise(nt, q, 90., 4., .62); fo = noise(nt, q, 34., 5., .68); N_ = vm(nt, "DOT_PRODUCT", geom(nt, 1), tuple(SUN), o=1).step(-.3, 1., .45, 1.30); cc = mixc(nt, n.step(.48, .60)*.6, c, vm(nt, "ADD", vm(nt, "SCALE", c, 1.5), (.02, .05, .09))); cc = mixc(nt, fo.step(.62, .67), cc, (.86, .84, .75)); finish(nt, node(nt, "ShaderNodeEmission", {0: cc, 1: N_}))
    V, F, C = wave_scales(); o = obj("wavescales", mesh_np("wavescales", V, F, [m], attrs={"cr": C}), "ring"); o.location = (0, 0, SEA); o.visible_shadow = False
    for f in range(A0, A1+1): r = Rr(f); o.scale = (r, r, r); o.keyframe_insert("scale", frame=f)
    set_interp(o, "LINEAR", "scale"); show(o, A0, A1)
def stars():
    ST = piece("starry"); g = random.Random(5)
    for i in range(15):
        a = math.pi*(.30+.40*(i+.5)/15)+g.uniform(-.02, .02); s = ST.build(("star_l", "star_m", "star_s")[i % 3], lod=2, collection=col("ring")); p = emp("rs%d" % i); s.parent = p; s.rotation_euler = (math.radians(-90+g.uniform(-20, 20)), math.radians(g.uniform(-20, 20)), 0); ride(p, a, g.uniform(.74, 1.02), g.uniform(48, 105), .9); hide(p)
def bands():
    SC = piece("scream")
    for i in range(7):
        k = .70+.052*i; cu = bpy.data.curves.new("AD_arc%d" % i, "CURVE"); cu.dimensions = "3D"; sp = cu.splines.new("POLY"); n = 60; sp.points.add(n-1)
        for j in range(n): a = -.72+1.44*j/(n-1); r = k*(1+.030*math.sin(a*9+i*1.3)+.012*math.sin(a*23+i)); sp.points[j].co = (r*math.cos(a), r*math.sin(a), .06+.035*math.sin(a*6+i*2)+.012*i, 1); sp.points[j].radius = .45+.65*math.cos(a/.72*math.pi/2)
        p = obj("arc%d" % i, cu, "ring"); b = SC.band("AD_rb%d" % i, p, width=.17, thickness=.028, lod=1, flow=.004, seed=i, face=(0, 0, 1), collection=col("ring")); b.parent = p
        for f in range(A0, A1+1): r = Rr(f); p.scale = (r, r, r); p.location = (0, 0, SEA); p.keyframe_insert("scale", frame=f)
        set_interp(p, "LINEAR", "scale"); p.location = (0, 0, SEA); show(p, A0, A1); show(b, A0, A1); b.visible_shadow = False
def flowers():
    L = piece("lilies"); g = random.Random(8); T = list(L.TINTS) if not isinstance(L.TINTS, dict) else list(L.TINTS.values()); M_ = []
    for i in range(5): f = L.lily("AD_lily%d" % i, lod=2, seed=i, tint=T[i % len(T)], collection=col("ring")); L.set_open(f, [(A0, .15), (1440, .8), (1448, 1.)]); M_.append(f)
    for i in range(46):
        a = math.pi*(1.28+.44*(i+.5)/46)+g.uniform(-.03, .03)
        if i < 5: f = M_[i]
        else: f = M_[i % 5].copy(); col("ring").objects.link(f)                     # shares mesh and node group, opens with its brother
        p = emp("rl%d" % i); f.parent = p; f.rotation_euler = (g.uniform(-.35, .35), g.uniform(-.35, .35), g.uniform(0, 6)); ride(p, a, g.uniform(.70, 1.03), g.uniform(34, 78), .55); hide(p)
