"""world board: 1.e4 e5. frames 1-150"""
from bk_scene import *
import bk_fx as fx
E2, E4, E7, E5 = (sq(x) for x in ("e2", "e4", "e7", "e5")); HIT, HIT2 = 72, 96
GC, GS = np.array([E5[0]+3.45, E5[1]-3.45, 0.]), 2.9               # the gate: front corner of e5
FR = np.arange(-2, 154)
def pawn_path(f, a, b, up0, up1, hit, side=0):
    """(location, tilt) of a pawn that tears loose, flies and slams"""
    d = b-a; lift = ease((f-up0)/(up1-up0), 2.6); hang = 5.6+2.2*sin(pi*np.clip((f-up1)/(hit-9-up1), 0, 1)); go = ease((f-(up1-8))/(hit-4-(up1-8)), 2.1); fall = np.clip((f-(hit-9))/9., 0, 1)**2.7
    q = np.clip((f-up0+14)/14., 0, 1)*np.clip((up1-2-f)/8., 0, 1); shake = q*.075; z = lift*hang*(1-fall); p = a+d*go+np.array([shake*sin(f*2.9), shake*cos(f*2.3), z]); u = max(f-hit, 0); p[2] += .55*abs(sin(min(u, 7)/7*pi))*(0 < u < 7)+.12*abs(sin(min(max(u-7, 0), 5)/5*pi))
    tilt = -.20*sin(2*pi*np.clip((f-(up1-8))/(hit-2-(up1-8)), 0, 1))*(up1-8 < f < hit)+q*.012*sin(f*1.7); return p, tilt*np.sign(d[1])
def shock(f, p):
    """height and slope of the rings at board point p"""
    return ring(f-HIT, np.hypot(*(p-E4)[:2]), 4.2, 2.0, 40.)+ring(f-HIT2, np.hypot(*(p-E5)[:2]), 1.5, 2.4, 30.)
def run(T):
    s = T["s"]; pm = T["pieces"]; objs = {}; e = 1.5; T["objs"] = objs
    for n, o in T["slabs"].items():
        p = sq(n); z = np.array([shock(f, p) for f in FR]); tx = np.array([(shock(f, p+[0, e, 0])-shock(f, p-[0, e, 0]))/(2*e) for f in FR])*.5; ty = -np.array([(shock(f, p+[e, 0, 0])-shock(f, p-[e, 0, 0]))/(2*e) for f in FR])*.5
        for q, h in ((E4, HIT), (E5, HIT2)):
            if np.allclose(p, q): z = z*.3-np.array([.6*sm(0, 2, f-h)*np.exp(-max(f-h, 0)*.10) if f >= h else 0. for f in FR])
        if n == "e5": k = 1-sm(108, 119, FR); z, tx, ty = z*k, tx*k, ty*k                  # perfectly still when the gate opens
        slab_keys(o, n, FR, z, tx, ty)
    for n, pc in game.GAME[0].items():
        near = n[0] in "defgh"; o = obj("BD_%s_%s" % (pc, n), pm["PC_%s_%s_%d" % (pc[0], TY[pc[1]], 0 if near else 1)], "BD_pieces", sq(n), S); objs[n] = o; o.rotation_euler = (0, 0, face(pc)); p = sq(n)
        if n in ("e2", "e7"): continue
        z = np.array([1.2*max(shock(f-1.5, p), 0) for f in FR]); key(o, "location", FR, np.stack([0*z+p[0], 0*z+p[1], z], -1)); w = np.array([shock(f-1, p+[0, 2, 0])-shock(f-1, p-[0, 2, 0]) for f in FR])*.05
        key(o, "rotation_euler", FR, np.stack([w, w*.6, 0*w+face(pc)], -1))
    for n, a, b, u0, u1, h in (("e2", E2, E4, 12, 36, HIT), ("e7", E7, E5, 70, 84, HIT2)):
        q = [pawn_path(f, a, b, u0, u1, h) for f in FR]; key(objs[n], "location", FR, [x[0] for x in q]); key(objs[n], "rotation_euler", FR, [(x[1], 0, face(game.GAME[0][n])) for x in q])
    fx.CAM = T["cam"]; effects(T); eruption(T); bang(T); birds(T); storm_hole(T); import bk_soft; bk_soft.opening(T); flash_cards(T); camera(T)
def clod(pm_name, side):
    """earth and roots that hang under the torn-off foot (piece units * S)"""
    g = np.random.default_rng(5 if side == "w" else 6); A = L.Acc(); n = 46; r = np.linspace(0, 1, n); a = np.linspace(0, 2*pi, 73)[:-1]; R_, A_ = np.meshgrid(r, a, indexing="ij"); q = L.P3(np.cos(A_)*R_*2, np.sin(A_)*R_*2, 0.); rad = 2.95*(1+.10*L.fbm(q*1.5, 3, 2)); h = -(1.55*(1-R_**2.6)*(1+.55*L.fbm(q*1.6, 5, 3))+.22*L.fbm(q*5, 3, 4)*(1-R_**6))
    col = L.lerp((.055, .030, .016), (.17, .10, .055), L.sm(-.4, .5, L.fbm(q*3.4, 4, 5))) if side == "w" else L.lerp((.010, .008, .009), (.035, .028, .028), L.sm(-.4, .5, L.fbm(q*3.4, 4, 5))); A.add(np.stack([np.cos(A_)*R_*rad, np.sin(A_)*R_*rad, h+.04], -1).reshape(-1, 3), L.grid(n, 72, True)[:, ::-1], "land", col.reshape(-1, 3), 0. if side == "w" else (L.sm(.05, .01, np.abs(L.fbm(q*1.6, 4, 7)))*.9).ravel())
    for _ in range(170 if side == "w" else 0):
        a0 = g.uniform(0, 2*pi); rr = 2.7*g.random()**.5; P = [np.array([rr*cos(a0), rr*sin(a0), -.9*(1-(rr/2.95)**2.6)])]; d = np.array([cos(a0)*.5, sin(a0)*.5, -1.])*.2; m = 9; ln = g.uniform(.5, 1.9)
        for _k in range(m-1): d = d*.72+g.normal(0, .075, 3)+[0, 0, -.055]; P.append(P[-1]+d*ln)
        v, f, c = L.tube(P, np.linspace(.075, .008, m)*g.uniform(.35, 1.2), 5, (.24, .155, .085)); A.add(v, f, "land", c)
    return A.mesh("BD_clod_"+side)
def lands_near_gate(p0, v, grav, drag=.02, floor=.1):
    """False for pieces that would come down on the gate"""
    b = np.zeros(len(p0), bool); p = np.asarray(p0, float)
    for t in np.arange(1, 90): d = 1/(1+t*drag); q = p+v*t*d; q[:, 2] -= t*t*grav*.5*d; b |= (np.abs(q[:, 0]-GC[0]) < 2.5) & (np.abs(q[:, 1]-GC[1]) < 2.5) & (q[:, 2] < 2.)
    return ~b
def effects(T):
    g = np.random.default_rng(12); c = coll("BD_fx"); objs = T["objs"]; land = L.mat("land"); fx.CAM = T["cam"]; soil = fx.rocks("BD_soil", land, 7, 3, 3, (.085, .050, .028), 1.25); black = fx.rocks("BD_ash", land, 5, 4, 3, (.02, .016, .016), .55); hot = fx.rocks("BD_hot", land, 4, 8, 3, (.018, .013, .012), .55, .62); spark = fx.rocks("BD_spark", fx.emit("BD_sparkm", (1., .30, .03), 5.), 2, 9, 1)
    # e2: roots and earth under the foot, a dark crater, clods that rain down while it rises and flies
    o = obj("BD_clod", clod("e2", "w"), "BD_fx"); o.parent = objs["e2"]; o.scale = (1/S,)*3; hide(o, [(-2, HIT-1)], -2, 153)
    X, Y, R, E = L.field(); q = L.P3(X, Y); w = R+.35*L.fbm(q*1.3, 4, 3); Z = -.0+np.where(w < 3.15, .06, 0)+.42*np.exp(-((w-3.35)/.28)**2)*(1+.8*L.fbm(q*2.4, 4, 5)); dep = L.sm(3.1, 1.0, w); A = L.Acc(); keep = w < 4.2; idx = np.cumsum(keep.ravel())-1; F_ = L.grid(L.G_N); F_ = F_[keep.ravel()[F_].all(1)]
    A.add(L.P3(X, Y, Z-.35*L.sm(3.6, 4.2, w)).reshape(-1, 3)[keep.ravel()], idx[F_], "land", L.lerp((.13, .078, .042), (.012, .008, .006), dep).reshape(-1, 3)[keep.ravel()]); cr = obj("BD_crater", A.mesh("BD_crater"), "BD_fx", E2); hide(cr, [(16, 153)], -2, 153)
    k = 620; t0 = np.sort(g.uniform(13, 62, k)**1.0); a = g.uniform(0, 2*pi, k); r = 2.7*np.sqrt(g.uniform(.15, 1, k)); base = np.array([pawn_path(t, E2, E4, 12, 36, HIT)[0] for t in t0]); prev = np.array([pawn_path(t-1, E2, E4, 12, 36, HIT)[0] for t in t0]); p0 = base+np.stack([r*np.cos(a), r*np.sin(a), -g.uniform(0, 1.2, k)], -1); v = (base-prev)*.7+np.stack([np.cos(a)*.05, np.sin(a)*.05, 0*a], -1)*g.uniform(0, 1.6, k)[:, None]+g.normal(0, .018, (k, 3))
    ok = lands_near_gate(p0, v, .020); p0, v, t0 = p0[ok], v[ok], t0[ok]; k = len(p0); fx.burst("BD_clods", c, soil, p0, v, t0, .05+.42*g.random(k)**3.2, floor=.1, grav=.020, spin=.18, seed=3, near=1.6)
    for nm, C, h, m, n, s_ in (("BD_slam4", E4, HIT, soil, 700, 1.), ("BD_slam5", E5, HIT2, black+hot, 620, .9)):         # crown of earth round the hit
        a = g.uniform(0, 2*pi, n); u = g.random(n); sp = (.10+.42*g.random(n))*s_; p0 = np.stack([C[0]+3.0*np.cos(a), C[1]+3.0*np.sin(a), .2+0*a], -1); v = np.stack([sp*np.cos(a), sp*np.sin(a), (.16+.62*u*u)*s_], -1); ok = lands_near_gate(p0, v, .026); p0, v = p0[ok], v[ok]; n = len(p0); fx.burst(nm, c, m, p0, v, h, .04+.40*g.random(n)**3.4, floor=.1, grav=.026, seed=6, life=None if h == HIT else 34, near=2.2)
    n = 900; a = g.uniform(0, 2*pi, n); sp = .1+.55*g.random(n)**1.5; fx.burst("BD_sparks", c, spark, np.stack([E5[0]+2.9*np.cos(a), E5[1]+2.9*np.sin(a), .3+0*a], -1), np.stack([sp*np.cos(a), sp*np.sin(a), .1+.75*g.random(n)], -1), HIT2+g.uniform(0, 3, n), g.uniform(.018, .055, n), floor=.05, grav=.018, life=g.uniform(14, 46, n), seed=7, near=4.)
    puff = []
    answers(T, puff)
def answers(T, puff, wave=None):
    """every land answers the ring in its own way: water jumps, snow slides, sand and petals fly, embers spit"""
    g = np.random.default_rng(44); c = coll("BD_fx"); drop = fx.rocks("BD_drop", L.mat("pool"), 4, 21, 2, (.72, .84, .88), .35); snow = fx.rocks("BD_snowb", L.mat("land"), 4, 22, 2, (.90, .92, .96), .3); kinds = dict(O=(drop, 90, 1.25, .30), L=(drop, 70, 1.05, .24), T=(drop, 50, .9, .18), S=(snow, 80, .9, .26), G=(snow, 60, .8, .30), K=(snow, 0, 0, 0))
    for k, col, n, up, sz in (("D", (.90, .66, .36), 70, .7, .13), ("W", (.95, .70, .22), 70, .8, .10), ("C", (.95, .55, .62), 130, .9, .10), ("J", (.05, .13, .03), 70, .8, .14), ("P", (.03, .06, .03), 60, .8, .13), ("B", (.03, .03, .035), 50, .8, .24), ("A", (.25, .05, .5), 40, .8, .20)): kinds[k] = (fx.rocks("BD_bit_"+k, L.mat("land"), 3, ord(k), 1, col, .4), n, up, sz)
    kinds["V"] = (fx.rocks("BD_hotb", army.obsidian_inside(1), 3, 25, 1), 90, 1.2, .22)
    for k, (ms, n, up, sz) in kinds.items():
        P, V, T0 = [], [], []
        for q in SQ:
            if code(q) != k or (q in ("e4", "e5") and wave is None) or not n: continue
            p = sq(q); x, y = g.uniform(-4.7, 4.7, (2, n if wave is None else n//2+20))
            if var(q) != "p": f = np.hypot(x, y) > L.FOOTS[var(q)]+.2; x, y = x[f], y[f]
            if wave is not None:                                                    # finale: the wave that wakes the lands (world king)
                m = len(x); P.append(np.stack([p[0]+x, p[1]+y, .8+0*x], -1)); V.append(np.stack([g.normal(0, .05, m), g.normal(-.06, .05, m), up*g.uniform(.35, .95, m)**1.2], -1)); T0.append(wave(p)+(5-y)/10*3.1+g.uniform(0, 2.5, m)); continue
            d = np.hypot(p[0]+x-E4[0], p[1]+y-E4[1]); m = len(x); amp = np.exp(-d/55); P.append(np.stack([p[0]+x, p[1]+y, .5+0*x], -1)); V.append(np.stack([(p[0]+x-E4[0])/d*.10, (p[1]+y-E4[1])/d*.10, up*amp*g.uniform(.25, .85, m)**1.2], -1)); T0.append(HIT+d/2.0+g.uniform(0, 2, m))
        if P and wave is not None: P, V, T0 = (np.concatenate(z) for z in (P, V, T0)); m = len(P); fx.burst("KG_wk_"+k, c, ms, P, V, T0, sz*g.uniform(.5, 1.7, m), floor=.0, grav=.066, life=np.clip(1799-T0, 6, 28), seed=ord(k), near=2.5); continue
        if P: P, V, T0 = (np.concatenate(z) for z in (P, V, T0)); ok = lands_near_gate(P, V, .034); P, V, T0 = P[ok], V[ok], T0[ok]; m = len(P); fx.burst("BD_ans_"+k, c, ms, P, V, T0, sz*g.uniform(.35, 1.3, m), floor=.0, grav=.034, life=46, seed=ord(k), near=2.5)
def eruption(T, off=0, spans=None, wake=None):
    """lava bombs and sparks out of every volcano, without beginning or end (off = -1800 in world king, so that 1800 flows into 1)"""
    g = np.random.default_rng(71); c = coll("BD_fx"); cx, cy = np.random.default_rng(ord("V")*7+3).uniform(-.8, .8, 2)*.5; hot = fx.rocks("BD_bomb", army.obsidian_inside(1), 4, 33, 2); sp = fx.rocks("BD_bombspark", fx.emit("BD_bombm", (1., .20, .010), 3.), 2, 9, 1)
    for q in SQ:
        if code(q) != "V" or var(q) != "p": continue
        a0 = T["slabs"][q]["turn"]; top = sq(q)+[cx*cos(a0)-cy*sin(a0), cx*sin(a0)+cy*cos(a0), 2.9]; big = q == "d4"; n = 1100 if big else 420; k = 1.35 if big else 1.
        a = g.uniform(0, 2*pi, n); w = g.random(n)**1.6*.115*k; vz = g.uniform(.22, .56, n)*k; gr = .021; per = (vz+np.sqrt(vz*vz+2*gr*2.4))/gr; hv = g.random(n) < .22; me = fx.pcloud("BD_erupt_"+q, np.zeros((n, 3)), v=np.stack([w*np.cos(a), w*np.sin(a), vz], -1), per=per, ph=g.random(n), s=np.where(hv, g.uniform(.05, .17, n), g.uniform(.018, .05, n))*k, ix=np.where(hv, g.integers(0, 4, n), g.integers(4, 6, n)).astype(np.int32), ax=g.normal(size=(n, 3)))
        o = bpy.data.objects.new("BD_erupt_"+q, me); c.objects.link(o); o.location = top; t, i_, u = fx.tree("GN_erupt_"+q); f = fx.frame(t)+float(off); per_ = fx.at(t, "per"); x = (f/per_+fx.at(t, "ph"))._m("FRACT")*per_; p = fx.vm(t, "ADD", fx.vm(t, "SCALE", fx.at(t, "v", "FLOAT_VECTOR"), x), fx.vec(t, 0., 0., x*x*(-gr*.5))); sc = fx.at(t, "s")*(x*.5).min(1.)*((per_-x)*.2).min(1.)
        if wake: sc = sc*((f-x).gt(float(wake(sq(q)))+off))          # nothing hangs in the air when the volcano begins
        geo = fx.setpos(t, i_.outputs[0], p); geo = fx.instance(t, geo, fx.variants("BD_erupt_%s_v" % q, hot+sp), fx.at(t, "ix", "INT"), fx.axis_angle(t, fx.at(t, "ax", "FLOAT_VECTOR"), x*.23), fx.vec(t, sc, sc, sc)); t.links.new(geo, u.inputs[0]); o.modifiers.new("gn", "NODES").node_group = t
        if spans: hide(o, [spans(q)], 1468, 1802)
BANG = -15                                                                       # the big volcano explodes at 1793, so the film opens in the middle of an explosion
def bang(T, off=0):
    g = np.random.default_rng(72); import bk_soft; c = coll("BD_fx"); top = bk_soft.crater(T, "d4"); t0 = BANG-off; hot = fx.rocks("BD_bangrock", L.mat("land"), 5, 35, 3, (.018, .013, .012), .55, .80); sp = fx.rocks("BD_bangspark", fx.emit("BD_bombm", (1., .20, .010), 3.), 2, 9, 1)
    for nm, ms, n, s0, s1, w in (("BD_bangrocks", hot, 520, .06, .42, .21), ("BD_bangsparks", sp, 1800, .025, .085, .27)):
        a = g.uniform(0, 2*pi, n); r = g.random(n)**.7*w; vz = g.uniform(.30, 1.05, n)*(1-.35*r/w); fx.burst(nm, c, ms, top+np.stack([0*a, 0*a, 0*a], -1), np.stack([r*np.cos(a), r*np.sin(a), vz], -1), t0+g.uniform(0, 5, n), s0+(s1-s0)*g.random(n)**2.6, floor=.1, grav=.021, life=g.uniform(52, 92, n), seed=73, near=5.)
    l = bpy.data.lights.new("BD_banglight", "POINT"); l.color = (1., .33, .06); l.shadow_soft_size = 1.; o = bpy.data.objects.new("BD_banglight", l); c.objects.link(o); o.location = top+[0, 0, 2.6]
    for f, e in ((t0-1, 0), (t0+1, 9000), (t0+7, 6500), (t0+22, 2200), (t0+48, 0)): l.energy = e; l.keyframe_insert("energy", frame=f)
def birds(T, off=0, spans=None):
    """small white flocks that circle the giants: they show how big everything is"""
    m, n = army._begin("BD_bird")
    if n: army._end(n, n("ShaderNodeBsdfPrincipled", Base_Color=(.80, .79, .77, 1), Roughness=.7))
    poses = []
    for i in range(8):
        up = sin(i/8*2*pi)*.75+.12; tip = up+cos(i/8*2*pi)*.35; V = [(0, .34, 0), (0, -.30, 0), (.07, 0, .02), (-.07, 0, .02)]; F3, F4 = [(0, 2, 3), (1, 3, 2)], []
        for sd in (1, -1): b = len(V); V += [(sd*.06, .16, .02), (sd*.06, -.12, .02), (sd*.42, .13, up*.42), (sd*.42, -.10, up*.42), (sd*.95, -.10, up*.42+tip*.42), (sd*.90, -.17, up*.42+tip*.40)]; F4 += [(b, b+1, b+3, b+2), (b+2, b+3, b+5, b+4)] if sd > 0 else [(b, b+2, b+3, b+1), (b+2, b+4, b+5, b+3)]
        V += [(.10, -.46, 0), (-.10, -.46, 0)]; F3 += [(1, len(V)-1, len(V)-2)]; poses.append(army.mesh("BD_bird_%d" % i, V, [F3, F4], [m], None, False, None))
    g = np.random.default_rng(14); rows = []
    for ctr, r, z, k in (((5, -35), 9., 15., 16), ((-5, -35), 8., 18.5, 12), ((1, -8), 17., 12., 26), ((-20, 12), 14., 13., 18), ((18, 16), 13., 14., 18), ((0, 36), 18., 21., 22)):
        d = 1 if g.random() < .5 else -1; p0 = g.uniform(0, 2*pi); rows += [(ctr[0], ctr[1], z+g.normal(0, .7), r+g.normal(0, .8), p0+g.normal(0, .33), d*.36/r, g.random(), g.uniform(.34, .50)) for _ in range(k)]
    q = np.array(rows); me = fx.pcloud("BD_birds", q[:, :3], r=q[:, 3], ph=q[:, 4], w=q[:, 5], fl=q[:, 6], s=q[:, 7]); o = bpy.data.objects.new("BD_birds", me); coll("BD_fx").objects.link(o); t, i_, u = fx.tree("GN_birds"); f = fx.frame(t)+float(off); an = fx.at(t, "ph")+f*fx.at(t, "w"); r = fx.at(t, "r"); x, y, z = fx.xyz(t, fx.E(t, fx.node(t, "GeometryNodeInputPosition").outputs[0])); s = fx.at(t, "s"); fl = fx.at(t, "fl"); sg = fx.at(t, "w").gt(0.)*2.-1.
    up = ((f+38.)/32.).max(0.).min(1.); up = up*(2.-up); pos = fx.vec(t, x+an.cos()*r*(up*.6+.4), y+an.sin()*r*(up*.6+.4), z*up+(an*3.+fl*6.).sin()*.8*up+(1.-up)*.6); ix = (f*.085+fl)._m("FRACT")*8.; s = s*fx.lens(t, pos, 9., 16.); geo = fx.setpos(t, i_.outputs[0], pos); geo = fx.instance(t, geo, fx.variants("BD_birds_v", poses), ix._m("FLOOR"), fx.rot_mul(t, fx.axis_angle(t, (0, 1, 0), sg*-.35), fx.axis_angle(t, (0, 0, 1), an+(sg-1.)*(pi/2))), fx.vec(t, s, s, s)); t.links.new(geo, u.inputs[0]); o.modifiers.new("gn", "NODES").node_group = t
    if spans: hide(o, [spans], 1468, 1802)
def dust_mat():
    m, n = army._begin("BD_dust")
    if n is None: return m
    P = n("ShaderNodeTexCoord", out=3); a = n.noise(P, 2.2, 6., .62); f = n("ShaderNodeLayerWeight", Blend=.38, out=1); k = n.prop("dust"); s = n("ShaderNodeBsdfPrincipled", Base_Color=(.80, .72, .64, 1), Roughness=1., Specular_IOR_Level=0., Normal=n.bump(a, .7, .3)); al = n.mul(n.mr(f, .78, .20), n.mr(a, .30, .58), .85)
    army._end(n, n("ShaderNodeMixShader", al, n("ShaderNodeBsdfTransparent"), s)); return m
def ring_wall(name, c, puff, C, hit, n, speed, size):
    """puffs that ride outwards on the ring, rising and dissolving"""
    g = np.random.default_rng(len(name)+n); a = np.arange(n)/n*2*pi+g.uniform(-.03, .03, n); me = fx.pcloud(name, np.zeros((n, 3)), a=a, j=g.uniform(-1.4, 1.4, n), s=g.uniform(.6, 1.35, n)*size, ix=g.integers(0, len(puff), n).astype(np.int32), ax=g.normal(size=(n, 3))); o = bpy.data.objects.new(name, me); c.objects.link(o); t, i, u = fx.tree("GN_"+name); f = fx.frame(t)
    d = (f-hit).max(0.); r = d*speed+fx.at(t, "j")+3.4; an = fx.at(t, "a"); grow = (d*.16).min(1.)*((34.-d)*.09).max(0.).min(1.); zz = grow*2.6*size; sc = fx.at(t, "s")*grow*(1.+d*.028)*1.7; x = an.cos()*r+C[0]; y = an.sin()*r+C[1]; inside = (40.5-x.abs()).gt(0.)*(40.5-y.abs()).gt(0.)*(f-hit).gt(0.)*(34.-d).gt(0.)
    geo = fx.setpos(t, i.outputs[0], fx.vec(t, x, y, zz*.75-.5)); geo = fx.instance(t, geo, fx.variants(name+"_v", puff), fx.at(t, "ix", "INT"), fx.axis_angle(t, fx.at(t, "ax", "FLOAT_VECTOR"), an*7.+d*.03), fx.vec(t, sc, sc, sc*1.25), inside); t.links.new(geo, u.inputs[0]); o.modifiers.new("gn", "NODES").node_group = t
def cut_e5(T):
    """the storm square without the clouds that would stand between lens and gate"""
    e5 = T["slabs"]["e5"]; me = e5.data.copy(); e5.data = me; import bmesh; b = bmesh.new(); b.from_mesh(me); si = [m.name for m in me.materials].index("BD_storm"); d = GC-E5; todo = []; dead = set()
    for f in b.faces:
        c = f.calc_center_median()
        if f.material_index == si and abs(c.x-d[0]) < 1.55 and abs(c.y-d[1]) < 1.55 and c.z > .0: todo.append(f); dead.add(f)
    while todo:                                                                   # whole puffs go, never half ones
        for e in todo.pop().edges:
            for q in e.link_faces:
                if q not in dead: dead.add(q); todo.append(q)
    print("CUT e5", len(dead), "of", len(b.faces)); bmesh.ops.delete(b, geom=list(dead), context="FACES")
    for v in {v for f in b.faces if f.material_index == si for v in f.verts}: v.co.z = v.co.z if v.co.z < .05 else .05+(v.co.z-.05)*.02          # only a dark floor stays: the puffs are the storm
    b.to_mesh(me); b.free()
def lids(T, still=None):
    """the small clouds that lie over the gate and move aside. still = (first, last): they only lie there (world king, so that 1800 looks like 1)"""
    g = np.random.default_rng(31); st, q_ = army._begin("BD_lidm")
    if q_: P = q_("ShaderNodeTexCoord", out=3); a = q_.noise(P, 2.2, 5., .6); f = q_("ShaderNodeLayerWeight", Blend=.45, out=1); army._end(q_, q_("ShaderNodeMixShader", q_.mul(q_.mr(f, .85, .35), q_.mr(a, .24, .46)), q_("ShaderNodeBsdfTransparent"), q_("ShaderNodeBsdfPrincipled", Base_Color=q_.mix(a, (.05, .05, .07), (.16, .15, .19)), Roughness=1., Specular_IOR_Level=0., Normal=q_.bump(q_.add(L.cauli(q_, P, 3.2), q_.mul(a, .3)), .7, .16))))
    n = 44; rows = []
    for i in range(n):
        x, y = g.uniform(-GS*.62, GS*.62, 2); r = g.uniform(.30, .62); V, F = L.cumulus(np.random.default_rng(200+i), [(0, 0, 0)], [r], i, 16, 3); me = army.mesh("BD_lid_%d" % i, V, [F], [st], None, True, None); a = me.attributes.new("col", "FLOAT_COLOR", "POINT"); a.data.foreach_set("color", np.tile((.16, .15, .19, 1.), len(V)).astype(np.float32)); o = obj("BD_lid_%d" % i, me, "BD_fx"); th = math.atan2(y, x); rr = math.hypot(x, y)
        fr = np.arange(95, 154) if still is None else np.array([0]); k = np.clip((fr-118.5-1.5*g.random()-rr*.6)/9., 0, 1); k = k*k*(3-2*k); R2 = rr+k*(3.4-.35*rr); an = th+k*1.5; key(o, "location", fr, np.stack([GC[0]+R2*np.cos(an), GC[1]+R2*np.sin(an), .30+.25*r-k*.5], -1)); s_ = np.clip(1.04-1.04*k**1.6, 0, 1); key(o, "scale", fr, np.stack([s_, s_, s_], -1)); o.rotation_euler = (0, 0, g.uniform(0, 6))
        if still: hide(o, [still], 1468, 1802)
def storm_hole(T):
    """the clouds of e5 tear open: the gate lies under them, wheat light shines up"""
    root, win, rim = gate.add_gate(151, Vector(GC)+Vector((0, 0, .12)), GS, (0, 0, 1), (-1, 0, 0), "gold", cam=T["cam"], glow=2.); c = coll("BD_fx"); hide(rim, [(119, 153)], -2, 153)
    cut_e5(T)
    l = bpy.data.lights.new("BD_holelight", "AREA"); l.size = GS*.8; l.color = (1., .70, .32); o = bpy.data.objects.new("BD_holelight", l); c.objects.link(o); o.location = (GC[0], GC[1], .2); o.rotation_euler = (pi, 0, 0); o.visible_camera = False
    for f, v in ((117, 0), (123, 2200), (150, 2200)): l.energy = v; l.keyframe_insert("energy", frame=f)
    hide(win, [(114, 153)], -2, 153)
    for n_, o in T["slabs"].items():                                               # lightning in the storm squares
        if code(n_) == "X":
            h = np.random.default_rng(ord(n_[0])*9+int(n_[1])); fl = 0.*FR
            for t in list(h.uniform(0, 150, 5))+([97, 101, 109, 116] if n_ == "e5" else []): fl += np.where(FR >= t, np.exp(-(FR-t)*.55), 0)*h.uniform(.5, 1.)
            prop(o, "land_flash", FR, np.clip(fl, 0, 1.2)*(1-sm(117, 123, FR) if n_ == "e5" else 1.))
    for q in range(3):                                                             # one real flash of light at the foot of the black pawn
        l = bpy.data.lights.new("BD_bolt%d" % q, "POINT"); l.color = (.62, .60, 1.); l.shadow_soft_size = .6; o = bpy.data.objects.new("BD_bolt%d" % q, l); c.objects.link(o); o.location = (E5[0]+(-3.6, 3.7, -3.4)[q], E5[1]+(3.5, 3.4, -3.7)[q], 1.6); t = (97, 109, 124)[q]
        for f, v in ((t-1, 0), (t, 2600), (t+1, 500), (t+2, 1500), (t+6, 0)): l.energy = v; l.keyframe_insert("energy", frame=f)
def flash_cards(T):
    """the storm cards flash together with the lightning of their square"""
    for e, q in T.get("flash", []):
        fc = next(c for c in gate.fcurves(T["slabs"][q]) if "land_flash" in c.data_path)
        for f in FR: e.inputs[1].default_value = 1.+2.8*fc.evaluate(f); e.inputs[1].keyframe_insert("default_value", frame=f)
CAM = [  # frame, camera, look at, lens, roll.   between queen and king, between d2 and e2, round the front of the rising pawn, then beside it against the light
    (1, (2.4, -66, 34.5), (.5, -3, 1.2), 24, 0), (10, (1.9, -58.0, 28.6), (.8, -5, 1.2), 23.6, 0), (20, (.6, -37.0, 13.2), (2.8, -14, 2.8), 23, 0), (28, (1.6, -19.6, 8.3), (4.6, -25.5, 4.0), 23, 4), (36, (8.6, -10.2, 7.6), (4.8, -23.8, 6.4), 21.5, 3), (45, (16.6, -8.2, 8.4), (4.6, -18.0, 7.6), 21.5, -2), (58, (21.2, -5.6, 8.2), (4.6, -9.0, 7.0), 21.5, -3), (65, (20.6, -3.8, 6.4), (4.7, -5.8, 5.4), 22, -1.5),
    (71, (18.8, -2.6, 5.2), (4.8, -4.4, 3.4), 23, 0), (84, (23.6, 1.0, 12.8), (2.6, -1.4, 1.4), 23, 1), (96, (20.8, -.6, 7.8), (4.8, 1.0, 3.2), 24, 1), (108, (16.2, -1.6, 9.4), (6.2, 1.2, 2.6), 24, 0)]
VD = Vector((-.34, .06, -.94)).normalized()
def camera(T):
    import bk_king
    a = Vector(gate.approach(121, 151, Vector(GC), GS, VD, (-1, 0, 0))[0]); keys = [(q[0]-1800, *q[1:]) for q in bk_king.CAM[-2:]]+CAM+[(121, tuple(a), tuple(GC), 24, 0)]; gate.bake_camera(T["cam"], gate.path(keys), -2, 121); gate.key_approach(T["cam"], 151, Vector(GC), GS, VD, (-1, 0, 0), blend=14)
