"""ADAM: living fresco. fields() is the one recipe for cracks, lost plaster and bricks; geometry nodes push the mesh with it, the shader paints with it, so both fit to the pixel.
Lengths are rest units of the base hand (1 = about 1.2 world units = 12 m)."""
from ad_core import *

def fields(nt, P, fine=True, dm=None, jd=None, jw=None):
    """P: rest position. -> dict of masks 0..1 and h (height, rest units)"""
    n3 = lambda s, a, d=2.: vm(nt, "SCALE", vm(nt, "SUBTRACT", noise(nt, P, s, d, .5, True), (.5, .5, .5)), a)
    W = vm(nt, "ADD", vm(nt, "ADD", P, n3(.030, 26.)), vm(nt, "ADD", n3(.15, 5.5), n3(.9, .75, 3.)))
    e1 = out(voro(nt, W, 1/27., "DISTANCE_TO_EDGE"), 0)*27.; r1 = xyz(nt, out(voro(nt, W, 1/27.), 1))
    e2 = out(voro(nt, W, 1/6.2, "DISTANCE_TO_EDGE"), 0)*6.2; r2 = xyz(nt, out(voro(nt, W, 1/6.2), 1))
    wear = noise(nt, vm(nt, "ADD", P, (31., 7., 3.)), .021, 3., .55)-.055; wide = noise(nt, vm(nt, "ADD", P, (5., 77., 13.)), .045, 2.)
    w1 = wide.step(.40, .72, .04, .33); w1 = w1*dm.step(.05, .8, .25, 1.); c1 = e1.step(w1*.40, w1*1.05, 1., 0.)*dm.step(.24, .46); w2 = wear.step(.35, .7, .014, .070); c2 = e2.step(w2*.5, w2*1.5, 1., 0.)*wear.step(.36, .56)
    m2 = (r2[0]-(1.02-wear.step(.52, .76)*.50)).gt(0.); m1 = ((r1[0]-.84).gt(0.))*((wear-.47).gt(0.)); m1 = m1*e1.step(.5, .9, 0., 1.).gt(.5); m1 = m1*(dm-.80).gt(0.); m2 = (m2*(dm-.56).gt(0.)).max(m1)*(e2.step(.06, .10).gt(.5).max(m1))
    cup = (e2*-2.4).exp()*(1-m2)*wear.step(.40, .62)*.13
    grain = noise(nt, P, 1.9, 5., .62); rough = (grain-.5)
    # the masonry behind the plaster: courses of brick, laid across the arm
    x, y, z = xyz(nt, vm(nt, "ADD", P, n3(.4, .35))); u = x*.80+y*.60; row = (z/1.55); rf = row._m("FLOOR"); off = (rf*.5)._m("FRACT"); bx = (u/3.3+off); fx, fz = bx._m("FRACT"), row._m("FRACT"); mort = ((fx-.5).abs().step(.455, .485)).max((fz-.5).abs().step(.40, .455)); bid = (bx._m("FLOOR")*12.9898+rf*78.233).sin()._m("MULTIPLY", 43758.5)._m("FRACT")
    h = c1*dm.step(.1, .8, -.40, -.95)+c2*(1-m2)*-.34+m2*(-.50+rough*.26)*(1-m1)+m1*(-1.55+(bid-.5)*.30-mort*.34+rough*.22)+cup+(noise(nt, P, .13, 2.)-.5)*.35
    fold = ((jd*1.75+(noise(nt, P, .55, 2.)-.5)*2.6).sin().abs()*-1+1)**3.*jw; h = h-fold*.17+jw*.06        # three or four fine lines over the finger joints (deeper it was an elephant's trunk)
    d = dict(fold=fold, e1=e1, e2=e2, c1=c1, c2=c2, m1=m1, m2=m2, wear=wear, h=h, grain=grain, mort=mort, bid=bid, r1=r1, r2=r2, w1=w1)
    if fine: d["e3"] = out(voro(nt, vm(nt, "ADD", W, n3(2.6, .22)), 1/1.25, "DISTANCE_TO_EDGE"), 0)*1.25
    return d

def wear_net(nt, P): return noise(nt, P, .16, 3., .55).step(.38, .56, .25, 1.)
def fresco_mat(name="fresco", tint=(1, 1, 1), use_state=True):
    m, nt = mat(name); P = attr(nt, "rest", 1); F = fields(nt, P, True, attr(nt, "dmg"), attr(nt, "jd"), attr(nt, "jw")); col_ = attr(nt, "col", 0); nz = xyz(nt, geom(nt, 1))[2]
    # paint: the colours of the scan, freed from their yellow varnish: cream lights, rose flesh, cool green-grey in the half shade; laid on in long fine strokes of the brush, wet in wet
    lum = vm(nt, "DOT_PRODUCT", col_, (.30, .55, .15), o=1); clean = vm(nt, "MULTIPLY", col_, (1.02, .97, 1.12)); fade = noise(nt, P, .05, 3., .55); rosy = noise(nt, vm(nt, "ADD", P, (91., 3., 44.)), .034, 3., .5)
    wv = vm(nt, "SCALE", noise(nt, P, .045, 2., .5, True), 14.); q = vm(nt, "MULTIPLY", vm(nt, "ADD", P, wv), (2.1, 2.1, .16)); q2 = vm(nt, "MULTIPLY", vm(nt, "ADD", vm(nt, "ADD", P, wv), (40., 9., 0.)), (5.2, 5.2, .30)); hat = noise(nt, q, 1., 3., .6); hat2 = noise(nt, q2, 1., 2., .6); blot = noise(nt, P, .30, 4., .6)
    paint = vm(nt, "MULTIPLY", clean, tuple(tint)); paint = mixc(nt, rosy.step(.48, .70)*.30, paint, vm(nt, "MULTIPLY", paint, (1.16, .74, .66))); paint = mixc(nt, rosy.step(.52, .34)*.26, paint, vm(nt, "MULTIPLY", paint, (.84, 1.0, .90)))
    strokes = (hat.step(.40, .62)-.5)*.42+(hat2.step(.40, .62)-.5)*.30; light = vm(nt, "ADD", vm(nt, "SCALE", paint, 1.32), (.055, .040, .026)); dark = vm(nt, "MULTIPLY", paint, (.66, .56, .52)); paint = mixc(nt, strokes.max(0.)*1.5, mixc(nt, (strokes*-1).max(0.)*1.35, paint, dark), light)
    paint = vm(nt, "SCALE", paint, .90+blot*.22); paint = mixc(nt, fade.step(.54, .80)*.24, paint, (.74, .62, .47)); spots = noise(nt, P, 3.1, 2., .5).step(.68, .75); paint = mixc(nt, spots*.30*blot, paint, (.76, .68, .56))
    nl = attr(nt, "nail"); paint = mixc(nt, nl.step(.12, .90)*.62, paint, vm(nt, "SCALE", mixc(nt, .35, (.80, .56, .47), paint), .92+hat*.24)); paint = vm(nt, "SCALE", paint, 1-(nl*(1-nl)*4).clamp()*.16); paint = mixc(nt, F["fold"].clamp()*.30, paint, vm(nt, "MULTIPLY", paint, (.52, .38, .34)))
    paint = mixc(nt, F["e2"].step(.0, .5, 1., 0.)*.10, paint, (.36, .24, .14))                                  # dirt gathers along the cracks
    lime = mixc(nt, F["grain"], (.62, .54, .43), (.80, .73, .62)); sand = noise(nt, P, 6.5, 2., .7); arr = mixc(nt, sand.step(.35, .68), (.27, .21, .15), (.56, .47, .36))
    br = mixc(nt, F["bid"], (.26, .125, .075), (.46, .27, .17)); br = mixc(nt, F["grain"].step(.42, .70)*.55, br, (.56, .40, .28)); br = mixc(nt, F["mort"], br, (.50, .45, .37))
    c = mixc(nt, F["m2"], paint, arr); c = mixc(nt, F["m1"], c, br)
    rimw = F["e2"].step(.05, .20, 1., 0.)*F["wear"].step(.42, .6)*(1-F["m2"]); c = mixc(nt, rimw*.75, c, lime)                      # broken edge: white lime under the paint
    fine = F["e3"].step(.006, .026, 1., 0.)*F["wear"].step(.30, .55, .10, .8)*(1-F["m2"]); c = vm(nt, "SCALE", c, 1-fine*.45); c = mixc(nt, F["c2"]*.80, c, vm(nt, "MULTIPLY", c, (.34, .22, .14))); c = mixc(nt, F["c1"]*.92, c, (.105, .058, .030))
    # moss and small green life where water stands: along the big cracks, on top
    moss = (F["e1"].step(.2, 2.2, 1., 0.)*.9+F["m2"]*.35)*nz.step(.05, .55)*noise(nt, P, .09, 3.).step(.50, .66)*noise(nt, P, 2.2, 4., .65).step(.38, .56); c = mixc(nt, moss.clamp()*.85, c, mixc(nt, noise(nt, P, 5., 2.), (.030, .050, .012), (.13, .17, .045)))
    # close to the gap the lens is only a hand's breadth away: there the paint is a relief, scaled, with patches of bare lime and a net of fine cracks (no smooth plastic skin)
    nr = (vm(nt, "LENGTH", vm(nt, "SUBTRACT", geom(nt, 0), tuple(G)), o=1)*(-1/17.)).exp()*1.5; nr = nr.clamp(); sc1 = noise(nt, P, 1.15, 6., .70); lost = (sc1+(blot-.5)*.35).step(.585, .605)*nr; ed_ = (sc1+(blot-.5)*.35).step(.560, .588)*(1-lost)*nr; e4 = out(voro(nt, vm(nt, "ADD", P, vm(nt, "SCALE", noise(nt, P, 2., 3., .6, True), .9)), 1.15, "DISTANCE_TO_EDGE"), 0); net = e4.step(.010, .034, 1., 0.)*nr*(1-lost)*wear_net(nt, P)*(1-nl*.92); lost = lost*(1-nl*.7); c = vm(nt, "SCALE", c, 1-(nl*(1-nl)*4).clamp()*nr*.30)
    c = mixc(nt, lost*.62, c, vm(nt, "SCALE", lime, .80+sand*.35)); c = vm(nt, "SCALE", c, (1-net*.62)*(1-ed_*.30)); c = vm(nt, "SCALE", c, 1+nr*((hat-.5)*.9+(hat2-.5)*.8))
    cc = state(nt, c)[0] if use_state else c
    hh = nr*(1-nl*.75)*(lost*-.26+net*-.20+(hat-.5)*.16+(hat2-.5)*.12+noise(nt, P, 9., 4., .7)*.07)+F["grain"]*.10*(1+F["m2"]*2.2)+hat*.025+fine*-.06+sand*.05*F["m2"]+moss.clamp()*noise(nt, P, 7., 3.)*.22+blot*.05
    b = node(nt, "ShaderNodeBsdfPrincipled", {"Base Color": cc, "Roughness": .86-nl.step(.3, .95)*.50, "Specular IOR Level": nl*.26+.24, "Normal": bump(nt, hh, .9, 1.2)}); finish(nt, b); return m

def displace_group():
    g = bpy.data.node_groups.get("AD_displace")
    if g: return g
    g, i, o = geo_tree("displace"); P = gattr(g, "rest", "FLOAT_VECTOR"); F = fields(g, P, False, gattr(g, "dmg"), gattr(g, "jd"), gattr(g, "jw")); amp = gattr(g, "amp"); N = out(node(g, "GeometryNodeInputNormal"), 0)
    sp_ = node(g, "GeometryNodeSetPosition", {"Geometry": i.outputs[0], "Offset": vm(g, "SCALE", N, F["h"]*amp*1.2)}); g.links.new(sp_.outputs[0], o.inputs[0]); return g

def twist_group():
    """God turns his hand: rotation about the line through his finger tip, dying out along the forearm"""
    g, i, o = geo_tree("twist"); P = E(g, node(g, "GeometryNodeInputPosition").outputs[0]); x, y, z = xyz(g, P); t = ((x-TW_X[0])/(TW_X[1]-TW_X[0])).clamp(); w = 1-t*t*t*(t*(t*6-15)+10); a = keyed(g, "tw", [(f, twist(f)) for f in range(1242, 1341, 3)], "LINEAR")
    r = node(g, "ShaderNodeVectorRotate", {"Vector": P, "Center": (0, *TW_PIV), "Angle": a*w}, rotation_type="X_AXIS"); sp_ = node(g, "GeometryNodeSetPosition", {"Geometry": i.outputs[0], "Position": out(r)}); g.links.new(sp_.outputs[0], o.inputs[0]); return g
def bake(o):
    """applies all modifiers of o into a new mesh"""
    dg = bpy.context.evaluated_depsgraph_get(); dg.update(); me = bpy.data.meshes.new_from_object(o.evaluated_get(dg), preserve_all_data_layers=True, depsgraph=dg); old = o.data; o.modifiers.clear(); o.data = me; me.name = old.name; bpy.data.meshes.remove(old); return me

def arm_mesh(who, cut0=26.):
    """-> V, F, attributes of one arm with a broken end; offset of the rest space so that the two hands do not have the same cracks"""
    z = np.load(os.path.join(DATA, "hand_%s.npz" % who)); co, q, fs, rest, c = z["co"].astype(float), z["q"], z["fs"], z["rest"].astype(float), z["col"]
    E, W = np.array([294.2, 0., 1090.5]), np.array([375.9, -63.5, 881.6]); ax = (W-E)/np.linalg.norm(W-E); t = (rest-E)@ax                          # 0 elbow .. 232 wrist
    g = np.random.default_rng(3 if who == "adam" else 8); wob = sum(np.sin(rest@v+p)*a for v, p, a in [(g.normal(size=3)*f, g.uniform(0, 6), 5./(1+f*9)) for f in (.03, .05, .09, .17, .3, .5)]); cut = cut0+wob*1.5
    keep = (t > cut)[q].all(1); q, fs = q[keep], fs[keep]; u, inv = np.unique(q, return_inverse=True); q = inv.reshape(-1, 4)
    amp = np.clip((t[u]-cut[u])/6, .25, 1); nails = np.zeros(len(co)); nails[np.unique(z["q"][np.isin(z["fs"], (83, 79, 75, 71, 67))])] = 1; amp = amp*(1-.8*nails[u])
    seg = {76: .27, 77: .18, 78: .08, 79: 0., 80: .7, 81: .45, 82: .14, 83: 0., 72: .6, 73: .4, 74: .12, 75: 0., 68: .6, 69: .4, 70: .12, 71: 0., 64: .6, 65: .4, 66: .12, 67: 0.}; dmg = np.ones(len(co)); zq = z["q"]
    for k_, v_ in seg.items(): dmg[np.unique(zq[z["fs"] == k_])] = v_
    ed = np.unique(np.sort(np.concatenate([zq[:, [0, 1]], zq[:, [1, 2]], zq[:, [2, 3]], zq[:, [3, 0]]]), axis=1), axis=0); e0, e1 = np.r_[ed[:, 0], ed[:, 1]], np.r_[ed[:, 1], ed[:, 0]]; dg_ = np.maximum(np.bincount(e0, minlength=len(co)), 1)
    for _ in range(60): dmg = .4*dmg+.6*np.bincount(e0, weights=dmg[e1], minlength=len(co))/dg_
    # what the painter never showed gets his flesh colours too (not the brown of the contour); shades are lifted, the two finger tips are clean
    smooth = lambda x, n: [x := .4*x+.6*np.bincount(e0, weights=x[e1], minlength=len(co))/dg_ for _ in range(n)][-1]
    flesh = np.array([.520, .362, .240] if who == "adam" else [.610, .458, .328]); hid = 1-smooth(z["vis"].astype(float), 14); hid = np.clip((hid-.25)/.6, 0, 1); tip = np.zeros(len(co)); tip[np.unique(zq[np.isin(z["fs"], (78, 79))])] = 1; tip[np.unique(zq[z["fs"] == 77])] = .7; tip = smooth(tip, 25)
    c = c.astype(float); lm = c@[.3, .55, .15]; c = c*(np.maximum(lm, .24)/np.maximum(lm, .02))[:, None]**.55*[1., 1., 1.18]; lm = c@[.3, .55, .15]; c = c*.42+(lm[:, None]*(flesh/(flesh@[.3, .55, .15])))*.58; lm = c@[.3, .55, .15]; k_ = np.clip(np.maximum(hid*.86, tip*.62), 0, 1)[:, None]; tone = np.clip(lm/(flesh@[.3, .55, .15]), .70, 1.25)[:, None]**.5; c = c*(1-k_)+flesh*tone*k_
    jd, jw = np.full(len(co), 20.), np.zeros(len(co)); fq = z["fs"]; fn = np.cross(rest[zq[:, 2]]-rest[zq[:, 0]], rest[zq[:, 3]]-rest[zq[:, 1]]); vn = np.zeros((len(co), 3)); [np.add.at(vn, zq[:, i_], fn) for i_ in range(4)]; vn /= np.linalg.norm(vn, axis=1)[:, None]+1e-9; vs = lambda k_: np.unique(zq[fq == k_])
    for b0 in (64, 68, 72, 76, 80):
        nn_ = vn[vs(b0+3)].mean(0); nn_ /= np.linalg.norm(nn_)
        for s_ in (b0, b0+1):
            A_, B_ = vs(s_), vs(s_+1); ring = np.intersect1d(A_, B_); rc = rest[ring].mean(0); ax_ = rest[B_].mean(0)-rest[A_].mean(0); ax_ /= np.linalg.norm(ax_); al_ = np.union1d(A_, B_); d_ = (rest[al_]-rc)@ax_; near = np.abs(d_) < np.abs(jd[al_]); al_, d_ = al_[near], d_[near]; jd[al_] = d_; jw[al_] = np.exp(-(d_/2.9)**2)*np.clip(vn[al_]@nn_*1.5+.35, .12, 1)
    off = np.array([0, 0, 0]) if who == "adam" else np.array([517., 233., 91.]); return co[u], q, dict(rest=rest[u]+off, col=c[u], amp=amp, dmg=dmg[u], nail=nails[u], jd=jd[u], jw=jw[u])

def core_mesh(who, cut0=26., grow=1., seed=0):
    """the masonry behind the plaster, bare at the broken end: courses of rough blocks that stick out unevenly, and the thick lime edge of the shell. world units"""
    z = np.load(os.path.join(DATA, "hand_%s.npz" % who)); co, rest = z["co"].astype(float), z["rest"].astype(float); E_, W_ = np.array([294.2, 0., 1090.5]), np.array([375.9, -63.5, 881.6]); ax = (W_-E_)/np.linalg.norm(W_-E_); t = (rest-E_)@ax
    arm = np.isin(np.arange(len(co)), np.unique(z["q"][np.isin(z["fs"], (12, 21))])); k = arm & (t > cut0-6) & (t < cut0+45); a, b = rest[k], co[k]; ma, mb = a.mean(0), b.mean(0); M_, *_r = np.linalg.lstsq(a-ma, b-mb, rcond=None); tow = lambda p: (np.asarray(p)-ma)@M_+mb       # rest -> world, affine near the break
    s_ = np.cross(ax, [0, 1., 0]); s_ /= np.linalg.norm(s_); u_ = np.cross(s_, ax); sec = arm & (np.abs(t-cut0-8) < 5); p2 = np.stack([(rest[sec]-E_)@s_, (rest[sec]-E_)@u_], 1); c2 = p2.mean(0); an = np.arctan2(p2[:, 1]-c2[1], p2[:, 0]-c2[0]); rd = np.linalg.norm(p2-c2, axis=1); ga = np.linspace(-np.pi, np.pi, 73); gr_ = np.array([np.median(rd[np.abs(np.angle(np.exp(1j*(an-q)))) < .12]) for q in ga])
    rad = lambda x, y: np.interp(np.arctan2(y, x), ga, gr_); g = np.random.default_rng((3 if who == "adam" else 8)+seed); V, F, C = [], [], []; bh, bw = 5.6, 11.
    pal = np.array([(.40, .22, .13), (.33, .16, .09), (.50, .42, .32), (.43, .36, .28), (.46, .27, .16), (.56, .48, .38)])
    for r_ in range(-9, 10):
        for c_ in range(-6, 7):
            y = r_*bh; x = (c_+(r_ % 2)*.5)*bw; fr = np.hypot(x, y)/max(rad(x, y), 1)
            if fr > .93: continue
            out_ = (g.exponential(9.)*(1.05-fr)+g.uniform(-4, 5)-7*fr**3)*grow; hx, hy = bw*.5*g.uniform(.86, .97), bh*.5*g.uniform(.84, .96); hx = min(hx, max(2., rad(x, y)*.97-abs(x))) if fr > .7 else hx; n0 = len(V)
            for tt in (cut0-out_, cut0-out_+4, cut0+26):
                for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1)): e = .82 if tt == cut0-out_ else 1.; V.append(E_+ax*(tt+g.normal(0, .5))+s_*(c2[0]+x+sx*hx*e*g.uniform(.94, 1.04))+u_*(c2[1]+y+sy*hy*e*g.uniform(.94, 1.04)))
            F += [(n0, n0+3, n0+2, n0+1)]+[(n0+4*l+j, n0+4*l+(j+1) % 4, n0+4*l+4+(j+1) % 4, n0+4*l+4+j) for l in (0, 1) for j in range(4)]; C += [pal[g.choice(6, p=[.3, .22, .12, .1, .2, .06])]*g.uniform(.75, 1.25)]*12
    # rubble mortar bed between the blocks
    n0 = len(V); gx = np.linspace(-1, 1, 27)
    for i in gx:
        for j in gx: q = np.array([i, j]); L_ = np.hypot(i, j); sq = max(abs(i), abs(j)); d2 = q/(L_+1e-9)*sq; R_ = rad(d2[0], d2[1])*.96; V.append(E_+ax*(cut0+2+g.normal(0, .9)+3*sq**4)+s_*(c2[0]+d2[0]*R_)+u_*(c2[1]+d2[1]*R_)); C.append(np.array([.42, .36, .28])*g.uniform(.8, 1.1))
    F += [(n0+i*27+j, n0+i*27+j+1, n0+(i+1)*27+j+1, n0+(i+1)*27+j) for i in range(26) for j in range(26)]
    return tow(np.array(V)), np.array(F), np.array(C), np.array(V), tow(np.array([E_+ax*cut0+s_*c2[0]+u_*c2[1]]))[0]
def stone_mat(name="masonry", use_state=True):
    m, nt = mat(name); P = attr(nt, "rest", 1); c = attr(nt, "cr", 1); n = noise(nt, P, .55, 6., .66); n2 = noise(nt, P, 2.6, 3., .6); c = vm(nt, "SCALE", c, .50+n*.95); c = mixc(nt, n2.step(.52, .72)*.45, c, (.60, .52, .42)); c = mixc(nt, noise(nt, P, .20, 3.).step(.56, .70)*n2*.8, c, (.05, .07, .02))
    b = node(nt, "ShaderNodeBsdfPrincipled", {"Base Color": state(nt, c)[0] if use_state else c, "Roughness": .9, "Specular IOR Level": .2, "Normal": bump(nt, n*1.4+n2*.35, 1., 1.6)}); finish(nt, b); return m
def hands(level=2):
    R = {}; m = fresco_mat(); ms = stone_mat()
    for who in ("adam", "god"):
        V, F, A = arm_mesh(who); me = mesh_np(who, V, F, [m], attrs=A); o = obj(who, me, "hands"); R[who] = o
        # normals must look outwards
        me.calc_loop_triangles(); n = np.empty(len(me.polygons)*3); me.polygons.foreach_get("normal", n); c = np.empty(len(me.polygons)*3); me.polygons.foreach_get("center", c);
        s_ = o.modifiers.new("sub", "SUBSURF"); s_.levels = s_.render_levels = level; s_.boundary_smooth = "PRESERVE_CORNERS"
        d = o.modifiers.new("disp", "NODES"); d.node_group = displace_group(); bpy.context.view_layer.update(); me = bake(o); me.shade_smooth(); print("HAND", who, len(me.vertices), "points", flush=True)
        if "amp" in me.attributes: me.attributes.remove(me.attributes["amp"])
        if who == "god": o.modifiers.new("twist", "NODES").node_group = twist_group()
        V, F, C_, Rs, _b = core_mesh(who); k = obj(who+"_core", mesh_np(who+"_core", V, F, [ms], False, {"cr": C_, "rest": Rs}), "hands"); k.parent = o
        for f in range(1165, X_OUT+1): o.location = move(f)[0 if who == "adam" else 1]; o.keyframe_insert("location", frame=f)
        set_interp(o, "LINEAR", "location")
        for q in (o, k):                                                           # the explosion swallows them (they stuck out of it like stones), from above they are back
            for f, v in ((1165, False), (1396, False), (1397, True), (1436, True), (1437, False)): q.hide_render = q.hide_viewport = v; q.keyframe_insert("hide_render", frame=f); q.keyframe_insert("hide_viewport", frame=f)
            set_interp(q, "CONSTANT", "hide_render"); set_interp(q, "CONSTANT", "hide_viewport")
    return R
