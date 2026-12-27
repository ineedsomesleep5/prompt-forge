"""everything soft in both worlds: smoke, dust, storm, mist. puff cards of shared/puffs.py, lit by our own sun (day) or by the eclipse (night)"""
from bk_scene import *
import puffs as PF, bk_fx as fx, bk_near
DAY = dict(sun=bk_sky.sun_dir(), sun_energy=9., sun_color=(1., .62, .32), sky=(.13, .15, .25))
NIGHT = dict(sun=tuple(np.array(bk_sky.MOON)+[0, 0, .10]), sun_energy=6.5, sun_color=(.55, .72, 1.), sky=(.016, .024, .055))
def clk(T): return (np.arange(-3, 156), 0) if T["world"] == "board" else (np.arange(1467, 1804), -1800)
def add(T, name, pos, v, born, life, s0, s1, kind="smoke", spans=None, own_clock=None, **k):
    """own_clock: function(board frame) -> time; default = the frame of the world itself"""
    fr, off = clk(T); lo = dict(DAY if k.pop("day", T["world"] == "board") else NIGHT); lo.update(k); c = fr.astype(float) if own_clock is None else np.array([own_clock(f+off) for f in fr], float)
    o = PF.puffs(name, T["cam"], np.asarray(pos, float), np.asarray(v, float), np.asarray(born, float), np.asarray(life, float), np.asarray(s0, float), np.asarray(s1, float), kind=kind, frames=fr, clock=c, **lo)
    if spans: hide(o, spans, int(fr[0]), int(fr[-1]))
    return o
def still(P, v, age, life, drag):
    """start values of puffs that stand at P with this age when their clock shows 0"""
    b = -age*life; return P-v*((1-np.exp(b*drag))/drag)[:, None], b
VC = np.random.default_rng(ord("V")*7+3).uniform(-.8, .8, 2)*.5                     # where the crater lies in its land
def crater(T, q): a = T["slabs"][q]["turn"]; return sq(q)+[VC[0]*cos(a)-VC[1]*sin(a), VC[0]*sin(a)+VC[1]*cos(a), 2.75]
def volcanoes(T, spans=None):
    """the smoke of every volcano. one clock for both worlds (1800 = 0): the loop has no jump"""
    g = np.random.default_rng(301)
    for q in SQ:
        if code(q) != "V" or var(q) != "p": continue
        big = q == "d4"; n = 190 if big else 110; k = 1.3 if big else 1.; life = g.uniform(95, 150, n); born = g.uniform(-230, 153, n); w = np.array([-.115, .055, 0.]) if big else np.array([.09, .06, 0])
        add(T, "BD_plume_"+q, crater(T, q)+np.stack([g.normal(0, .16, n), g.normal(0, .16, n), 0*born], -1), w*k+np.stack([g.normal(0, .020, n), g.normal(0, .020, n), g.uniform(.12, .24, n)*k], -1), born, life, g.uniform(.55, 1.0, n)*k, g.uniform(3.6, 6.2, n)*k, "smoke", None if spans is None else [spans(q)], own_clock=lambda f: f, day=True, albedo=(.20, .17, .17), density=.80, glow=(1.2, 1.2, 1.2), glow_time=5., drag=.022, rise=.055, seed=ord(q[0]), near=2.5)
def bang(T):
    """the fireball and the ash of the big volcano that explodes while the film begins (1793 = -7)"""
    import bk_board; g = np.random.default_rng(306); n = 330; k = 15; ja = np.arange(k)/k*2*pi*2.4+g.normal(0, .3, k); jr = g.uniform(.15, 1., k); jv = g.uniform(.45, 1.30, k)*(1.12-.5*jr); jv[:3] = (1.42, 1.25, 1.1); jr[:3] = (.10, .35, .3); j = g.integers(0, k, n); u = g.uniform(.25, 1., n)**.7; w3 = np.stack([jr[j]*np.cos(ja[j])*.40, jr[j]*np.sin(ja[j])*.40, jv[j]], -1)*u[:, None]+g.normal(0, .055, (n, 3))+[-.05, 0, .06]; a = g.uniform(0, 2*pi, n); add(T, "BD_bangball", crater(T, "d4")+np.stack([.25*np.cos(a), .25*np.sin(a), 0*a+.1], -1), w3, bk_board.BANG+g.uniform(0, 16, n), g.uniform(48, 86, n), g.uniform(1.3, 2.4, n), g.uniform(6., 11., n), "smoke", own_clock=lambda f: f, day=True, albedo=(.20, .17, .17), density=.86, glow=(1.3, 1.3, 1.3), glow_time=1.7, drag=.060, rise=.030, seed=77, near=4.)
def spray(T, spans=None):
    """the breaker falls over the edge of the board: white mist that sinks along the cut"""
    g = np.random.default_rng(307)
    for q in ("e1",):
        n = 420; life = g.uniform(40, 84, n); born = g.uniform(-110, 153, n); p = sq(q)+np.stack([g.uniform(-4.9, 4.9, n), -5.05-g.uniform(0, .25, n), g.uniform(-.5, .9, n)], -1); s_ = g.uniform(.8, 1.5, n)
        add(T, "BD_spray_"+q, p, np.stack([g.normal(0, .012, n), -g.uniform(.01, .09, n), -g.uniform(.06, .42, n)], -1), born, life, s_, s_*g.uniform(3.2, 5.6, n), "snow", None if spans is None else [spans(q)], own_clock=lambda f: f, day=True, albedo=(1., 1., 1.), sky=(.26, .29, .38), sun_energy=10., density=.25, drag=.03, seed=88, near=3.)
def blanket(g, x0, x1, y0, y1, step, deep):
    """soft puffs that lie exactly on the cloud sea (its height comes from the skin), not in the valleys"""
    q = np.load(os.path.join(r"{{FOLDER}}\worlds\board\cache\cm", "sea_day.npz"))["P"]; N_ = 96; cell = lambda u: np.clip((u*N_).astype(int), 0, N_-1); H = np.full((N_, N_), -9.); np.maximum.at(H, (cell(q[:, 0]+.5), cell(q[:, 1]+.5)), q[:, 2]); H = -19-290*.105+290*H
    x, y = (k.ravel() for k in np.meshgrid(np.arange(x0, x1, step), np.arange(y0, y1, step))); x = x+g.uniform(-.45, .45, len(x))*step; y = y+g.uniform(-.45, .45, len(y))*step; far = np.maximum(np.abs(x), np.abs(y)); z = H[cell(((x-107)/290+.5) % 1), cell(((y-177)/290+.5) % 1)]; ok = (far > 44) & (z > deep); x, y, z, far = x[ok], y[ok], z[ok], far[ok]
    return np.stack([x, y, np.minimum(z+g.uniform(1.2, 4.6, len(x)), -7.5+.07*(far-44))], -1), g.uniform(11, 18.5, len(x))
def foot(T, name="BD_foot", day=True, spans=None, cut=False):
    """the board sinks into soft cloud: big thin puffs all round its edge, most of them in front, and torn wisps between lens and board"""
    g = np.random.default_rng(309); n = 250 if day else 620; side = g.choice(4, n, p=(.66, .12, .10, .12) if day else (.25, .25, .25, .25)); u = g.uniform(-1, 1, n); out = 41+g.random(n)**(1.5 if day else .9)*(32 if day else 74); R = {0: (1, 0, 0, -1), 1: (0, 1, 1, 0), 2: (1, 0, 0, 1), 3: (0, 1, -1, 0)}; e = np.array([R[k] for k in side], float); w = u*(44+out*.35)
    P = np.stack([e[:, 0]*w+e[:, 2]*out, e[:, 1]*w+e[:, 3]*out, -7.5-(out-41)*(.17 if day else .10)-g.uniform(0, 6, n)], -1); s_ = g.uniform(7, 17, n)*(1. if day else 1+(out-41)/90); life = np.full(n, 5000.); v = np.stack([g.uniform(.006, .022, n), g.uniform(-.006, .006, n), 0*u], -1)
    if day: P[:34] = np.stack([g.uniform(-36, -9, 34), g.uniform(-60, -43, 34), g.uniform(-10, -6.5, 34)], -1); s_[:34] = g.uniform(8, 13, 34); P[26:34] = np.stack([g.uniform(-7, 9, 8), g.uniform(-47.5, -43.5, 8), g.uniform(-8, -6.2, 8)], -1)          # over the smooth ridge in the corner of frame 1
    Pb, sb = blanket(np.random.default_rng(310), -150, 150, -118, 188, 8.8, -34.); 
    if os.environ.get("BK_BL") == "front": k_ = Pb[:, 1] < -40; Pb, sb = Pb[k_], sb[k_]
    m = len(sb); vb = np.stack([g.uniform(.002, .007, m), g.uniform(-.002, .002, m), 0*sb], -1)
    if day: keep = np.concatenate([np.ones(34, bool), side[34:] == 0]); P, v, s_ = P[keep], v[keep], s_[keep]          # in front: a thick bank of its own
    else: P, v, s_ = P[:0], v[:0], s_[:0]
    P, v, s_ = np.concatenate([P, Pb]), np.concatenate([v, vb]), np.concatenate([s_, sb]); n = len(P); life = np.full(n, 5000.); print("FOOT", name, n)
    P0, born = still(P, v, g.uniform(.16, .46, n), life, .0003)
    if cut: s_ = np.where(bk_near.front(P), 1e-4, s_)          # there stands a real volume (bk_near.py)
    add(T, name, P0, v, born, life, s_*.8, s_*1.3, "snow", spans, own_clock=lambda f: f, day=day, albedo=(.95, .93, .94), density=.66, drag=.0003, seed=91, near=5., **({} if day else dict(sun_energy=4.6)))
    if not day or cut: return
    P = np.array([(-17, -49, 1.5), (-9, -52, -1.5), (13, -50, .5), (22, -47, 3.), (4, -56, -4.), (-25, -45, 5.), (28, -53, -2.), (-14, -60, -5.)]); n = len(P); life = np.full(n, 5000.); v = np.stack([g.uniform(.03, .05, n), 0*life, 0*life], -1); P0, born = still(P, v, g.uniform(.30, .48, n), life, .0003); s_ = g.uniform(6, 10, n)
    add(T, name+"_wisps", P0, v, born, life, s_*.8, s_*1.3, "snow", spans, own_clock=lambda f: f, day=True, albedo=(.95, .92, .92), density=.20, stretch=2.4, drag=.0003, seed=92, near=6.)
def mist(T, spans=None):
    """thin morning mist between the towers of the cities and over the forests, snow that blows off the peaks"""
    g = np.random.default_rng(308)
    for q in SQ:
        k = code(q); sp = None if spans is None else [spans(q)]
        if k in "NPJ":
            n = 26 if k == "N" else 16; x, y = g.uniform(-3.9, 3.9, (2, 4*n)); f = np.hypot(x, y) > L.FOOTS[var(q)]+.3; x, y = x[f][:n], y[f][:n]; n = len(x); life = np.full(n, 3000.); v = np.stack([g.uniform(.002, .006, n), g.uniform(-.002, .003, n), 0*x], -1); P0, born = still(sq(q)+np.stack([x, y, g.uniform(.25, .7, n)], -1), v, g.uniform(.2, .45, n), life, .0005); s_ = g.uniform(1.8, 3.4, n)*(1. if k == "N" else 1.35)
            add(T, "BD_mist_"+q, P0, v, born, life, s_*.8, s_*1.4, "dust", sp, own_clock=lambda f: f, day=True, albedo=(.95, .74, .60) if k == "N" else (.80, .82, .88), density=.15 if k == "N" else .055, drag=.0005, ground=0., seed=ord(q[0])+int(q[1])*9, near=3.)
        if k == "S" and var(q) == "p":
            c = np.random.default_rng(ord("S")*7+3).uniform(-.8, .8, 2); a = T["slabs"][q]["turn"]; top = sq(q)+[c[0]*cos(a)-c[1]*sin(a), c[0]*sin(a)+c[1]*cos(a), 3.1]; n = 90; born = g.uniform(-120, 153, n)
            add(T, "BD_drift_"+q, top+np.stack([g.normal(0, .35, n), g.normal(0, .35, n), g.normal(0, .25, n)], -1), np.stack([g.uniform(.05, .13, n), g.uniform(.0, .05, n), g.uniform(-.025, .015, n)], -1), born, g.uniform(45, 95, n), g.uniform(.25, .5, n), g.uniform(1.4, 3., n), "snow", sp, own_clock=lambda f: f, day=True, density=.30, stretch=1.7, drag=.012, seed=ord(q[0]), near=3.)
def weather(T, spans=None):
    """the storm squares and the cloud squares: slow heavy cloud over a dark core, it spills over the edges"""
    g = np.random.default_rng(302); fr, off = clk(T)
    for me in {o.data for q, o in T["slabs"].items() if code(q) == "K"}:            # the hard lumps of the cloud squares become a white floor: the puffs are the cloud
        mi = np.empty(len(me.polygons), np.int32); me.polygons.foreach_get("material_index", mi); lt = np.empty(len(me.polygons), np.int32); me.polygons.foreach_get("loop_total", lt); li = np.empty(len(me.loops), np.int32); me.loops.foreach_get("vertex_index", li); k = [m.name for m in me.materials].index("BD_cloud"); co = np.empty(len(me.vertices)*3, np.float32); me.vertices.foreach_get("co", co); co = co.reshape(-1, 3); w = np.zeros(len(co), bool); w[li[np.repeat(mi, lt) == k]] = True; w &= co[:, 2] > .1; co[w, 2] = .1+(co[w, 2]-.1)*.10; me.vertices.foreach_set("co", co.ravel()); me.update(); print("FLAT", me.name, int(w.sum()), "points")
    for kind_ in "XK":
        for q in SQ:
            if code(q) != kind_: continue
            n = 120 if q == "e5" else 64 if kind_ == "X" else 150; x, y = g.uniform(-4.4, 4.4, (2, 4*n)); f = np.hypot(x, y) > L.FOOTS[var(q)]+.95; x, y = x[f][:n], y[f][:n]; n = len(x); s_ = g.uniform(1.9, 3.3, n); P = sq(q)+np.stack([x, y, g.uniform(.05, .75, n)], -1)
            if q == "e5": ok = np.max(np.abs(P[:, :2]-(E5G[:2])), 1) > 3.35; P, s_ = P[ok], s_[ok]; n = len(P)
            if q == "e5":                                                          # low dark cloud boils up to the frame of the gate
                m = 60; aa = g.uniform(0, 2*pi, m); k_ = np.maximum(np.abs(np.cos(aa)), np.abs(np.sin(aa))); rr = g.uniform(2.55, 3.7, m)/k_; P2 = E5G+np.stack([np.cos(aa)*rr, np.sin(aa)*rr, g.uniform(-.05, .22, m)], -1); in_ = np.max(np.abs(P2[:, :2]-sq(q)[:2]), 1) < 4.7; P = np.concatenate([P, P2[in_]]); s_ = np.concatenate([s_, g.uniform(.9, 1.5, m)[in_]]); n = len(P)
            a = np.arctan2(P[:, 1]-sq(q)[1], P[:, 0]-sq(q)[0]); v = np.stack([-np.sin(a), np.cos(a), 0*a], -1)*.004; life = np.full(n, 4000.); P0, born = still(P, v, g.uniform(.10, .42, n), life, .0004); d = kind_ == "X"
            o = add(T, "BD_weather_"+q, P0, v, born, life, s_*.55, s_*1.35, "smoke" if d else "snow", None if spans is None else [spans(q)], own_clock=lambda f: f, day=True, albedo=(.115, .11, .15) if d else (.93, .90, .90), density=.92 if d else .80, drag=.0004, seed=ord(q[0])*3+int(q[1]), near=.7 if q == "e5" else 1.)
            if d and "land_flash" in T["slabs"][q]:                                # lightning lights the cloud from inside
                m = bpy.data.objects["BD_weather_"+q+"_card"].data.materials[0]; e = next(k for k in m.node_tree.nodes if k.type == "EMISSION"); m.node_tree.nodes.active = e; ob = T["slabs"][q]; ac = ob.animation_data.action; T.setdefault("flash", []).append((e, q))
E5G = sq("e5")+np.array([3.45, -3.45, 0.])
def lid(T, spans=None):
    """the storm lies thick over the gate, then it is torn open (118.5 .. 127). before that its time stands almost still"""
    g = np.random.default_rng(303); n = 150; P = E5G+np.stack([g.uniform(-2.9, 2.9, n), g.uniform(-2.9, 2.9, n), g.uniform(.22, .62, n)], -1); r = P-E5G; an = np.arctan2(r[:, 1], r[:, 0]); rr = np.hypot(r[:, 0], r[:, 1]); age = g.uniform(.28, .42, n); life = (3.2+1.35*rr+g.uniform(0, 1.6, n))/(1-age); sp = .22+.05*rr
    v = np.stack([np.cos(an+.5)*sp, np.sin(an+.5)*sp, g.uniform(.0, .05, n)], -1); P0, born = still(P, v, age, life, .03); s_ = g.uniform(1.5, 2.5, n)
    return add(T, "BD_lid", P0, v, born, life, s_*.75, s_*1.25, "smoke", spans, own_clock=lambda f: (f-118.5)*(.010 if f < 118.5 else 1.), day=True, albedo=(.115, .11, .15), density=1., drag=.03, near=1.2)
def ring(T, name, C, hit, n, speed, size, reach=52., life=(24, 46), albedo=(.80, .66, .52), density=.42, gate_free=True, line=None, day=None, **k):
    """the shock wave throws dust up wherever it passes: born on the ring, left behind by it. line = (a, b): the wave starts from a line instead of a point"""
    g = np.random.default_rng(len(name)*7+n); r = 2.6+reach*g.random(n)**.72; a = g.uniform(0, 2*pi, n); d = np.stack([np.cos(a), np.sin(a), 0*a], -1); o = np.asarray(C, float)+0*d
    if line is not None: u = g.random(n)[:, None]; o = np.asarray(line[0])*(1-u)+np.asarray(line[1])*u
    P = o+d*r[:, None]+[0, 0, .25]; ok = (np.abs(P[:, 0]) < 40.5) & (np.abs(P[:, 1]) < 40.5); P, d, r = P[ok], d[ok], r[ok]; n = len(P); born = hit+(r-2.6)/speed+g.uniform(0, 2., n); lf = g.uniform(*life, n)*(1-.35*r/reach); e = np.exp(-r/60)
    if name == "BD_ring4": ok = np.max(np.abs(P[:, :2]-sq("e5")[:2]), 1) > 5.3; P, d, r, born, lf, e = (k_[ok] for k_ in (P, d, r, born, lf, e)); n = len(P)          # no brown dust balls in the storm square
    if gate_free: lf = np.where(np.hypot(P[:, 0]-E5G[0], P[:, 1]-E5G[1]) < 11, np.clip(119-born, 6, 20), lf)
    s_ = g.uniform(.6, 1.35, n)*size*e; ex = {} if day is None else dict(day=day)
    return add(T, name, P, d*(speed*.34*g.uniform(.5, 1.15, n)*e)[:, None]+np.stack([0*r, 0*r, g.uniform(.04, .26, n)*e], -1), born-lf*.07, lf, s_*2.2, s_*7.4, "dust", albedo=albedo, density=density, drag=.09, rise=.012, ground=0., near=2.5, **ex, **k)
def opening(T):
    foot(T, spans=[(bk_near.SPAN[1]+1, 152)] if bk_near.ON else None); [foot(T, "BD_footn", spans=[bk_near.SPAN], cut=True) for _ in range(bk_near.ON)]; volcanoes(T); bang(T); spray(T); mist(T); weather(T); lid(T); T["flash"].append((next(k for k in bpy.data.objects["BD_lid_card"].data.materials[0].node_tree.nodes if k.type == "EMISSION"), "e5")); E2, E4, E5 = sq("e2"), sq("e4"), sq("e5")
    ring(T, "BD_ring4", E4, 72, 660, 2.0, 1.05, density=.30); ring(T, "BD_ring5", E5, 96, 380, 2.4, .85, albedo=(.34, .30, .34), life=(14, 24))
    import bk_board; g = np.random.default_rng(304); n = 170; t = np.sort(g.uniform(12, 60, n)); a = g.uniform(0, 2*pi, n); r = 2.6*np.sqrt(g.random(n)); q = np.array([bk_board.pawn_path(f, E2, E4, 12, 36, 72)[0] for f in t])        # earth dust that trickles from the torn roots
    add(T, "BD_rootdust", q+np.stack([r*np.cos(a), r*np.sin(a), -g.uniform(.2, 1.1, n)], -1), np.stack([g.normal(0, .03, n), g.normal(0, .03, n), -g.uniform(.05, .22, n)], -1), t, g.uniform(26, 48, n), g.uniform(.9, 1.6, n), g.uniform(3., 5.4, n), "dust", albedo=(.42, .27, .17), density=.19, drag=.05, ground=0., near=2.5)
def dim(name, keys, grey=()):
    """the light on a cloud of puffs follows the light of the sky"""
    m = bpy.data.objects[name+"_card"].data.materials[0]; e = next(k for k in m.node_tree.nodes if k.type == "EMISSION"); i = e.inputs["Strength"]; b = i.default_value
    if i.is_linked: raise RuntimeError("strength is linked: "+name)
    for f, v in keys: i.default_value = b*v; i.keyframe_insert("default_value", frame=f)
    if grey:                                                                       # at the turn of the day both clouds have the same cool grey, so nobody sees the change
        nt = m.node_tree; c = e.inputs["Color"]; src = c.links[0].from_socket; bw = nt.nodes.new("ShaderNodeRGBToBW"); nt.links.new(src, bw.inputs[0]); tn = nt.nodes.new("ShaderNodeVectorMath"); tn.operation = "SCALE"; tn.inputs[0].default_value = (.86, .90, 1.22); nt.links.new(bw.outputs[0], tn.inputs["Scale"]); mx = nt.nodes.new("ShaderNodeMix"); mx.data_type = "RGBA"; nt.links.new(src, mx.inputs[6]); nt.links.new(tn.outputs[0], mx.inputs[7]); nt.links.new(mx.outputs[2], c)
        for f, v in grey: mx.inputs[0].default_value = v; mx.inputs[0].keyframe_insert("default_value", frame=f)
def entry_foot(T):
    """the same puffs before 1543, but only where they are seen at a flat angle (horizon)"""
    import bk_night; foot(T, "KG_footn", False, [(1400, 1542)]); bk_night.gate_(bpy.data.objects["KG_footn_card"].data.materials[0])
def finale(T, days, GO, SLAM, FALL, HIT, BURST, TIP, FDIR, flip):
    """days(square) = span in which the new land lies there"""
    foot(T, spans=[(1703, 1802)], cut=bk_near.ON); NG = os.environ.get("BK_NIGHT", "1") == "1"; foot(T, "KG_foot", False, [(1543 if NG else 1400, 1702)]); [entry_foot(T) for _ in range(NG)]; dim("KG_foot", ((1682, 1.), (1702, .30)), ((1684, 0.), (1702, 1.))); dim("BD_foot", ((1703, .165), (1716, .46), (1736, .80), (1775, 1.)), ((1703, 1.), (1728, 0.))); [dim("BD_foot_wisps", ((1703, .20), (1736, .6), (1775, 1.))) for _ in range(not bk_near.ON)]; volcanoes(T, days); bang(T); spray(T, days); mist(T, days); weather(T, days); lid(T, [days("e5")]); g = np.random.default_rng(305); D8, E8 = sq("d8"), sq("e8")
    for i, (q, H, w) in enumerate((("a7", 1.2, 1.), ("h3", 1., .9), ("a4", .9, .8))):                    # columns over the burned lands
        end = flip(sq(q)); n = 200; born = g.uniform(1467-150, end, n); life = np.minimum(g.uniform(110, 170, n), np.maximum(end+16-born, 14)); life = np.where(born+life < 1467, 1., life)
        add(T, "KG_column%d" % i, sq(q)+np.stack([g.normal(0, .5, n), g.normal(0, .5, n), 0*born+.3], -1), np.stack([g.normal(.07, .03, n), g.normal(.05, .03, n), g.uniform(.24, .44, n)*H], -1), born, life, g.uniform(1.3, 2.2, n)*w, g.uniform(8, 14, n)*w, "smoke", day=False, albedo=(.16, .155, .17), density=.80, glow=(1.2, 1.2, 1.2), glow_time=6., drag=.022, rise=.17*H, seed=40+i, near=4.)
    k = 300; yy = np.sort(g.uniform(-33, 34, k)); ft = np.array([GO+(SLAM-GO)*((y+35)/70)**(1/2.15) for y in yy]); sd = np.sign(g.normal(size=k)); add(T, "KG_wake", np.stack([-5+sd*g.uniform(.6, 3., k), yy, g.uniform(.3, 1.2, k)], -1), np.stack([sd*g.uniform(.04, .26, k), g.uniform(.05, .5, k), g.uniform(.05, .26, k)], -1), ft, g.uniform(34, 62, k), g.uniform(.8, 1.6, k), g.uniform(4., 7.5, k), "dust", day=False, albedo=(.50, .47, .47), density=.34, drag=.07, rise=.012, ground=0., near=3.5)
    n0 = dict(day=False, albedo=(.58, .56, .58), gate_free=False); ring(T, "KG_ringslam", D8, SLAM, 520, 1.7, 1.5, 40., density=.34, **n0); ring(T, "KG_ringhit", TIP, HIT, 1000, 1.5, 2.0, 46., (24, 42), density=.40, sun_color=(.86, .80, .80), sun_energy=7., sky=(.05, .055, .085), line=(E8+FDIR*2, E8+FDIR*17.5), **n0)
    n = 480; w = g.uniform(.5, 17.8, n); a = g.uniform(0, 2*pi, n); e = g.uniform(-.1, 1., n); sp = .14+.66*g.random(n)**1.3; add(T, "KG_fireball", E8+np.outer(w, FDIR)+[0, 0, 2.4], np.stack([sp*np.cos(a), sp*np.sin(a), .06+.40*e*sp/.3], -1)+FDIR*.05, BURST-3+g.uniform(0, 4, n), g.uniform(24, 50, n), g.uniform(2.8, 5., n), g.uniform(9, 16, n), "smoke", day=False, albedo=(.24, .22, .24), density=.82, sun_color=(1., .74, .52), sun_energy=8., sky=(.07, .065, .075), glow=(1.35, 1.35, 1.35), glow_time=1.8, drag=.07, rise=.05, near=5.)
def wake(T, wt):
    """the wave of waking lands: spray over every sea, over the front edge too, one dark cough out of every volcano"""
    g = np.random.default_rng(311); P, V, B = [], [], []
    for q in SQ:
        if code(q) == "O":
            n = 34; x, y = g.uniform(-4.4, 4.4, (2, n)); e = q[1] == "1"; P.append(sq(q)+np.stack([x, np.where(g.random(n) < .5, -4.7, y) if e else y, .7+0*x], -1)); V.append(np.stack([g.normal(0, .05, n), g.normal(-.10 if e else 0, .05, n), g.uniform(.16, .46, n)], -1)); B.append(wt(sq(q))+(5-y)/10*3.1+g.uniform(0, 2, n))
    P, V, B = (np.concatenate(k) for k in (P, V, B)); n = len(P); add(T, "KG_wkspray", P, V, B, np.clip(1800-B, 8, 24), g.uniform(.5, .9, n), g.uniform(2.0, 3.6, n), "snow", day=True, albedo=(.93, .95, .97), density=.42, drag=.06, near=3.)
    for q in SQ:
        if code(q) != "V" or var(q) != "p" or q == "d4": continue
        n = 60; a = g.uniform(0, 2*pi, n); b = wt(sq(q))+g.uniform(0, 7, n); add(T, "KG_wkcough_"+q, crater(T, q)+np.stack([.2*np.cos(a), .2*np.sin(a), 0*a], -1), np.stack([g.normal(0, .07, n), g.normal(0, .07, n), g.uniform(.25, .85, n)], -1), b, np.clip(1800-b, 8, 34), g.uniform(.6, 1.1, n), g.uniform(2.4, 4.4, n), "smoke", day=True, albedo=(.20, .17, .17), density=.80, glow=(1.3, 1.3, 1.3), glow_time=2., drag=.05, rise=.03, seed=ord(q[0]), near=3.)
