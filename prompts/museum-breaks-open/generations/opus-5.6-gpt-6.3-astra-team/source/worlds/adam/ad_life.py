"""ADAM: water, mist, birds, flakes, stones, streams of colour, lightning"""
from ad_core import *
AT_flat = flat
HC = {w: None for w in ("adam", "god")}
def hand_np(w):
    if HC[w] is None: z = np.load(os.path.join(DATA, "hand_%s.npz" % w)); HC[w] = {k: z[k] for k in ("co", "q", "fs", "col", "rest")}; HC[w]["co"] = HC[w]["co"].astype(float)
    return HC[w]
def vnormals(co, q):
    n = np.cross(co[q[:, 2]]-co[q[:, 0]], co[q[:, 3]]-co[q[:, 1]]); N = np.zeros_like(co); [np.add.at(N, q[:, i], n) for i in range(4)]; return N/(np.linalg.norm(N, axis=1)[:, None]+1e-9)
def strands(name, P, R, m, c="life", attrs=None):
    """P (n strands, k points, 3), R (n, k) radius; attributes: u = way along the strand in world units, id"""
    n, k = P.shape[:2]; cu = bpy.data.hair_curves.new("AD_"+name); cu.add_curves([k]*n); cu.attributes["position"].data.foreach_set("vector", P.astype(np.float32).ravel()); a = cu.attributes.get("radius") or cu.attributes.new("radius", "FLOAT", "POINT"); a.data.foreach_set("value", R.astype(np.float32).ravel())
    u = np.concatenate([np.zeros((n, 1)), np.cumsum(np.linalg.norm(np.diff(P, axis=1), axis=2), 1)], 1); s = np.tile(np.linspace(0, 1, k), (n, 1)); idn = np.repeat(np.random.default_rng(1).random(n), k).reshape(n, k)
    for q, v in (("u", u), ("s", s), ("id", idn), *(attrs or {}).items()):
        v = np.asarray(v, np.float32)
        if v.ndim == 2: cu.attributes.new(q, "FLOAT", "POINT").data.foreach_set("value", v.ravel())
        else: cu.attributes.new(q, "FLOAT_VECTOR", "POINT").data.foreach_set("vector", v.ravel())
    cu.materials.append(m); return obj(name, cu, c)
def tick(nt, name="tick", a=1100, b=1560): return keyed(nt, name, [(a, float(a)), (b, float(b))], "LINEAR")

# ------------------------------------------------------------------ waterfalls: they pour out of the cracks at the wrists and turn to mist in the clouds, 3 km below
def water_mat():
    m, nt = mat("water"); u, s, i = attr(nt, "u"), attr(nt, "fl"), attr(nt, "id"); s0 = attr(nt, "s"); t = tick(nt); v = u-t*2.1; grp = (i*7.)._m("FLOOR")
    n = noise(nt, vec(nt, i*61., v*.030, i*13.), 1., 4., .62); n2 = noise(nt, vec(nt, i*200., v*.34, 0.), 1., 3., .6); cl = noise(nt, vec(nt, grp*17., v*.022, 0.), 1., 2., .5); thr = s.step(0., .55, .46, .56); a = ((n*.45+n2*.30+cl*.25)-thr).step(-.035, .085)*(1-s.step(.50, 1.)*.95)*s.step(.004, .035, 0., .85)*s.step(.05, .6, 1., .50)
    c = state(nt, mixc(nt, n2.step(.3, .7), (.40, .52, .68), (1.35, 1.02, .70)))[0]; c = gloom(nt, c); finish(nt, mixs(nt, a, node(nt, "ShaderNodeBsdfTransparent"), node(nt, "ShaderNodeEmission", {0: c, 1: .92}))); return m
def fall_twist():
    """the water keeps hanging straight down from the lip while the hand turns"""
    n_ = bpy.data.node_groups.get("AD_falltwist")
    if n_: return n_
    g, i, o = geo_tree("falltwist"); P = gattr(g, "root", "FLOAT_VECTOR"); x, y, z = xyz(g, P); t = ((x-TW_X[0])/(TW_X[1]-TW_X[0])).clamp(); w = 1-t*t*t*(t*(t*6-15)+10); a = keyed(g, "tw", [(f, twist(f)) for f in range(1242, 1341, 3)], "LINEAR")
    r = node(g, "ShaderNodeVectorRotate", {"Vector": P, "Center": (0, *TW_PIV), "Angle": a*w}, rotation_type="X_AXIS"); sp_ = node(g, "GeometryNodeSetPosition", {"Geometry": i.outputs[0], "Offset": vm(g, "SUBTRACT", out(r), P)}); g.links.new(sp_.outputs[0], o.inputs[0]); return g
def veil_mat():
    """falling water from far away: soft white cloth that tears into rags on its way down"""
    m, nt = mat("veil"); u, l, s, i = attr(nt, "vu"), attr(nt, "vl"), attr(nt, "fl"), attr(nt, "vi"); t = tick(nt); v = l-t*1.55
    wob = (noise(nt, vec(nt, u*1.5, v*.012, i*3.1), 1., 3., .5)-.5)*(.25+s*1.5); q = u+wob
    big = noise(nt, vec(nt, q*2.2, v*.011, i*7.3), 1., 4., .55); mid = noise(nt, vec(nt, q*8., v*.020, i*11.), 1., 4., .60); fin = noise(nt, vec(nt, q*34., v*.045, i*5.), 1., 3., .6)
    thr = s.step(0., 1., .40, .66); body = (big*.50+mid*.34+fin*.16-thr).step(-.05, .20); ed = (1-u.abs()).step(0., .55); a = body*ed.sqrt()*(ed+(mid-.5)*.9).step(.05, .5)*s.step(0., .02)*(1-s.step(.62, 1.))*s.step(0., .9, .88, .42)
    riv = noise(nt, vec(nt, u*4.6, i*5.7, 0.), 1., 3., .65); a = a*((riv-.5)*3.2+.5+s*2.6-.35).step(.12, .62); lum = (mid*.55+fin*.45).step(.30, .70, .62, 1.06); c = state(nt, vm(nt, "SCALE", mixc(nt, big.step(.35, .65), (.60, .70, .82), (1.12, 1.02, .90)), lum))[0]; c = gloom(nt, c)
    lw = out(node(nt, "ShaderNodeLayerWeight", {"Blend": .5}), 1); a = a*lw.step(.99, .70); finish(nt, mixs(nt, a, node(nt, "ShaderNodeBsdfTransparent"), node(nt, "ShaderNodeEmission", {0: c, 1: .95}))); return m
def veils(who, name, lip, w, m, H, layers=3, reach=1.):
    """curtains of falling water below a lip (points along x)"""
    g = np.random.default_rng(int(abs(lip[0, 0]))); nu, nv = 48, 64; u = np.linspace(-1, 1, nu); s = np.linspace(0, 1, nv); Vs, Fs, A = [], [], {k: [] for k in ("vu", "vl", "fl", "vi", "root")}; o0 = 0
    L = np.stack([np.interp((u*.95+1)/2*(len(lip)-1), np.arange(len(lip)), np.convolve(np.pad(lip[:, k], 2, "edge"), np.ones(5)/5, "valid")) for k in range(3)], 1)
    for q in range(layers):
        a, b = (-1., 1.) if q == 0 else sorted(g.uniform(-1, 1, 2));
        if b-a < .7: a, b = a-.35, b+.35
        uu = np.clip(a+(b-a)*(u+1)/2, -1, 1); p0 = np.stack([np.interp(uu, u, L[:, k]) for k in range(3)], 1); D = (p0[:, 2].mean()-SEA+6)*(1., .82, .66, .9)[q]*reach; jet = (7, 12, 3.5, 10)[q]*(.5+w/40)
        U, S = np.meshgrid(uu, s, indexing="ij"); R = np.repeat(p0[:, None], nv, 1); x = R[..., 0]+(U-uu.mean())*w*.55*S**.8+np.sin(S*5+q*2)*w*.10*S; y = R[..., 1]-jet*np.sqrt(S)+np.sin(U*4.2+q*1.7+S*3)*w*.16*(.15+S)-q*1.1; z = R[..., 2]+.5-(D+(R[..., 2]-p0[:, 2].mean()))*S**1.35
        i_ = np.arange(nu*nv).reshape(nu, nv)+o0; o0 += nu*nv; Vs.append(np.stack([x, y, z], -1).reshape(-1, 3)); Fs.append(np.stack([i_[:-1, :-1], i_[1:, :-1], i_[1:, 1:], i_[:-1, 1:]], -1).reshape(-1, 4))
        A["vu"].append((np.repeat(u[:, None], nv, 1)*(b-a)/2).ravel()*1.0); A["vl"].append((D*S**1.35).ravel()); A["fl"].append(S.ravel()); A["vi"].append(np.full(nu*nv, q+abs(lip[0, 0])*.37)); A["root"].append(R.reshape(-1, 3))
    A = {k: np.concatenate(v) for k, v in A.items()}; A["vu"] = np.concatenate([np.repeat(u[:, None], nv, 1).ravel() for _ in range(layers)])
    o = obj("veil_"+name, mesh_np("veil_"+name, np.concatenate(Vs), np.concatenate(Fs), [m], attrs=A), "life"); o.visible_shadow = o.visible_glossy = False
    if who == "god": o.modifiers.new("twist", "NODES").node_group = fall_twist()
    o.parent = H[who] if H else None; return o
def waterfalls(H):
    vm_ = veil_mat()
    m = water_mat(); g = np.random.default_rng(21); tot = 0; feet = []
    for who, spec in (("adam", ((-192, 21, 900), (-156, 3, 70), (-246, 5, 170), (-322, 14, 420))), ("god", ((196, 19, 860), (158, 3, 70), (252, 5, 170), (338, 15, 420)))):
        h = hand_np(who); co, q = h["co"], h["q"]; N = vnormals(co, q); mid = [];
        for x0, w, n in spec:
            k = np.nonzero((np.abs(co[:, 0]-x0) < w*1.1) & (np.linalg.norm(np.abs(co[:, :1]-x0), axis=1) < w*1.1))[0]; e = -co[k, 2]*.8-co[k, 1]*.6; bins = np.clip(((co[k, 0]-x0)/w*8+8).astype(int), 0, 16); lip = np.array([co[k[bins == b][e[bins == b].argmax()]] if (bins == b).any() else [np.nan]*3 for b in range(17)]); lip = lip[~np.isnan(lip[:, 0])]; veils(who, "%s_%d" % (who, abs(x0)), lip, w, vm_, H, 4 if n > 300 else 2); n = max(24, n//5)
            nr = 2 if w < 8 else 6; ce_ = np.sort(g.uniform(-.92, .92, nr)); wd = g.uniform(.03, .16, nr); pr = g.uniform(.4, 1.6, nr); rk = g.choice(nr, n, p=pr/pr.sum()); r = np.clip(ce_[rk]+g.normal(0, 1, n)*wd[rk], -1, 1); fi = (r+1)/2*(len(lip)-1); i0 = fi.astype(int).clip(0, len(lip)-2); p0 = lip[i0]+(lip[i0+1]-lip[i0])*(fi-i0)[:, None]+g.normal(0, .3, (n, 3)); s = np.linspace(0, 1, 56); rl = g.uniform(.6, 1.25, nr)[rk]*g.uniform(.8, 1.15, n); D = (p0[:, 2]-SEA+10)*np.clip(rl, .5, 1.05); jet = g.uniform(4, 13, nr)[rk]+g.normal(0, 1.2, n); side = g.normal(0, 5, nr)[rk]+g.normal(0, 1.5, n)
            Z = p0[:, 2, None]-D[:, None]*s**1.35; Y_ = p0[:, 1, None]-jet[:, None]*np.sqrt(s)[None]-g.normal(0, 6, n)[:, None]*s**1.6; X = p0[:, 0, None]+side[:, None]*s[None]**.8+g.normal(0, 8, n)[:, None]*s[None]**2+np.sin(s[None]*g.uniform(4, 10, n)[:, None]+g.uniform(0, 6, n)[:, None])*2.2*s[None]
            # before it falls it runs over the skin: up from the lip along the front of the wrist, out of a crack
            from scipy_free import nearest
            m_ = 14; up = g.uniform(16, 40, nr)[rk]*g.uniform(.7, 1.1, n); Q_ = [p0.copy()]; sk = np.nonzero(np.abs(co[:, 0]-x0) < w+25)[0]
            src = np.array([p0[rk == a_].mean(0) if (rk == a_).any() else np.zeros(3) for a_ in range(nr)])[rk]; up = up*0+(g.uniform(14, 44, nr)[rk])
            for j in range(1, m_): q_ = Q_[-1]+np.stack([g.normal(0, .5, n), np.full(n, -.3), np.ones(n)], 1)*(up/(m_-1))[:, None]; k_ = sk[nearest(co[sk], q_)]; t_ = co[k_]+N[k_]*.35; q_ = q_*.35+t_*.65; f_ = .30*(j/(m_-1))**.5; q_[:, 0] += (src[:, 0]-q_[:, 0])*f_; Q_.append(q_)
            Q_ = np.stack(Q_[::-1], 1); X, Y_, Z = np.concatenate([Q_[:, :-1, 0], X], 1), np.concatenate([Q_[:, :-1, 1], Y_], 1), np.concatenate([Q_[:, :-1, 2], Z], 1); s = np.concatenate([np.zeros(m_-1), s])
            P = np.stack([X, Y_, Z], 2); R = g.uniform(.04, .15, n)[:, None]*(1+s[None]*3.2)*(1+.35*np.sin(s[None]*g.uniform(20, 50, n)[:, None])); o = strands("fall_%s_%d" % (who, abs(x0)), P, R, m, "life", {"root": np.repeat(p0[:, None], 69, 1), "fl": np.tile(s, (n, 1))})
            if who == "god": o.modifiers.new("twist", "NODES").node_group = fall_twist()
            o.parent = H[who] if H else None; o.visible_shadow = False; tot += n; feet.append((x0, float(np.median(Y_[:, -1])), w))
    print("WATER", tot, "strands", flush=True); return feet

# ------------------------------------------------------------------ colour streams: everything that loses its colour sends it into the gap
def stream_mat(name, col_=None, speed=2.6, gain=1.):
    m, nt = mat(name); u, s, i = attr(nt, "u"), attr(nt, "s"), attr(nt, "id"); t = tick(nt); v = u-t*speed; n = noise(nt, vec(nt, i*61., v*.10, i*13.), 1., 3., .6); n2 = noise(nt, vec(nt, i*200., v*.22, 0.), 1., 2., .6)
    life = keyed(nt, "life", [(1324, 0.), (1336, 1.), (1358, 1.), (1369, 0.)]) if col_ is None else keyed(nt, "life", [(1320, 0.), (1336, 1.), (1362, 1.), (1374, 0.)]); a = (n*.6+n2*.4+(life-1)*.35).step(.42, .66)*s.step(0., .08)*(1.-s.step(.985, 1.))*life*.85
    cr_ = attr(nt, "cr", 1); state(nt, cr_); c = gloom(nt, cr_, lo=.20, near=20.) if col_ is None else gloom(nt, state(nt, col_)[0], lo=.14); finish(nt, mixs(nt, a, node(nt, "ShaderNodeBsdfTransparent"), node(nt, "ShaderNodeEmission", {0: c, 1: gain}))); return m
def colour_streams():
    g = np.random.default_rng(33); n = 760; k = 64; s = np.linspace(0, 1, k); P0, C0 = [], []
    for who, dy, dv in (("adam", 12., np.array([3., 0, 5.])), ("god", 0., np.array([-3., -1.5, -5.]))):
        h = hand_np(who); co, col_ = h["co"], h["col"]; N = vnormals(co, h["q"]); d = np.linalg.norm(co-G, axis=1); kk = np.nonzero((d > 12) & (d < 230) & (N[:, 1] < .5))[0]; w = 1/d[kk]**1.2; j = g.choice(kk, 250, p=w/w.sum()); P0.append(co[j]+N[j]*.6+[0, dy, 0]+dv); C0.append(N[j])
    P0, C0 = np.concatenate(P0), np.concatenate(C0); m0 = len(P0); a = g.uniform(0, 6.283, n-m0); r = g.uniform(150, 1500, n-m0); far = np.stack([r*np.cos(a), np.abs(r*np.sin(a))*g.choice([1, 1, 1, -.4], n-m0), g.uniform(-280, 260, n-m0)*r/900], 1); P0 = np.concatenate([P0, far]); nn = np.concatenate([C0, np.zeros((n-m0, 3))])
    d = P0-G; L = np.linalg.norm(d, axis=1); u = d/L[:, None]; ax = np.array([.15, -.95, .25]); ax = ax/np.linalg.norm(ax); tw = g.uniform(.5, 1.6, n); e = s**.75; rad = L[:, None]*(1-e)[None]+.25; ang = tw[:, None]*(e[None]**2)*1.6
    c_, s_ = np.cos(ang)[..., None], np.sin(ang)[..., None]; U = u[:, None, :]; V = U*c_+np.cross(np.broadcast_to(ax, U.shape), U)*s_+ax*(U@ax)[..., None]*(1-c_); P = G+V*rad[..., None]+nn[:, None]*(np.sin(s*math.pi)[None]*np.minimum(L*.22, 16)[:, None])[..., None]; wv = g.uniform(0, 6, (n, 3)); P += np.stack([np.sin(s[None]*7+wv[:, i:i+1])*L[:, None]*.02*(1-s)[None] for i in range(3)], 2)
    R = (np.where(np.arange(n) < m0, g.uniform(.03, .10, n), g.uniform(.05, .13, n)*(L/260)**.6))[:, None]*(1-.75*s**2)[None]; cp = np.array([cam(f)[0] for f in range(1324, 1388, 3)]); dn_ = np.min([np.linalg.norm(P-c, axis=2) for c in cp], axis=0); R = R*np.clip((dn_-5)/22, 0, 1); ci = np.where(g.random((n, 1)) < .13, np.array([1.6, .82, .20]), np.array([.80, .82, .86]))*g.uniform(.6, 1.2, (n, 1)); o = strands("colour", P, R, stream_mat("stream", gain=1.35), "gap", {"cr": np.repeat(ci[:, None], k, 1)}); o.visible_shadow = False; show(o, 1325, 1369); print("STREAMS", n, flush=True)
def spout():
    """the sea of clouds is pulled up into the gap: a slender funnel of mist"""
    g = np.random.default_rng(35); n = 90; k = 90; s = np.linspace(0, 1, k); H_ = G[2]-SEA+10; a = g.uniform(0, 6.283, n); q = np.sqrt(g.random(n)); r = (170*(1-s)**2.6+26*(1-s)**.8+.3)[None]*q[:, None]*(1+.25*np.sin(s[None]*g.uniform(3, 9, n)[:, None]+a[:, None])); th = a[:, None]+s[None]**1.3*g.uniform(5., 9., n)[:, None]; bend = np.sin(s*3.1)*22
    P = np.stack([G[0]+r*np.cos(th)+bend*(1-s), G[1]+26*(1-s)**.7+r*np.sin(th), SEA-10+H_*s[None]*np.ones((n, 1))], 2); R = g.uniform(.05, .26, n)[:, None]*(3.2*(1-s)**1.1+.14)[None]*(1+.5*np.sin(s[None]*g.uniform(8, 20, n)[:, None]+a[:, None])); o = strands("spout", P, R, stream_mat("mist", (.86, .82, .76), 3.4, .8), "gap"); o.visible_shadow = False; show(o, 1321, 1374)

# ------------------------------------------------------------------ solid bits that move by themselves: one mesh, one node group
def bits(name, C, size, colr, nrm, m, t0, vel, spin, mode, c="life", flat=True, seed=3, frames=None, extra=None):
    """C centres (n,3), size (n,), colr (n,3), nrm (n,3) upright axis, t0 (n,) start frame, vel (n,3), spin (n,) rad per frame. mode 'fly' or 'pull'"""
    g = np.random.default_rng(seed); V, F, A = [], [], {k: [] for k in ("ce", "cr", "ax", "ve")}; S = {k: [] for k in ("t0", "sp", "sd")}; k0 = 0
    for i in range(len(C)):
        z = nrm[i]/np.linalg.norm(nrm[i]); x = np.cross(z, g.normal(size=3)); x /= np.linalg.norm(x); y = np.cross(z, x); n = int(g.integers(12, 19) if len(C) < 4000 else g.integers(8, 13)); a = (np.arange(n)+g.uniform(-.38, .38, n))/n*2*math.pi; r = (.86+.20*np.cos(a*2+g.uniform(0, 6))+.13*np.cos(a*3+g.uniform(0, 6))+g.uniform(-.13, .10, n))*size[i]
        if flat:                                                                   # a flake: irregular plate, a little curled, white lime behind
            th = size[i]*g.uniform(.05, .10); cu = size[i]*g.uniform(.05, .28); ring = [(r[j]*math.cos(a[j]), r[j]*math.sin(a[j])) for j in range(n)]; top = [(0, 0, 0)]+[(p*.55, q*.55, cu*.3) for p, q in ring]+[(p, q, cu) for p, q in ring]; bot = [(p, q, h-th) for p, q, h in top]; v = np.array(top+bot); f = []; N_ = len(top)
            for j in range(n): j2 = (j+1) % n; f += [(0, 1+j, 1+j2, 1+j2), (1+j, 1+n+j, 1+n+j2, 1+j2), (N_, N_+1+j2, N_+1+j, N_+1+j), (N_+1+j, N_+1+j2, N_+1+n+j2, N_+1+n+j), (1+n+j, N_+1+n+j, N_+1+n+j2, 1+n+j2)]
            sd = [0]*N_+[1]*N_
        elif flat is None:                                                         # a drop, stretched along its flight, thick head, thin tail
            ln = size[i]*g.uniform(1.4, 5.); rr = [(-1., .0), (-.62, .13), (-.15, .30), (.25, .50), (.55, .62), (.78, .56), (.93, .34), (1., 0.)]; NS = 9 if len(C) < 9000 else 7; v = np.array([(q_*size[i]*.5*math.cos(k_*2*math.pi/NS), q_*size[i]*.5*math.sin(k_*2*math.pi/NS), h_*ln) for h_, q_ in rr for k_ in range(NS)]); f = [(NS*l_+k_, NS*l_+(k_+1) % NS, NS*l_+NS+(k_+1) % NS, NS*l_+NS+k_) for l_ in range(7) for k_ in range(NS)]; sd = [0]*len(v)
        else:                                                                      # a stone: a rough block
            v = np.array([(sx, sy, sz) for sx in (-1, 1) for sy in (-1, 1) for sz in (-1, 1)], float)*size[i]*g.uniform(.45, .95, 3)*g.uniform(.72, 1.1, (8, 1))+g.normal(0, .09*size[i], (8, 3)); f = [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]; sd = [1]*8
        w = v[:, :1]*x+v[:, 1:2]*y+v[:, 2:]*z; V.append(w); F += [tuple(p+k0 for p in q) for q in f]; k0 += len(w); m_ = len(w); A["ce"].append(np.tile(C[i], (m_, 1))); A["cr"].append(np.tile(colr[i], (m_, 1))); ax = g.normal(size=3); A["ax"].append(np.tile(ax/np.linalg.norm(ax), (m_, 1))); A["ve"].append(np.tile(vel[i], (m_, 1))); S["t0"].append(np.full(m_, t0[i])); S["sp"].append(np.full(m_, spin[i])); S["sd"].append(np.array(sd, float))
    T3 = [f[:3] for f in F if f[2] == f[3]]; Q4 = [f for f in F if f[2] != f[3]]; at = {k: np.concatenate(v) for k, v in {**A, **S}.items()}; V = np.concatenate(V); me = mesh_np(name, V, [np.array(T3).reshape(-1, 3), np.array(Q4).reshape(-1, 4)], [m], flat is None, at)
    gr, gi, go = geo_tree(name); t = frame_value(gr); tau = (t-gattr(gr, "t0")).max(0.); L0 = E(gr, node(gr, "GeometryNodeInputPosition").outputs[0]); ce, ve = gattr(gr, "ce", "FLOAT_VECTOR"), gattr(gr, "ve", "FLOAT_VECTOR"); rot = node(gr, "ShaderNodeVectorRotate", {"Vector": L0, "Axis": gattr(gr, "ax", "FLOAT_VECTOR"), "Angle": tau*gattr(gr, "sp")}, rotation_type="AXIS_ANGLE")
    if mode == "burst":
        R = keyed(gr, "R", [(f, burst(f)) for f in range(F_TOUCH, 1457)], "LINEAR"); CT = keyed(gr, "cut", [(f, cut(f)) for f in range(1428, 1457, 2)], "LINEAR"); FL = keyed(gr, "flat", [(f, AT_flat(f)) for f in range(1430, 1457, 2)], "LINEAR"); rl = vm(gr, "LENGTH", ce, o=1).max(.01); dr = (t-1396.).max(0.)
        q = vm(gr, "ADD", vm(gr, "MULTIPLY", vm(gr, "SCALE", ce, rl.max(CT*1.05)/rl*R), vec(gr, 1., 1., FL)), vm(gr, "ADD", vm(gr, "SCALE", out(rot), (R/120.).min(1.)), vec(gr, 0., 0., dr*dr*-.006)))
    elif mode == "fly":
        if name in ("flakes", "sparkchips"): L0 = vm(gr, "SCALE", L0, (tau*.25).clamp()); put(gr, L0, rot.inputs["Vector"])
        p = vm(gr, "ADD", ce, vm(gr, "ADD", vm(gr, "SCALE", ve, tau*(1-(tau*-.10).exp())), vec(gr, 0., 0., tau*tau*-.004))); q = vm(gr, "ADD", p, out(rot))
    else:                                                                          # pulled into the gap with a swirl, faster and faster
        k = keyed(gr, "pull", [(1322, 1.), (1338, .84), (1356, .50), (1368, .20), (1375, .0)]); d = vm(gr, "SUBTRACT", ce, tuple(G)); r_ = node(gr, "ShaderNodeVectorRotate", {"Vector": d, "Axis": (.15, -.95, .25), "Angle": (1-k)*2.6}, rotation_type="AXIS_ANGLE"); q = vm(gr, "ADD", vm(gr, "ADD", vm(gr, "SCALE", out(r_), k), tuple(G)), vm(gr, "SCALE", out(rot), (k*3).min(1.)))
    sp_ = node(gr, "GeometryNodeSetPosition", {"Geometry": gi.outputs[0], "Position": q}); gr.links.new(sp_.outputs[0], go.inputs[0]); o = obj(name, me, c); o.modifiers.new("g", "NODES").node_group = gr
    if frames: show(o, *frames)
    print("BITS", name, len(C), flush=True); return o
def bit_mat(name, stone=False, state_=True):
    m, nt = mat(name); ob = out(node(nt, "ShaderNodeTexCoord"), 3); P = geom(nt, 0); c = attr(nt, "cr", 1); n = noise(nt, vm(nt, "ADD", vm(nt, "SCALE", attr(nt, "ax", 1), 40.), ob), 1.6 if not stone else 2.2, 5., .65); c = vm(nt, "SCALE", c, .72+n*.56)
    if not stone: c = mixc(nt, attr(nt, "sd").step(.3, .7), c, vm(nt, "SCALE", (.74, .67, .56), .7+n*.5))
    finish(nt, node(nt, "ShaderNodeBsdfPrincipled", {"Base Color": state(nt, c, P)[0] if state_ else c, "Roughness": .85, "Specular IOR Level": .25, "Normal": bump(nt, n, .6, .25)})); return m
def flakes():
    """paint flakes as big as roofs: they lift off in our wind, just as the lens comes past"""
    g = np.random.default_rng(41); m = bit_mat("flake"); h = hand_np("adam"); co, N, cl = h["co"]+[0, 12, 0], vnormals(h["co"], h["q"]), h["col"]; best = np.full(len(co), 1e9); tm = np.zeros(len(co)); vv = np.zeros((len(co), 3))
    for f in range(1262, 1324): p = cam(f)[0]; w = np.linalg.norm(co-p, axis=1); k = w < best; best[k] = w[k]; tm[k] = f; vv[k] = cam(f+1)[0]-p
    k = np.nonzero((co[:, 0] < -30) & (best < 90) & (((np.array([cam(int(f))[0] for f in tm])-co)*N).sum(1) > 0))[0]; w = 1/(best[k]+12)**1.3; nf = 420; j = g.choice(k, nf, replace=False, p=w/w.sum()); d = best[j]; sz = np.clip(d/60, .25, 1.4)*(.5+2.2*g.random(nf)**2.2); t0 = tm[j]-g.uniform(-3, 16, nf); from ad_fresco import arm_mesh; from scipy_free import nearest; V_, F_, A_ = arm_mesh("adam"); cj = A_["col"][nearest(V_+[0, 12, 0], co[j])]*[1.03, .97, 1.10]; vel = N[j]*g.uniform(.10, .50, (nf, 1))+vv[j]*g.uniform(.04, .22, (nf, 1))+g.normal(0, .06, (nf, 3)); fo = bits("flakes", co[j]+N[j]*.12, sz, cj, N[j], m, t0, vel, g.normal(0, .10, nf), "fly", seed=5, frames=(1240, 1345)); fo.visible_shadow = False
def stones():
    """rubble of the hands, pulled out of the cracks into the gap"""
    g = np.random.default_rng(43); m = bit_mat("stone", True); mf = bit_mat("flake2"); C, S_, K, Nn = [], [], [], []
    for who, off in (("adam", [3, 12, 5]), ("god", [-3, -1.5, -5])):
        h = hand_np(who); co, N = h["co"]+off, vnormals(h["co"], h["q"]); d = np.linalg.norm(co-G, axis=1); k = np.nonzero((d < 150) & (d > 14))[0]; w = 1/d[k]; j = g.choice(k, 900, p=w/w.sum()); C.append(co[j]+N[j]*g.uniform(1, 14, (900, 1))); S_.append(np.clip(d[j]/60, .12, 1.)*(.10+.75*g.random(900)**3)); K.append(h["col"][j]); Nn.append(N[j])
    C, S_, K, Nn = map(np.concatenate, (C, S_, K, Nn)); st = g.random(len(C)) < .45; K[st] = np.array([(.34, .17, .10), (.45, .38, .30), (.30, .24, .18)])[g.integers(0, 3, st.sum())]; n = len(C); z = np.zeros((n, 3))
    for nm, k, mm, fl in (("stones", st, m, False), ("chips", ~st, mf, True)): bits(nm, C[k], S_[k], K[k], Nn[k], mm, np.full(k.sum(), 1322.), z[k], g.normal(0, .06, k.sum()), "pull", "gap", fl, 7, (1323, 1375))
    # the last second before the touch: the sparks knock chips of paint off both finger tips
    C, K, Nn = [], [], []; g = np.random.default_rng(47)
    for who, q in (("adam", 0), ("god", 1)):
        h = hand_np(who); co, N = h["co"]+move(1374)[q], vnormals(h["co"], h["q"]); d = np.linalg.norm(co-G, axis=1); k = np.nonzero(d < 13)[0]; w = 1/(d[k]+2)**1.5; j = g.choice(k, 210, p=w/w.sum()); C.append(co[j]+N[j]*.05); K.append(h["col"][j]*[1.03, .97, 1.1]); Nn.append(N[j])
    C, K, Nn = map(np.concatenate, (C, K, Nn)); n = len(C); out_ = (C-G)/np.linalg.norm(C-G, axis=1)[:, None]; t0 = g.uniform(1362, 1387, n)
    bits("sparkchips", C, .06+.36*g.random(n)**2.4, K, Nn, bit_mat("flake3"), t0, Nn*g.uniform(.10, .42, (n, 1))+out_*g.uniform(.02, .22, (n, 1))+g.normal(0, .07, (n, 3))+[0, -.06, .05], g.normal(0, .22, n), "fly", "gap", True, 8, (1362, 1390))

def birds():
    """white birds as fine as dust: the only measure for the size of the hands"""
    dk_ = []; g = np.random.default_rng(51); V, F, w, ph, ce, ve = [], [], [], [], [], []; k0 = 0
    fl = [((39.5, 25, 29), (1.5, -.2, .84), 46, 13), ((-40, -40, -96), (1.1, .2, .10), 90, 46), ((-60, -120, -70), (1.1, .5, .16), 130, 70), ((150, -60, 90), (-.9, .4, .05), 110, 60), ((-250, 60, 110), (1., -.35, .1), 150, 85), ((260, -140, -90), (-.7, .75, .2), 120, 70), ((20, 200, 60), (.8, .1, .1), 140, 120), ((-150, -40, 140), (1.2, -.2, -.1), 60, 30), ((-20, -30, 70), (.9, .3, -.12), 50, 26)]
    for c, v, n, r in fl:
        v = np.array(v); d = v/np.linalg.norm(v); s_ = np.cross(d, [0, 0, 1.]); s_ /= np.linalg.norm(s_); u = np.cross(s_, d)
        for i in range(n):
            dk_.append([1. if n == 46 else (.15 if n == 90 else 0.)]*9); q = np.array(c)+g.normal(0, .5, 3)*[r, r*.8, r*.35]; z = g.uniform(.8, 1.25); p = [d*1.0, -d*.9, s_*1.0+d*.15, s_*2.3-d*.55, -s_*1.0+d*.15, -s_*2.3-d*.55, s_*.12, -s_*.12, -u*.16]; z *= 1.75 if n == 46 else 1.; V += [a*z*.62 for a in p]; b = k0; F += [(b, b+6, b+2), (b+2, b+6, b+1), (b+2, b+1, b+3), (b, b+4, b+7), (b+4, b+1, b+7), (b+4, b+5, b+1), (b, b+8, b+6), (b, b+7, b+8), (b+8, b+1, b+6), (b+8, b+7, b+1)]; w += [0, 0, .42, 1, .42, 1, 0, 0, 0]; ph += [g.uniform(0, 6.28)]*9; ce += [q]*9; ve += [v*g.uniform(.92, 1.08)]*9; k0 += 9
    m, nt = mat("bird"); dk = attr(nt, "w").step(.5, 1.).max(attr(nt, "dk")*.85); c = mixc(nt, dk, (.86, .83, .78), (.10, .09, .09)); c = state(nt, c)[0]; finish(nt, mixs(nt, .4, node(nt, "ShaderNodeBsdfDiffuse", {0: c}), node(nt, "ShaderNodeBsdfTranslucent", {0: c})))
    me = mesh_np("birds", V, np.array(F), [m], False, {"w": np.array(w), "dk": np.concatenate(dk_), "ph": np.array(ph), "ce": np.array(ce), "ve": np.array(ve)}); gr, gi, go = geo_tree("birds"); t = frame_value(gr)-1240; pp, w_ = gattr(gr, "ph"), gattr(gr, "w"); L0 = E(gr, node(gr, "GeometryNodeInputPosition").outputs[0]); gl = (t*.021+pp).sin().step(-.2, .5); fp = ((t*.62+pp*3).sin()+.15)*gl
    q = vm(gr, "ADD", vm(gr, "ADD", gattr(gr, "ce", "FLOAT_VECTOR"), vm(gr, "SCALE", gattr(gr, "ve", "FLOAT_VECTOR"), t)), vm(gr, "ADD", L0, vec(gr, (t*.05+pp*2).sin()*1.6, 0., w_*fp*1.0+(t*.043+pp).sin()*1.8))); sp_ = node(gr, "GeometryNodeSetPosition", {"Geometry": gi.outputs[0], "Position": q}); gr.links.new(sp_.outputs[0], go.inputs[0]); o = obj("birds", me, "life"); show(o, 1165, 1388); o.modifiers.new("g", "NODES").node_group = gr; print("BIRDS", k0//9, flush=True); return o

def lightning():
    """the spark between the fingers: from 1333 on it never stops, and in the storm it is the only light"""
    g = np.random.default_rng(61); m, nt = mat("bolt"); finish(nt, node(nt, "ShaderNodeEmission", {0: mixc(nt, keyed(nt, "boltblue", [(1360, 0.), (1370, 1.)], "LINEAR"), (1., .84, .60), (.74, .88, 1.)), 1: 11.}))
    def path(a, b, n=33, k=.16):
        P = np.array([a, b], float)
        while len(P) < n: L = np.linalg.norm(P[1:]-P[:-1], axis=1); mid = (P[1:]+P[:-1])/2+g.normal(size=(len(P)-1, 3))*(L*k)[:, None]; Q = np.empty((len(P)*2-1, 3)); Q[0::2] = P; Q[1::2] = mid; P = Q
        return P[:n]
    sk = lambda f: float(np.interp(f, *zip(*SPARK))); ev = [(f, 2) for f in range(1333, 1364, 2)]; A, B_ = hand_np("adam")["co"], hand_np("god")["co"]; EK = [(1315, 0.)]; GK = []
    # the light of the spark falls off softly, so that not only the tips but the whole fingers come out of the dark
    l = bpy.data.lights.new("AD_boltl", "POINT"); l.shadow_soft_size = 1.2; l.color = (1., .72, .40); lo = obj("boltl", l, "gap", tuple(G))
    soft_light(l, 6.)
    for i, (f, d) in enumerate(ev):
        oa, ob = move(f); da, db = A+oa, B_+ob; ta = da[np.argsort(np.linalg.norm(da-G, axis=1))[:900]]; tb = db[np.argsort(np.linalg.norm(db-G, axis=1))[:900]]; P = []; late = f > 1371; n0, n1 = (4, 15) if late else (3, 10)
        for j in range(n0): P.append(path(ta[g.integers(len(ta))], tb[g.integers(len(tb))]))
        for j in range(n1): q = P[g.integers(n0)]; e = q[g.integers(6, 28)]; P.append(path(e, e+g.normal(size=3)*np.linalg.norm(ta.mean(0)-tb.mean(0))*.35, 33, .2))
        P = np.array(P); D_ = np.linalg.norm(cam(f)[0]-G); R = np.where(np.arange(len(P)) < n0, 1., .45)[:, None]*np.linspace(1., .35, 33)[None]*D_*(.0011 if late else .0009); o = strands("bolt%d" % i, P, R, m, "gap"); o.visible_shadow = o.visible_diffuse = o.visible_glossy = False; show(o, f, f+d-1)
    # the last second: a few real bolts from tip to tip (ad_bolts.py), a new shape in every frame, with a soft glow round each
    import ad_bolts; mg, nt = mat("boltglow"); fc = 1-out(node(nt, "ShaderNodeLayerWeight", {"Blend": .5}), 1); st = ((fc**3.)*.07+(fc**8.)*.12)*(1-geom(nt, 6)); ad = node(nt, "ShaderNodeAddShader"); nt.links.new(node(nt, "ShaderNodeBsdfTransparent").outputs[0], ad.inputs[0]); nt.links.new(node(nt, "ShaderNodeEmission", {0: (.42, .68, 1., 1), 1: st}).outputs[0], ad.inputs[1]); finish(nt, ad)
    for f in range(ad_bolts.F0+1, ad_bolts.F1+1):
        P, R, main = ad_bolts.bolts(f); D_ = np.linalg.norm(cam(f)[0]-G); V, F = ad_bolts.tubes(P[main], D_*.042)
        for o in (strands("arc%d" % f, P, R, m, "gap"), obj("arcglow%d" % f, mesh_np("arcglow%d" % f, V, F, [mg], True), "gap")): o.visible_shadow = o.visible_diffuse = o.visible_glossy = False; show(o, f, f)
    for f, c_ in ((1360, (1., .72, .40)), (1370, (.60, .79, 1.)), (1388, (.60, .79, 1.))): l.color = c_; l.keyframe_insert("color", frame=f)
    for f in range(1316, 1390): gap = max(5., float(closing(f)) if np.ndim(closing(f)) == 0 else 8.); k = sk(f)*(.80+.40*g.random()); EK.append((f, 2600.*k*(.77-.10*min(1., max(0., (f-1350)/20.))))); GK.append((f, k))
    key(l, "energy", EK, "LINEAR")
    for f in range(1316, 1390): lo.location = tuple(G+(cam(f)[0]-G)*.15); lo.keyframe_insert("location", frame=f)          # a little in front, so that the nails catch it too
    set_interp(lo, "LINEAR", "location")
    # its glow in the damp air: a ball that only adds light, brightest in the middle
    m2, nt = mat("glow"); fc = 1-out(node(nt, "ShaderNodeLayerWeight", {"Blend": .5}), 1); k = keyed(nt, "glow", [(1315, 0.)]+GK+[(1390, 0.)], "LINEAR"); st = ((fc**5.)*.30+(fc**22.)*.9)*k*(1-geom(nt, 6))
    ad = node(nt, "ShaderNodeAddShader"); nt.links.new(node(nt, "ShaderNodeBsdfTransparent").outputs[0], ad.inputs[0]); nt.links.new(node(nt, "ShaderNodeEmission", {0: spark_col(nt), 1: st}).outputs[0], ad.inputs[1]); finish(nt, ad)
    bpy.ops.mesh.primitive_uv_sphere_add(segments=64, ring_count=32, radius=1); o = bpy.context.object; o.name = "AD_glow"; [c.objects.unlink(o) for c in list(o.users_collection)]; col("gap").objects.link(o); o.data.shade_smooth(); o.data.materials.append(m2); o.location = tuple(G); o.visible_shadow = o.visible_diffuse = o.visible_glossy = False; show(o, 1316, 1389)
    for f in range(1316, 1390): r = np.linalg.norm(cam(f)[0]-G)*.24; o.scale = (r, r, r); o.keyframe_insert("scale", frame=f)
    set_interp(o, "LINEAR", "scale")
def build(H, cloud=None):
    feet = waterfalls(H); birds(); flakes(); stones(); colour_streams(); spout(); lightning(); return feet
