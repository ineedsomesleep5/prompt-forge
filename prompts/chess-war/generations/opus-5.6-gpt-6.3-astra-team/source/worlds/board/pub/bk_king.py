"""world king: 17.Rd8 mate, the fall, the flip, the rebirth. frames 1471-1800 (1471-1500 = plates)"""
from bk_scene import *
import bk_fx as fx, bk_board
F0, F1 = 1468, 1802; FR = np.arange(F0, F1+1)
GO, SLAM, LIGHTS, CRACK, FALL, HIT, BURST = 1536, 1566, 1573, 1596, 1618, 1676, 1684
FINAL = game.POS[-1]; BEFORE = game.POS[-2]; D1, D8, E8 = sq("d1"), sq("d8"), sq("e8"); FDIR = np.array([-.55, -.835, 0]); FDIR /= np.linalg.norm(FDIR); TIP = E8+FDIR*S*.8
CRACKS = (1598, 1606, 1613, 1621, 1628, 1634, 1640, 1645, 1650, 1655, 1660, 1665, 1670)          # each new crack: light flickers up his body
def pulse(f): return sum(math.exp(-.30*(f-c)) for c in CRACKS if f >= c and f-c < 20)
def rook_y(f): t = np.clip((f-GO)/(SLAM-GO), 0, 1); return D1[1]+70*t**2.15
def fall(f):
    """angle of the falling king: he hangs, he leans, he drops, he bounces once"""
    t = np.clip((f-FALL)/(HIT-FALL), 0, 1); a = math.radians(83.5)*(.27*t**1.7+.73*t**4.3); u = f-HIT; return a
def flip_t(p): return BURST+2+(35.-p[1])/10*4.3+abs(p[0])*.02            # a straight front, rank by rank, from the king's side to ours
def wake_t(p): return 1762+(35.-p[1])/70*22+abs(p[0])*.03          # the lands wake up in a wave, from the back rank to ours
def wake_z(u):
    """height of a land while the wave runs under it: up, down, still (still again before the loop closes)"""
    u = np.asarray(u, float); return np.where((u > 0) & (u < 13), 3.0*np.exp(-.10*u)*np.sin(u*2*pi/15)*(1-sm(8, 13, u)), 0.)
def run(T):
    fx.CAM = T["cam"]; s = T["s"]; pm = T["pieces"]; g = np.random.default_rng(3); burn = {k: v for k, v in T["lands"].items() if "burn" in k}; old = {}; new = T["slabs"]; D = 17.
    # ---- the flip: burned slab turns 0 -> 90 degrees, the new land -90 -> 0
    for n, o in new.items():
        p = sq(n); lt = game.light(n); v = "f" if n in FLAT or n[0] == "d" else "p"; nm = "BD_burn_%s_%s_%d" % ("light" if lt else "dark", v, 53 if v == "f" else 51+int(g.integers(2))); b = obj("BD_burn_"+n, burn[nm], "BD_burned", p); r4 = int(g.integers(4))*pi/2; old[n] = b; b["turn"] = r4
        t0 = flip_t(p); axis = Vector((1, 0, 0)); sg = 1; c = Vector((0, 0, -2.5)); fr = FR[FR >= t0-2]; fr = np.concatenate([[F0], fr]); tw = wake_t(p); La, Ra, Lb, Rb = [], [], [], []; pa, pb = Euler((0, 0, b["turn"])), Euler((0, 0, o["turn"]))
        for f in fr:
            k = np.clip((f-t0)/D, 0, 1); a = pi*float(k*k*(3-2*k))*sg; h = 7.5*sin(pi*float(k))**1.0; ra = u_ = f-t0-D; h += -.9*math.exp(-ra*.16)*sin(ra*.5) if ra > 0 else 0
            sh = ring(f-HIT, np.hypot(*(p-TIP)[:2]), 1.6) if f < t0 else 0; Q = Matrix.Rotation(a, 3, axis); q = Vector(p)+Vector((0, 0, h+float(sh)))+c-Q@c; La.append(q); pa = (Q@Matrix.Rotation(b["turn"], 3, "Z")).to_euler("XYZ", pa); Ra.append(tuple(pa)); Q2 = Matrix.Rotation(a-pi*sg, 3, axis); Lb.append(Vector(p)+Vector((0, 0, h+float(wake_z(f-tw))))+c-Q2@c); pb = (Q2@Matrix.Rotation(o["turn"], 3, "Z")).to_euler("XYZ", pb); Rb.append(tuple(pb))
        key(b, "location", fr, La); key(b, "rotation_euler", fr, Ra); key(o, "location", fr, Lb)
        Rb = np.array(Rb); Rb += np.round((np.array([0, 0, o["turn"]])-Rb[-1])/(2*pi))*2*pi; key(o, "rotation_euler", fr, Rb); mid = int(round(t0+D/2)); hide(b, [(F0, mid)], F0, F1); hide(o, [(mid+1, F1)], F0, F1)
    # ---- the last fourteen pieces
    P = {}
    for n, (pc, home) in BEFORE.items():
        t = TY[pc[1]]; k = "d8" if n == "d1" else n; near = pc in ("bK", "wR"); o = obj("KG_%s_%s" % (pc, k), pm["PC_%s_%s_%d" % (pc[0], t, 0 if near or k in ("e6", "g5", "e4", "e5", "b8") else 1)], "KG_pieces", sq(n), S); o.rotation_euler = (0, 0, face(pc)); P[k] = o; tb = flip_t(sq(k)); o["end"] = tb
        if k not in ("d8", "e8"):
            z = np.array([.9*max(ring(f-SLAM, np.hypot(*(sq(n)-D8)[:2]), 1.), 0)+1.2*max(ring(f-HIT, np.hypot(*(sq(n)-TIP)[:2]), 1.6), 0) for f in FR]); key(o, "location", FR, np.stack([0*z+sq(n)[0], 0*z+sq(n)[1], z], -1)); hide(o, [(F0, int(tb))], F0, F1)
            if pc[0] == "b": d_ = np.hypot(*(sq(n)-E8)[:2]); prop(o, "army_glow", [F0, CRACK-4+d_*.35, CRACK+14+d_*.35, HIT, HIT+3, tb], [0, 0, -.50, -.50, .5, 1.2])
    r = P["d8"]; y = np.array([rook_y(f) for f in FR]); v = np.gradient(y); jit = np.clip(v/4, 0, 1); lean = np.array([-.10*np.clip(v[i]/4, 0, 1)+(.16*math.exp(-(f-SLAM)*.16)*cos((f-SLAM)*.7) if f >= SLAM else 0) for i, f in enumerate(FR)]); key(r, "location", FR, np.stack([D1[0]+jit*.10*np.sin(FR*2.3), y, jit*.16*np.abs(np.sin(FR*1.9))], -1)); key(r, "rotation_euler", FR, np.stack([lean, jit*.02*np.sin(FR*1.7), 0*y], -1)); hide(r, [(F0, int(flip_t(D8)))], F0, F1); prop(r, "army_glow", [F0, GO-6, GO+8, SLAM-1, SLAM+1, SLAM+16, FALL, FALL+30, BURST], [.12, .15, .75, .9, 2.4, .8, .7, .35, .5])
    king(T, P["e8"]); wound(T, P["e8"], pm); embers(T); trench(T, pm); rebirth(T, pm); reborn(T, pm); beams(T); front(T); moon(T); light(T); bk_board.cut_e5(T); import bk_soft; bk_soft.finale(T, lambda n: (int(flip_t(sq(n))+D)+4, F1), GO, SLAM, FALL, HIT, BURST, TIP, FDIR, flip_t); bk_board.eruption(T, -1800, lambda n: (int(wake_t(sq(n))), F1), wake_t); bk_board.bang(T, -1800); bk_board.birds(T, -1800, (1763, F1)); wake(T); camera(T)
def king(T, k):
    ax = Vector((0, 0, 1)).cross(Vector(FDIR)); R = army.RADIUS["king"]*S; piv = Vector(E8+FDIR*R); L_, Q = [], []; prev = Euler((0, 0, pi))
    for f in FR:
        a = fall(f); M = Matrix.Rotation(a, 3, ax); L_.append(piv+M@(Vector(E8)-piv)); prev = (M@Matrix.Rotation(pi, 3, "Z")).to_euler("XYZ", prev); Q.append(tuple(prev))
    key(k, "location", FR, L_); key(k, "rotation_euler", FR, Q); prop(k, "army_crack", [F0, CRACK, CRACK+28, HIT], [0, 0, 1, 1]); prop(k, "army_glow", FR, [float(np.interp(f, [F0, CRACK, CRACK+26, FALL+30, HIT, HIT+2, BURST], [.0, .0, .35, .55, .9, 1.9, 2.6]))+.30*pulse(f) for f in FR]); hide(k, [(F0, BURST)], F0, F1); T["king_end"] = (L_[HIT-F0], Euler(Q[HIT-F0]).to_quaternion())
def wound(T, k, pm):
    """the break at his foot: molten rock under him, embers that pour out, chips that fall from the climbing crack"""
    g = np.random.default_rng(17); c = coll("KG_fx"); R = army.RADIUS["king"]*S; me = bk_board.clod("e8", "b"); o = obj("KG_sole", me, "KG_fx"); o.parent = k; o.scale = (1.20/S, 1.20/S, .34/S); hide(o, [(FALL, BURST)], F0, F1)
    X, Y, R_, _ = L.field(); q = L.P3(X, Y); d = R_+.5*L.fbm(q*1.1, 4, 3); keep = d < 4.6; idx = np.cumsum(keep.ravel())-1; F_ = L.grid(L.G_N); F_ = F_[keep.ravel()[F_].all(1)]; Z = .10+.10*L.fbm(q*2.2, 4, 5)-.45*L.sm(3.9, 4.6, d); A = L.Acc(); A.add(L.P3(X, Y, Z).reshape(-1, 3)[keep.ravel()], idx[F_], "land", (.022, .018, .017), (.9*L.sm(4.1, 2.4, d+.8*L.fbm(q*1.7, 4, 9))).ravel()[keep.ravel()]); o = obj("KG_print", A.mesh("KG_print"), "KG_fx", E8); hide(o, [(FALL-6, BURST+2)], F0, F1)
    n = 1500; sp = fx.rocks("KG_spark", fx.emit("KG_sparkm", (1., .17, .007), 2.1), 2, 9, 1); a = g.uniform(0, 2*pi, n); r = R*g.uniform(.55, 1., n)**.5; p = np.stack([r*np.cos(a), r*np.sin(a), 0*a+.25], -1); heel = -(p@FDIR); ok = heel > g.uniform(-.8, 2.6, n); p, heel = p[ok], heel[ok]; n = len(p); u = g.random(n)**.62; t0 = FALL+2+u*(HIT-FALL+3); s_ = .35+.9*u
    v = np.stack([-FDIR[0]*g.uniform(.0, .22, n)+g.normal(0, .05, n), -FDIR[1]*g.uniform(.0, .22, n)+g.normal(0, .05, n), g.uniform(.07, .42, n)], -1)*s_[:, None]; fx.burst("KG_embers", c, sp, p+E8, v, t0, g.uniform(.022, .075, n), floor=.05, grav=.004, drag=.012, life=g.uniform(16, 52, n), seed=11, near=3.)
    vv = pm["PC_b_king_1"].vertices; co = np.empty(len(vv)*3, np.float32); vv.foreach_get("co", co); co = co.reshape(-1, 3)*S; m = 420; co = co[g.integers(0, len(co), m)]; rr = np.hypot(co[:, 0], co[:, 1])+1e-6; co[:, 0], co[:, 1] = -co[:, 0], -co[:, 1]; t0 = np.maximum(np.array(CRACKS)[g.integers(0, len(CRACKS), m)]+g.uniform(0, 5, m), CRACK+co[:, 2]/18*24); ax = Vector((0, 0, 1)).cross(Vector(FDIR)); piv = E8+FDIR*R
    P = np.array([np.array(Matrix.Rotation(fall(t), 3, ax))@(E8+q_-piv)+piv for q_, t in zip(co, t0)]); v = np.stack([co[:, 0]/rr*.035, co[:, 1]/rr*.035, g.uniform(-.02, .06, m)], -1)+g.normal(0, .012, (m, 3)); ok = t0 < HIT; fx.burst("KG_chips", c, fx.rocks("KG_chip", army.obsidian_inside(1), 5, 31, 1), P[ok], v[ok], t0[ok], g.uniform(.03, .17, ok.sum())**1.0, floor=.05, grav=.020, seed=12, life=BURST+3-t0[ok], near=3.)
    l = bpy.data.lights.new("KG_woundlight", "POINT"); l.color = (1., .30, .05); l.shadow_soft_size = .8; o = bpy.data.objects.new("KG_woundlight", l); c.objects.link(o); o.location = E8-FDIR*2.6+[0, 0, .9]
    for f in range(CRACK-2, BURST+5): l.energy = float(np.interp(f, [CRACK, FALL, FALL+26, HIT-8, HIT, BURST+4], [0, 250, 1100, 5200, 5200, 0]))*(1+.9*pulse(f)); l.keyframe_insert("energy", frame=f)
def embers(T):
    """sparks that climb out of the burned lands all over the board, and big ones that rise from the fire deep under the clouds towards the lens"""
    for nm, n, R_, z0, H_, sp_, s_, big in (("KG_rise", 2600, 46, .2, (14, 44), (.10, .30), (.016, .050), 1.), ("KG_deep", 1500, 92, -26., (60, 135), (.35, .95), (.05, .13), .8)):
        g = np.random.default_rng(23); p = np.stack([g.uniform(-R_, R_, n), g.uniform(-R_, R_, n), 0*g.random(n)], -1)
        if nm == "KG_deep": ok = np.maximum(np.abs(p[:, 0]), np.abs(p[:, 1])) > 44; p = p[ok]; n = len(p)
        me = fx.pcloud(nm, p, ph=g.random(n), sp=g.uniform(*sp_, n), H=g.uniform(*H_, n), s=g.uniform(*s_, n)*(1+big*(g.random(n) < .06)), a=g.uniform(0, 2*pi, n), ix=g.integers(0, 2, n).astype(np.int32)); o = bpy.data.objects.new(nm, me); coll("KG_fx").objects.link(o)
        t, i, u = fx.tree("GN_"+nm); f = fx.frame(t); H = fx.at(t, "H"); q = (fx.at(t, "ph")+(f-1400.)*fx.at(t, "sp")/H)._m("FRACT"); an = fx.at(t, "a"); x, y, _ = fx.xyz(t, fx.E(t, fx.node(t, "GeometryNodeInputPosition").outputs[0])); w = f*.035+an
        sc = fx.at(t, "s")*(q*12.).min(1.)*((1.-q)*3.).min(1.)*((BURST+26.-f)/14.).max(0.).min(1.); ps = fx.vec(t, x+(w+q*5.).sin()*1.3+q*q*4., y+(w*1.3).cos()*1.1, q*H+z0); sc = sc*fx.lens(t, ps, 3., 8.); geo = fx.setpos(t, i.outputs[0], ps); geo = fx.instance(t, geo, fx.variants(nm+"_v", fx.rocks("KG_spk", fx.emit("KG_sparkm", (1., .17, .007), 2.1), 2, 9, 1)), fx.at(t, "ix", "INT"), fx.axis_angle(t, (.3, .5, .8), an+f*.1), fx.vec(t, sc, sc, sc), sc.gt(0.)); t.links.new(geo, u.inputs[0]); o.modifiers.new("gn", "NODES").node_group = t
def moon(T):
    """the finale's night is a total eclipse: black disc, cold corona. When the king hits the board the first bead of sun breaks out"""
    m, n = army._begin("KG_eclipse")
    if n:
        P = n("ShaderNodeTexCoord", out=3); r_ = n.v("LENGTH", P).node.outputs[1]; u = n.v("NORMALIZE", P); val = lambda nm, v: (lambda k: (setattr(k, "name", nm), setattr(k.outputs[0], "default_value", v), k.outputs[0])[2])(m.node_tree.nodes.new("ShaderNodeValue")); day = val("BD_DAY", 0.); fl = val("KG_FLASH", 0.)
        st = n.add(n.mul(n.mr(n.noise(u, 2.1, 3., .55), .34, .68), .9), n.mul(n.mr(n.noise(n.v("ADD", u, n.sc(P, .05)), 9., 4., .6), .35, .7), .45)); e = n.m("MAXIMUM", n.sub(r_, 1.), 0.); fall_ = n.m("POWER", n.m("DIVIDE", 1., n.mx(r_, .5)), 3.6); edge = n.mr(r_, 4.6, 2.2); cor = n.mul(n.add(n.mul(fall_, n.add(st, .16), 1.05), n.mul(n.m("EXPONENT", n.mul(e, -26.)), 2.6)), edge, n.mr(r_, .994, 1.004))
        sh = val("KG_SHIFT", 0.); occ = n.v("DISTANCE", P, n.sc((.60, -.80, 0.), sh)).node.outputs[1]; black = n.mr(occ, 1.002, .996); sun = n.mul(n.mr(r_, 1.0, .985), n.sub(1., black))          # the disc slides off: first a bead, then a crescent
        bead = n.v("DISTANCE", P, (-.60, .80, 0.)).node.outputs[1]; be = n.mul(fl, n.sub(1., black), n.add(n.mul(n.m("EXPONENT", n.mul(n.m("POWER", bead, 2.), -420.)), 40.), n.mul(n.m("EXPONENT", n.mul(bead, -3.4)), 2.6), n.mul(n.m("EXPONENT", n.mul(e, -40.)), 1.5)))
        c1 = n.sc((.70, .86, 1.), cor); c2 = n.sc((1., .80, .50), be); c3 = n.sc((1., .86, .62), n.mul(sun, 40.)); col = n.v("ADD", n.v("ADD", c1, c2), c3); dark = n.mix(n.mr(n.noise(P, 1.5, 6., .6), .4, .6), (.004, .006, .012), (.010, .014, .025))
        a_ = n("ShaderNodeAddShader", n("ShaderNodeBsdfTransparent"), n("ShaderNodeEmission", Color=col, Strength=n.sub(1., day))); b_ = n("ShaderNodeMixShader", day, n("ShaderNodeEmission", Color=dark, Strength=1.), n("ShaderNodeBsdfTransparent")); army._end(n, n("ShaderNodeMixShader", black, a_, b_))
    k = m.node_tree.nodes["KG_SHIFT"].outputs[0]
    for f, v in ((HIT, 0.), (HIT+1, .016), (HIT+4, .024), (BURST, .055), (BURST+4, .20), (BURST+20, 1.1)): k.default_value = v; k.keyframe_insert("default_value", frame=f)
    k = m.node_tree.nodes["KG_FLASH"].outputs[0]
    for f, v in ((HIT-1, 0.), (HIT+1, .55), (HIT+4, .35), (BURST, .8), (BURST+3, 1.6), (BURST+20, 2.0)): k.default_value = v; k.keyframe_insert("default_value", frame=f)
    d = 3200.; R = d*math.tan(math.radians(9.6)); a = np.linspace(0, 2*pi, 65)[:-1]; o = obj("KG_eclipse", army.mesh("KG_eclipse", np.stack([np.cos(a)*4.7, np.sin(a)*4.7, 0*a], -1), [np.arange(64)[None]], [m]), "KG_far", np.array(bk_sky.MOON)*d, R); c_ = o.constraints.new("COPY_ROTATION"); c_.target = T["cam"]; hide(o, [(F0, 1770)], F0, F1)          # parallel to the picture plane: always a perfect circle on the screen
    for q in ("visible_diffuse", "visible_transmission", "visible_shadow"): setattr(o, q, False)
def smoke(T):
    """columns of smoke that climb out of the burned squares, puff by puff"""
    m, n = army._begin("KG_smoke")
    if n:                                                                          # soft outline, dense heart, thinner towards the top
        P = n("ShaderNodeNewGeometry", out=None).outputs["Position"]; a = n.noise(P, .55, 6., .62); z = n("ShaderNodeSeparateXYZ", P, out=2); w = n.mul(n.mr(z, 11., 0.), n.mr(a, .42, .66)); f = n("ShaderNodeLayerWeight", Blend=.5, out=1); top = n.mr(z, 52., 14., .30, 1.)
        s_ = n("ShaderNodeBsdfPrincipled", Base_Color=n.ramp(a, (.3, (.060, .060, .072)), (.7, (.15, .15, .175))), Roughness=1., Specular_IOR_Level=0., Normal=n.bump(n.add(L.cauli(n, P, .55), n.mul(a, .3)), .7, .8), Emission_Color=(1., .16, .010, 1), Emission_Strength=n.mul(w, 1.2)); al = n.mul(n.mr(f, .82, .30), n.mr(a, .26, .50), top); army._end(n, n("ShaderNodeMixShader", al, n("ShaderNodeBsdfTransparent"), s_))
    puff = []
    for i in range(4): V, F = L.cumulus(np.random.default_rng(170+i), [(0, 0, 0), (.6, .1, .1), (-.5, .2, 0)], [.8, .6, .55], 180+i, 26, 2, .30); puff.append(army.mesh("KG_puff_%d" % i, V, [F], [m], None, True, None))
    g = np.random.default_rng(5); c = coll("KG_fx")
    for i, (n_, H, w_) in enumerate((("a7", 58, 1.), ("h3", 48, .9), ("a4", 44, .8))):
        k = 80; me = fx.pcloud("KG_col%d" % i, np.zeros((k, 3)), ph=(np.arange(k)+g.uniform(-.4, .4, k))/k, s=g.uniform(.75, 1.25, k)*w_, a=g.uniform(0, 2*pi, k), ix=g.integers(0, 4, k).astype(np.int32), ax=g.normal(size=(k, 3))); o = bpy.data.objects.new("KG_col%d" % i, me); c.objects.link(o); o.location = sq(n_); t, i_, u_ = fx.tree("GN_col%d" % i); f = fx.frame(t); end = flip_t(sq(n_)); dn = ((end+4.-f)/12.).max(0.).min(1.)
        q = (fx.at(t, "ph")+(f-1400.)*(.17/H))._m("FRACT")
        an = fx.at(t, "a"); rad = q*2.6+.5; X = an.cos()*rad*w_+q*q*9.; Y = an.sin()*rad*w_+q*q*5.; sc = fx.at(t, "s")*(q*2.7+.75)*(q*14.).min(1.)*((1.-q)*5.).min(1.)*dn
        geo = fx.setpos(t, i_.outputs[0], fx.vec(t, X, Y, q*H)); geo = fx.instance(t, geo, fx.variants("KG_col%d_v" % i, puff), fx.at(t, "ix", "INT"), fx.axis_angle(t, fx.at(t, "ax", "FLOAT_VECTOR"), an*3.+f*.012), fx.vec(t, sc, sc, sc), dn.gt(0.)); t.links.new(geo, u_.inputs[0]); o.modifiers.new("gn", "NODES").node_group = t
def trench(T, pm):
    g = np.random.default_rng(9); k = 900; yy = np.linspace(-34, 33, k); ft = np.array([GO+(SLAM-GO)*((y+35)/70)**(1/2.15) for y in yy]); sd = np.sign(g.normal(size=k)); p0 = np.stack([D1[0]+sd*g.uniform(1.5, 3.2, k), yy+g.normal(0, .4, k), g.uniform(0, .5, k)], -1); v = np.stack([sd*g.uniform(.03, .17, k), g.uniform(.0, .40, k), g.uniform(.18, .85, k)], -1); c = coll("KG_fx")
    dirt = fx.rocks("KG_rock", L.mat("land"), 6, 3, 3, (.035, .028, .025), .55); hot = fx.rocks("KG_hot", L.mat("land"), 4, 8, 3, (.022, .016, .014), .55, .62); tl = np.array([flip_t(q_+[0, u_[1]*25, 0]) for q_, u_ in zip(p0, v)]); fx.burst("KG_trench", c, dirt+dirt+hot[:1], p0, v, ft, g.uniform(.08, .62, k)**1.3, floor=.1, grav=.030, seed=4, life=tl+3-ft, near=2.)
    n = 260; a = g.uniform(0, 2*pi, n); sp = g.uniform(.15, .8, n); fx.burst("KG_slam", c, hot, np.stack([D8[0]+3.3*np.cos(a), D8[1]+3.3*np.sin(a), 0*a+.3], -1), np.stack([sp*np.cos(a), sp*np.sin(a), g.uniform(.2, .9, n)], -1), SLAM, g.uniform(.05, .3, n), floor=.05, grav=.03, seed=5, life=BURST+6-SLAM)
    n = 500; a = g.uniform(-9, 9, n); q_ = E8+np.outer(g.uniform(.5, 17.5, n), FDIR)+np.outer(g.choice([-1, 1], n)*g.uniform(1.4, 3., n), [-FDIR[1], FDIR[0], 0]); d_ = q_-(E8+np.outer((q_-E8)@FDIR, FDIR)); fx.burst("KG_hitdirt", c, dirt+dirt+hot[:1], q_+[0, 0, .2], d_*g.uniform(.05, .20, (n, 1))+np.stack([0*a, 0*a, g.uniform(.12, .75, n)], -1), HIT, g.uniform(.05, .34, n), floor=.08, grav=.03, seed=15, life=60, near=3.)
    # the scar: raised banks and a molten rut, it grows behind the rook
    nx, ny = 57, 900; X, Y = np.meshgrid(np.linspace(-4.6, 4.6, nx), np.linspace(-35, 36, ny), indexing="ij"); q = L.P3(X, Y); w = 3.0+.35*L.fbm(q*.6, 3, 2); d = np.abs(X)/w; Z = 1.15*np.exp(-((d-1.12)/.20)**2)*(1+.9*L.fbm(q*1.3, 4, 4))+.06-.05*sm(1.2, 1.5, d); Z += .13*L.fbm(q*2.6, 4, 5)*sm(.2, .9, d); hot_ = sm(.95, .55, d+.22*L.fbm(q*.9, 4, 7)); Z = np.where(d > 1.45, -.3, Z)
    A = L.Acc(); A.add(L.P3(X+D1[0], Y, Z).reshape(-1, 3), L.grid(nx, ny), "land", (.022, .018, .017), (hot_*.95).ravel()); me = A.mesh("KG_scar", None); o = fx.bpy.data.objects.new("KG_scar", me); c.objects.link(o); gr, i, u = fx.tree("GN_scar"); f = fx.frame(gr); yr = ((f-GO)/(SLAM-GO)).max(0.).min(1.); yr = yr**2.15*70.-35.
    dl = fx.node(gr, "GeometryNodeDeleteGeometry"); dl.domain = "POINT"; gr.links.new(i.outputs[0], dl.inputs[0]); P = fx.xyz(gr, fx.E(gr, fx.node(gr, "GeometryNodeInputPosition").outputs[0])); fx.put(gr, P[1].gt(yr), dl.inputs[1]); gr.links.new(dl.outputs[0], u.inputs[0]); o.modifiers.new("gn", "NODES").node_group = gr; hide(o, [(GO, BURST+4)], F0, F1)
def tsnap(home):
    """when a piece of the start position is whole again: from the middle outwards, both armies together"""
    x = sq(home); return 1748+abs(x[0])*.36+(35-abs(x[1]))*.5
def family(pm, pc): return [n for n in sorted(pm) if n.startswith("SH_%s_%s_" % (pc[0], TY[pc[1]]))]
def rebirth(T, pm):
    names = sorted(n for n in pm if n.startswith("SH_")); ix = {n: i for i, n in enumerate(names)}; g = np.random.default_rng(8); c = coll("KG_fx"); meshes = [pm[n] for n in names]
    # what is left of the old army breaks and slides off the turning squares; the king bursts where he hits
    P, V, t0, sz, idx = [], [], [], [], []
    for k, (pc, _) in FINAL.items():
        fam = family(pm, pc); H = np.array([list(pm[n]["home"]) for n in fam])*S; m = len(fam)
        if k == "e8":
            loc, quat = T["king_end"]; M = np.array(quat.to_matrix()); W = H@M.T+np.array(loc); d = W-np.array([W[:, 0].mean(), W[:, 1].mean(), 0]); v = d*.050+g.normal(0, .07, (m, 3))+np.stack([0*d[:, 0]+FDIR[0]*.12, 0*d[:, 0]+FDIR[1]*.12, g.uniform(.16, .86, m)], -1); t = np.full(m, BURST)
        else: W = H@np.array(Matrix.Rotation(face(pc), 3, "Z")).T+sq(k); v = np.stack([g.normal(0, .06, m), -.10-g.uniform(0, .16, m), .18+H[:, 2]*.022+g.uniform(0, .12, m)], -1); t = np.full(m, int(flip_t(sq(k))))
        keep = np.ones(m, bool) if k == "e8" else g.random(m) < .5; W, v, t, fam, m = W[keep], v[keep], t[keep], [n for n, q_ in zip(fam, keep) if q_], int(keep.sum()); P.append(W); V.append(v); t0.append(t); sz.append(np.full(m, S)); idx.append(np.array([ix[n] for n in fam]))
    o = fx.burst("KG_break", c, meshes, np.concatenate(P), np.concatenate(V), np.concatenate(t0), np.concatenate(sz), None, grav=.040, drag=.006, life=44, spin=.10, seed=4, idx=np.concatenate(idx)); hide(o, [(BURST, 1772)], F0, F1); prop(o, "army_glow", [F0, BURST, BURST+2, BURST+22], [.2, .2, .0, -.55])
    n = 1500; w = g.uniform(1., 17.5, n); a = g.uniform(0, 2*pi, n); sp = .12+.75*g.random(n)**1.7; p0 = E8+np.outer(w, FDIR)+[0, 0, 2.6]; v = np.stack([sp*np.cos(a), sp*np.sin(a), g.uniform(-.05, .95, n)*sp+.10], -1); fx.burst("KG_burstsparks", c, fx.rocks("KG_spk2", fx.emit("KG_sparkm", (1., .17, .007), 2.1), 2, 9, 1), p0, v, BURST, g.uniform(.02, .085, n), floor=.05, grav=.014, life=g.uniform(14, 44, n), seed=19, near=3.)
    l = bpy.data.lights.new("KG_burstlight", "POINT"); l.color = (1., .36, .08); l.shadow_soft_size = 1.5; o = bpy.data.objects.new("KG_burstlight", l); c.objects.link(o); o.location = TIP+[0, 0, 5.]
    for f, e in ((BURST-1, 0), (BURST, 26000), (BURST+3, 14000), (BURST+9, 4000), (BURST+20, 0)): l.energy = e; l.keyframe_insert("energy", frame=f)
    q = {k: [] for k in ("P2", "O", "M", "tB", "rz", "ix", "lag")}
    for home, pc in game.GAME[0].items():
        fam = family(pm, pc); H = np.array([list(pm[n]["home"]) for n in fam])*S; rz = face(pc); p = sq(home); m = len(fam); W = H@np.array(Matrix.Rotation(rz, 3, "Z")).T+p; side = -1 if pc[0] == "w" else 1; fan = p[0]/35
        O = np.array([p[0]*3.1+30*fan, side*150., 46+26*(1-abs(fan))]); M = np.array([p[0]*1.25, p[1]+side*8, 34.]); order = np.argsort(np.argsort(H[:, 2]+g.normal(0, .5, m)))/m      # feet first
        q["P2"].append(W); q["O"].append(np.tile(O, (m, 1))); q["M"].append(np.tile(M, (m, 1))); q["tB"].append(np.full(m, tsnap(home))-2-(1-order)*15); q["rz"].append(np.full(m, rz)); q["ix"].append(np.array([ix[n] for n in fam])); q["lag"].append(order)
    pts = {k: np.concatenate(v) for k, v in q.items()}; o = streams("KG_streams", c, meshes, pts); hide(o, [(1708, 1782)], F0, F1); print("SHARDS", len(pts["ix"]))
def streams(name, c, meshes, q, dur=34.):
    """every shard flies O -> M -> P2 on a curve and is locked in at tB"""
    k = len(q["ix"]); g = np.random.default_rng(21); ax = g.normal(size=(k, 3)); ax /= np.linalg.norm(ax, axis=1)[:, None]; me = fx.pcloud(name, q["P2"], O=q["O"], M=q["M"], tB=q["tB"], rz=q["rz"], ix=q["ix"].astype(np.int32), ax=ax, sp=g.uniform(3, 9, k)*np.sign(g.normal(size=k)), ph=g.uniform(0, 2*pi, k), rr=g.uniform(1.2, 6.5, k)); o = bpy.data.objects.new(name, me); c.objects.link(o)
    t, i, u = fx.tree("GN_"+name); f = fx.frame(t); a = ((f-fx.at(t, "tB")+dur)/dur).max(0.).min(1.); e = a*a*(a*-2.+3.)*.35+a*a*a*.65; b = 1.-e; P2 = fx.E(t, fx.node(t, "GeometryNodeInputPosition").outputs[0]); V3 = "FLOAT_VECTOR"; add = lambda x, y: fx.vm(t, "ADD", x, y); sc = lambda x, y: fx.vm(t, "SCALE", x, y)
    w = fx.at(t, "ph")+e*7.; r = fx.at(t, "rr")*b*(e*2.2+.55); sw = fx.vec(t, w.cos()*r, w.sin()*r*.5, w.sin()*r); pos = add(add(add(sc(fx.at(t, "O", V3), b*b), sc(fx.at(t, "M", V3), b*e*2.)), sc(P2, e*e)), sw); on = (f-fx.at(t, "tB")+dur).gt(0.)
    home = fx.axis_angle(t, (0, 0, 1), fx.at(t, "rz")); rot = fx.rot_mul(t, home, fx.axis_angle(t, fx.at(t, "ax", V3), fx.at(t, "sp")*b*b)); geo = fx.setpos(t, i.outputs[0], pos); geo = fx.instance(t, geo, fx.variants(name+"_v", meshes), fx.at(t, "ix", "INT"), rot, (S, S, S), on); t.links.new(geo, u.inputs[0]); o.modifiers.new("gn", "NODES").node_group = t; return o
def reborn(T, pm):
    """the 32 whole pieces of the start position, exactly as in frame 1"""
    for n, pc in game.GAME[0].items():
        near = n[0] in "defgh"; o = obj("BD_%s_%s" % (pc, n), pm["PC_%s_%s_%d" % (pc[0], TY[pc[1]], 0 if near else 1)], "BD_pieces", sq(n), S); o.rotation_euler = (0, 0, face(pc)); e = int(math.ceil(tsnap(n))); hide(o, [(e, F1)], F0, F1); tw = wake_t(sq(n)); fw = np.arange(e, F1+1); prop(o, "army_glow", np.concatenate([[F0], fw]), np.concatenate([[1.], np.maximum(np.clip(1-(fw-e)/18., 0, 1), .85*np.clip((fw-tw)/3., 0, 1)*np.clip(1-(fw-tw-3)/12., 0, 1))])); prop(o, "army_crack", [F0, e, e+22], [1., 1., 0])
        if n == "e2":
            q = [np.array(bk_board.pawn_path(f-1800, sq("e2"), sq("e4"), 12, 36, 72, 0)[0])+[0, 0, float(wake_z(f-tw))] for f in FR]; key(o, "location", FR, q)
        else: fz = np.arange(1758, F1+1); z = wake_z(fz-tw); key(o, "location", fz, np.stack([0*z+sq(n)[0], 0*z+sq(n)[1], z], -1))
def wake(T):
    """1762 .. 1798: one wave runs over the board towards the lens: a line of light on the gold borders, water, petals, sand and embers jump, the volcanoes begin"""
    c = coll("KG_fx"); g = np.random.default_rng(77); bk_board.answers(T, [], wake_t); m = army.gold(1); nt = m.node_tree; n = army.N(nt); o_ = next(k for k in nt.nodes if k.type == "OUTPUT_MATERIAL"); src = o_.inputs[0].links[0].from_socket
    y = n("ShaderNodeSeparateXYZ", n("ShaderNodeNewGeometry", out=0), out=1); v = nt.nodes.new("ShaderNodeValue"); w = nt.nodes.new("ShaderNodeValue"); d = n.m("DIVIDE", n.sub(y, v.outputs[0]), 4.2); e = n.mul(n.m("EXPONENT", n.mul(n.mul(d, d), -1.)), w.outputs[0]); n.put(o_.inputs[0], n("ShaderNodeAddShader", src, n("ShaderNodeEmission", Color=(1., .50, .13, 1), Strength=e)))
    fr = np.arange(1757, 1794); yy = 35-(fr-1762-1.)/22*70
    for f, q in zip(fr, yy): v.outputs[0].default_value = float(q); v.outputs[0].keyframe_insert("default_value", frame=int(f))
    for f, k in ((1757, 0.), (1761, 9.), (1786, 9.), (1793, 0.)): w.outputs[0].default_value = k; w.outputs[0].keyframe_insert("default_value", frame=f)
    l = bpy.data.lights.new("KG_wakelight", "AREA"); l.shape = "RECTANGLE"; l.size = 80; l.size_y = 2.5; l.color = (1., .66, .30); a = bpy.data.objects.new("KG_wakelight", l); c.objects.link(a); a.visible_camera = False; key(a, "location", fr, np.stack([0*yy, yy+2, 0*yy+11], -1))
    for f, k in ((1757, 0), (1762, 15000), (1784, 15000), (1793, 0)): l.energy = k; l.keyframe_insert("energy", frame=f)
    import bk_soft; bk_soft.wake(T, wake_t)
def beams(T):
    c = coll("KG_fx"); m, n = army._begin("KG_beam")
    if n: P = n("ShaderNodeTexCoord", out=0); x = n("ShaderNodeSeparateXYZ", P, out=0); f = n("ShaderNodeLayerWeight", Blend=.5, out=1); army._end(n, n("ShaderNodeEmission", Color=(1., .125, .004, 1), Strength=1.25))
    def bar(name, a, b, t0, w=.16, z=1.5):
        a, b = np.array(a)+[0, 0, z], np.array(b)+[0, 0, z]; d = b-a; l = np.linalg.norm(d); v, f, _ = L.tube([(0, 0, 0), (0, 0, 1)], 1., 10); me = army.mesh(name, v, [f], [m]); o = obj(name, me, "KG_fx", a); o.rotation_euler = Vector(d).to_track_quat("Z", "Y").to_euler(); fr = np.arange(t0-1, t0+9); k = np.clip((fr-t0)/6, 0, 1); key(o, "scale", np.concatenate([fr, [CRACK+4, CRACK+26]]), np.concatenate([np.stack([0*k+w, 0*k+w, np.maximum(l*k, 1e-3)], -1), [(w, w, l), (0.001, 0.001, l)]])); hide(o, [(t0, CRACK+26)], F0, F1); return o
    bar("KG_beam_rank", D8+[3.2, 0, 0], sq("h8")+[4.8, 0, 0], LIGHTS, .11, 3.2); bar("KG_beam_diag", sq("g5"), D8, LIGHTS+7, .11, 3.2)
    for i, n_ in enumerate(("d7", "e7")):                                       # the free squares beside him: barred
        p = sq(n_)
        for j, (a, b) in enumerate((((-4.7, -4.7, 0), (-4.7, 4.7, 0)), ((4.7, 4.7, 0), (4.7, -4.7, 0)))): bar("KG_bar_%d_%d" % (i, j), p+list(a), p+list(b), LIGHTS+14+i*4, .075, .75)
        for j, (a, b) in enumerate((((-4.7, -4.7, 0), (4.7, -4.7, 0)), ((-4.7, 4.7, 0), (4.7, 4.7, 0)))): bar("KG_barx_%d_%d" % (i, j), p+list(a), p+list(b), LIGHTS+12+i*4, .075, .75)
def front(T):
    """the line of light that turns the ranks over"""
    m, n = army._begin("KG_front")
    if n: army._end(n, n("ShaderNodeEmission", Color=(1., .50, .10, 1), Strength=4.))
    v, f, _ = L.tube([(-41, 0, 0), (41, 0, 0)], 1., 8); v = np.array([(x, 0, 0) for x in (-41,)*8+(41,)*8])+np.stack([0*np.arange(16.), np.cos(np.arange(16)*pi/4)*.12, np.sin(np.arange(16)*pi/4)*.12], -1); o = obj("KG_front", army.mesh("KG_front", v, [f], [m]), "KG_fx"); fr = np.arange(BURST, BURST+46); y = 40-(fr-BURST-2)/4.3*10; key(o, "location", fr, np.stack([0*y, y, 0*y+.9], -1)); hide(o, [(BURST+1, BURST+37)], F0, F1)
    l = bpy.data.lights.new("KG_frontlight", "AREA"); l.shape = "RECTANGLE"; l.size = 80; l.size_y = 3; l.color = (1., .62, .26); a = bpy.data.objects.new("KG_frontlight", l); coll("KG_fx").objects.link(a); a.visible_camera = False; key(a, "location", fr, np.stack([0*y, y+4, 0*y+13], -1))
    for q, e in ((BURST, 0), (BURST+5, 26000), (BURST+34, 26000), (BURST+44, 0)): l.energy = e; l.keyframe_insert("energy", frame=q)
def light(T):
    s = T["s"]; k = T["sky"]; dn = [(F0, 0.), (BURST+3, 0.), (BURST+34, .62), (1775, 1.), (F1, 1.)]
    for nd in [g_.nodes["BD_DAY"] for g_ in bpy.data.node_groups if "BD_DAY" in g_.nodes]+[m.node_tree.nodes["BD_DAY"] for m in bpy.data.materials if m.node_tree and "BD_DAY" in m.node_tree.nodes]:
        for f, v in dn: nd.outputs[0].default_value = v; nd.outputs[0].keyframe_insert("default_value", frame=f)
    e = k["sun"].data.energy
    for f, v in ((F0, 0.), (BURST+5, 0.), (BURST+42, .6), (1775, 1.), (F1, 1.)): k["sun"].data.energy = e*v; k["sun"].data.keyframe_insert("energy", frame=f)
    def lamp(name, ang, d, keys, on):
        l = bpy.data.lights.new(name, "SUN"); l.angle = math.radians(ang); l.color = (.55, .70, 1.); o = bpy.data.objects.new(name, l); s.collection.objects.link(o); o.rotation_euler = Vector(d).to_track_quat("Z", "Y").to_euler(); w = bpy.data.collections.new(name+"_on")
        for q in on: w.children.link(coll(q))
        o.light_linking.receiver_collection = w          # no blocker collection: it costs an extra pass
        for f, v in keys: l.energy = v; l.keyframe_insert("energy", frame=f)
    white = bpy.data.collections.new("KG_white"); [white.objects.link(q) for q in coll("KG_pieces").objects if q.name[3] == "w"]; bright = ((F0, 4.2), (1512, 4.6), (1545, 5.0), (HIT-1, 5.0), (HIT+1, 8.5), (HIT+5, 6.5), (BURST, 7.5), (BURST+3, 11.), (BURST+36, 0.)); mv = Vector(bk_sky.MOON)+Vector((0, 0, .10))
    lamp("KG_moon", 1.2, mv, bright, ("BD_slabs", "BD_burned", "KG_pieces", "BD_pieces", "KG_fx"));
    ml = bpy.data.objects["KG_moon"].data
    for f, v in ((F0, (.55, .70, 1.)), (HIT-1, (.55, .70, 1.)), (HIT+3, (.80, .80, .86)), (BURST+2, (1., .80, .56)), (BURST+20, (1., .74, .46))): ml.color = v; ml.keyframe_insert("color", frame=f)          # the light that sweeps over the board comes from the broken edge of the eclipse
    lamp("KG_key", 3., (-.80, -.42, .55), ((F0, 1.6), (GO-10, 3.4), (CRACK, 3.2), (FALL, 1.8), (HIT, 1.6), (BURST+36, 0.)), ()); bpy.data.objects["KG_key"].light_linking.receiver_collection = white      # the hero of the mate: white marble in moonlight
    lamp("KG_fill", 40., (-.35, -.80, .60), ((F0, .8), (CRACK, .8), (FALL+20, 1.3), (BURST, 1.3), (BURST+36, 0.)), ("BD_burned", "KG_pieces", "KG_fx"))
CAM = [(1465, (3, -26, 188), (0, -4, 0), 24, 0), (1485, (2.5, -26, 146), (0, -4, 0), 24, 0), (1501, (1.0, -28, 104), (0, -4, 0), 24, 0), (1516, (-3, -44, 54), (0, -2, 0), 24, 0), (1529, (-4.4, -60, 16), (-3.5, 8, 4), 24, 0), (1540, (-4.2, -57, 8.5), (-3.5, 25, 5), 24, 0), (1552, (-4.6, -42, 7.0), (-2.5, 32, 6), 24, 0),
    (1566, (-6.5, -2, 7.0), (0, 35, 6.0), 24, 0), (1582, (-7, 3, 18), (4, 27, 1.5), 24, 0), (1600, (-5.2, 12.2, 8.4), (2.8, 34, 7.0), 24, 0), (1618, (-7.9, 16.0, 5.2), (3.4, 34, 8.4), 24, 0), (1645, (-11.8, 23.4, 3.6), (3.2, 33.2, 8.9), 24, 0), (1662, (-17.2, 22.4, 3.8), (1.2, 29.2, 7.4), 24, 0), (1676, (-23.5, 20.6, 5.4), (-1.6, 25.6, 3.4), 24, 0), (1685, (-26.0, 12.0, 11.5), (-2.6, 23, 1.6), 24, 0),
    (1700, (-14, -34, 32), (-1, 6, 0), 24, 0), (1718, (-4, -68, 48), (0, -2, 0), 24, 0), (1744, (3.7, -88.2, 48.9), (.6, -2, 1.6), 24, 0), (1775, (3.0, -82.3, 44.6), (.55, -2.6, 1.4), 24, 0)]
def camera(T):
    b = bk_board.CAM; keys = CAM+[(1801, *b[0][1:]), (1822, *b[1][1:]), (1840, *b[2][1:])]; gate.bake_camera(T["cam"], gate.path(keys), F0, F1)
