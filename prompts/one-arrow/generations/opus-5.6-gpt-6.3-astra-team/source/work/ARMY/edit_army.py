exec(open('work/ARMY/edit_r2.py',encoding='utf8').read().split("ed('work/ARMY/soldier.py'")[0])
ed('work/ARMY/army_next.py',[
 ("def eul(d, turn):",'''def sm(a, b, f): t = min(max((f - a) / (b - a), 0.), 1.); return t * t * (3 - 2 * t)
def breathe(f):
    """extra seconds for the crowd only: while the world stands almost still, weight still shifts and spear tips still sway (film time, eased, never backwards)"""
    return 2.6 * (.5 * sm(130, 330, f) + .5 * (min(max((f - 130) / 200, 0.), 1.))) + 2.6 * (.5 * sm(610, 812, f) + .5 * (min(max((f - 610) / 202, 0.), 1.)))
def eul(d, turn):'''),
 ("if moving: ck = S.clock(g, 'tw')","if moving: ck = S.clock(g, lambda f: S.tw(f) + breathe(f))"),
 ("q.outputs[0].default_value = S.tw(B8 - 1)","q.outputs[0].default_value = S.tw(B8 - 1) + breathe(B8 - 1)"),
 ('def layout(): d =','''def chosen(S, men, meta):
    """the men (and horses) whose heads really turn: the largest ones in the picture. -> {index: (first frame, last frame, kind)}"""
    out = {}; sol = meta["soldiers"]
    for tag, F, k, n, wmin in (("B", range(168, 312, 6), men[:, 0] < 25.8, 16, .35), ("A", range(684, 792, 9), men[:, 0] >= 60, 22, 2.)):
        i = np.where(k & (np.abs(men[:, 1]) < 24))[0]; m = men[i]; hp = np.array([sol[int(v)]["hat"] for v in m[:, 4]]) * m[:, 3:4]; c, q = np.cos(m[:, 2]), np.sin(m[:, 2]); H = np.c_[m[:, 0] + c * hp[:, 0] - q * hp[:, 1], m[:, 1] + q * hp[:, 0] + c * hp[:, 1], hp[:, 2] + np.array([S.ground_z(float(x), float(y)) for x, y in m[:, :2]])]; sc = np.zeros(len(i)); fb = np.zeros(len(i)); best = np.zeros(len(i))
        for f in F:
            cm = S.cam_at(f); v = H - np.array(cm.loc[:]); z = v @ np.array(cm.fwd[:]); w = 18 / cm.lens; inn = (z > wmin) & (np.abs(v @ np.array(cm.right[:])) < z * w * 1.05) & (np.abs(v @ np.array(cm.up[:])) < z * w * .62); g_ = np.where(inn, np.minimum(1 / np.maximum(z, .01), 1.6), 0); sc += g_; u = g_ > best; fb[u] = f; best[u] = g_[u]
        ride = np.array([sol[int(v)]["pose"][:4] == "RIDE" for v in m[:, 4]]); sc = sc * np.where(ride, 1.8, 1.)
        for j in np.argsort(-sc)[:n]:
            if sc[j] > 0: out[int(i[j])] = (tag, float(fb[j]), bool(ride[j]))
    return out
def living(S, cs, men, meta, gz, lv, who):
    """one real object each on the shared mesh; the head (hw) and a horse's neck (hh) turn about their joint by keyed angles of the film frame"""
    for i, (tag, f0, ride) in who.items():
        if not S.needs(*((1, 330) if tag == "B" else (560, 864))): continue
        m = men[i]; s = meta["soldiers"][int(m[4])]; r = np.random.default_rng(9000 + i); l = min(int(lv[i]), 1); src = next(o for o in cs.objects if o.name.split(".")[0] == f"AS_{int(m[4]):03d}_{l}"); o = bpy.data.objects.new(f"ARMY_live_{i}", src.data); S.scene.collection.objects.link(o)
        o.location = (float(m[0]), float(m[1]), float(gz[i])); o.rotation_euler[2] = float(m[2]); o.scale = (float(m[3]),) * 3; o["rnd"] = float(m[8]); o["dk"] = float(.9 * np.clip((.85 - abs(m[1])) / .35, 0, 1) * (m[0] < 25))
        side = -1. if m[1] > 0 else 1.; a = math.radians(r.uniform(9, 24)); n = math.radians(r.uniform(2, 7)); t = r.uniform(0, 14); w = r.random() * 6.28; q = r.uniform(.055, .085)
        if tag == "B": yaw = lambda f, a=a, t=t, f0=f0, side=side: side * a * sm(f0 - 58 + t, f0 - 8 + t, f) - side * .25 * a; nod = lambda f, n=n, t=t, f0=f0: -n * sm(f0 - 64 + t, f0 - 22 + t, f) + .4 * n      # the head comes up and turns towards the lane as the arrow arrives
        else: yaw = lambda f, a=a, w=w, q=q: .62 * a * math.sin(f * q * .55 + w) + .25 * a * math.sin(f * q * 1.3 + 2 * w); nod = lambda f, n=n, w=w, q=q: .7 * n * math.sin(f * q * .8 + 1.7 * w)
        g = bpy.data.node_groups.new(f"ARMY_live_{i}", 'GeometryNodeTree'); g.interface.new_socket("Geometry", in_out='INPUT', socket_type='NodeSocketGeometry'); g.interface.new_socket("Geometry", in_out='OUTPUT', socket_type='NodeSocketGeometry'); N, L = g.nodes, g.links; P0 = N.new('GeometryNodeInputPosition').outputs[0]
        def turn(P_, name, cen, axis, fn):
            v = N.new('GeometryNodeInputNamedAttribute'); v.data_type = 'FLOAT'; v.inputs['Name'].default_value = name; v = next(x for x in v.outputs if x.enabled and x.name == 'Attribute'); ck = S.clock(g, fn); ck = ck.outputs[0] if hasattr(ck, 'outputs') else ck; mu = N.new('ShaderNodeMath'); mu.operation = 'MULTIPLY'; L.new(v, mu.inputs[0]); L.new(ck, mu.inputs[1])
            ro = N.new('ShaderNodeVectorRotate'); ro.rotation_type = 'AXIS_ANGLE'; L.new(P_, ro.inputs['Vector']); ro.inputs['Center'].default_value = cen; ro.inputs['Axis'].default_value = axis; L.new(mu.outputs[0], ro.inputs['Angle']); return ro.outputs[0]
        nk = s["neck"]; X = turn(P0, "hw", nk["p"], nk["y"], nod); X = turn(X, "hw", nk["p"], nk["z"], yaw)
        if ride: hq = r.uniform(.07, .11); X = turn(X, "hh", (.42, 0, 1.16), (0, 1, 0), lambda f, w=w, hq=hq: math.radians(6.5) * math.sin(f * hq + w) + math.radians(3) * math.sin(f * hq * 2.3 + 1)); X = turn(X, "hh", (.42, 0, 1.16), (0, 0, 1), lambda f, w=w, hq=hq: math.radians(11) * math.sin(f * hq * .6 + 2 * w))
        sp = N.new('GeometryNodeSetPosition'); L.new(X, sp.inputs['Position']); gi, go = N.new('NodeGroupInput'), N.new('NodeGroupOutput'); L.new(gi.outputs[0], sp.inputs['Geometry']); L.new(sp.outputs[0], go.inputs[0]); o.modifiers.new("live", 'NODES').node_group = g; S.show([o], *((1, 330) if tag == "B" else (1, 864)))
    print("ARMY living heads", len(who), "horses", sum(x[2] for x in who.values()), flush=True)
def layout(): d ='''),
 ("    def add(kind, coll_, tag, co, at, a, b, mv):",'''    has = "neck" in meta["soldiers"][0]; who = chosen(S, men, meta) if has else {}; living(S, cs, men, meta, gz, lv, who); alive = np.zeros(len(men), bool); alive[list(who)] = True
    nearA = np.zeros(len(men), bool); k_ = np.where(men[:, 0] >= 60)[0]; c_ = np.array([S.cam_at(f).loc[:] for f in (690, 715, 740, 760)]); nearA[k_] = np.min([np.hypot(men[k_, 0] - c[0], men[k_, 1] - c[1]) for c in c_], 0) < 21
    def add(kind, coll_, tag, co, at, a, b, mv):'''),
 ("i = np.where(k)[0]; m = men[i]; n = len(i)","i = np.where(k & ~alive)[0]; m = men[i]; n = len(i)"),
 ("dk=dk[i]), lv[i] < 2, a, b)","dk=dk[i]), (lv[i] < 2) | nearA[i], a, b)"),
 ("q = np.where(np.isin(sp[:, 11].astype(int), i))[0]","q = np.where(np.isin(sp[:, 11].astype(int), np.where(k)[0]))[0]"),
 ("amp=men[j, 6], frq=men[j, 7], ext=.012 + .03 * rr ** 2","amp=men[j, 6] * np.where(alive[j], .2, 1.), frq=men[j, 7], ext=.012 + .03 * rr ** 2"),
 ("rnd=rr), lv[j] < 2, a, b)","rnd=rr), (lv[j] < 2) | nearA[j], a, b)"),
])
ed('work/ARMY/B3_next.py',[
 ("def grains(S):",'''def steam(S, A):
    """warm breath of hundreds of men: thin torn layers that hang over the hats and catch the fire behind them"""
    r = np.random.default_rng(311); n = 74; X = r.uniform(9, 44, n); Y = r.normal(0, 1, n) * np.interp(X, [9, 25, 44], [4.5, 7., 11.]); Z = np.array([float(S.ground_z(float(x), float(y))) for x, y in zip(X, Y)]) + r.uniform(1.72, 2.75, n); sc = r.uniform(.55, 1.5, n) * np.interp(X, [9, 25, 44], [.75, 1., 1.5]); P = np.c_[X, Y, Z]
    C = np.array([S.cam_at(f).loc for f in range(150, 335)]); d = np.array([np.linalg.norm(C - p, axis=1).min() for p in P]); k = d > sc * 1.25 + .5
    c = bpy.data.collections.new("ARMY_steamcard"); src = card(S).objects[0]; me = src.data.copy(); me.name = "ARMY_steam"; m = breath_mat(S).copy(); m.name = "ARMY_steam"; me.materials.clear(); me.materials.append(m); o = src.copy(); o.data = me; o.name = "ARMY_steam"; c.objects.link(o); STEAM(m)
    q = A.points(S, "B3_steam", P[k], dict(rot=np.c_[r.uniform(-.3, .3, n), r.uniform(-.15, .15, n), r.uniform(-.3, .3, n)][k], scl=sc[k], idx=np.zeros(k.sum(), int), ph=r.random(n)[k] * 6, amp=np.zeros(k.sum()), frq=np.ones(k.sum()), ext=np.zeros(k.sum()), off=np.zeros((k.sum(), 3)), b=np.zeros(k.sum()), rnd=r.random(n)[k])); q.modifiers.new("inst", 'NODES').node_group = A.tree(S, "B3_steam", c, False); S.show([q], 150, 335); print("B3 steam", int(k.sum()))
def STEAM(m):
    """the same torn cloud, a third as dense"""
    N, L = m.node_tree.nodes, m.node_tree.links; o = next(n for n in N if n.type == 'OUTPUT_MATERIAL'); mx = o.inputs[0].links[0].from_node; s = mx.inputs[0]; q = N.new('ShaderNodeMath'); q.operation = 'MULTIPLY'; q.inputs[1].default_value = .34
    if s.links: L.new(s.links[0].from_socket, q.inputs[0]); L.new(q.outputs[0], s)
def slide(S, A):
    """the snow on two hats lets go: clods and dust pour over the rim, slowly like everything else"""
    men, sp, fl, meta = A.layout(); r = np.random.default_rng(23); P0, V, T0, sz = [], [], [], []
    for x0, sd, f0 in ((13.4, 1, 205), (17.9, -1, 236)):
        c = [m for m in men if abs(m[0] - x0) < 1.1 and .45 < m[1] * sd < 1.25 and meta["soldiers"][int(m[4])]["outfit"]["hat"] not in ("helm", "none")]
        if not c: print("slide: nobody at", x0); continue
        m = min(c, key=lambda m: abs(m[0] - x0) + abs(abs(m[1]) - .75)); s = meta["soldiers"][int(m[4])]; h = np.array(s["hat"]) * m[3]; co, q = math.cos(m[2]), math.sin(m[2]); C = np.array([m[0] + co * h[0] - q * h[1], m[1] + q * h[0] + co * h[1], float(S.ground_z(float(m[0]), float(m[1]))) + h[2]]); n = 2600; a = math.pi - sd * .5 + r.normal(0, .36, n); R = .215 - .05 * r.random(n) ** 2
        P0.append(np.stack([C[0] + R * np.cos(a), C[1] + R * np.sin(a), C[2] + .010 + .012 * r.random(n)], 1)); T0.append(f0 + 26 * r.random(n) ** 1.4 + 9 * np.abs(a - math.pi + sd * .5)); u = r.uniform(.02, .10, n); V.append(np.stack([u * np.cos(a), u * np.sin(a), -r.uniform(.00, .05, n)], 1)); sz.append(.0009 + .0052 * r.random(n) ** 7); print("slide: hat", s["outfit"]["hat"], "at", C.round(2), "from f", f0)
    if not P0: return
    P0, V, T0, sz = np.concatenate(P0), np.concatenate(V), np.concatenate(T0), np.concatenate(sz); g = bpy.data.node_groups.new("B3_slide", 'GeometryNodeTree'); g.interface.new_socket("Geometry", in_out='INPUT', socket_type='NodeSocketGeometry'); g.interface.new_socket("Geometry", in_out='OUTPUT', socket_type='NodeSocketGeometry'); N, L = g.nodes, g.links
    def at(nm, ty='FLOAT'): q = N.new('GeometryNodeInputNamedAttribute'); q.data_type = ty; q.inputs['Name'].default_value = nm; return next(o for o in q.outputs if o.enabled and o.name == 'Attribute')
    def M(op, a, b=None):
        q = N.new('ShaderNodeMath'); q.operation = op
        for i, v in enumerate((a, b)):
            if v is None: continue
            if isinstance(v, (int, float)): q.inputs[i].default_value = v
            else: L.new(v, q.inputs[i])
        return q.outputs[0]
    ck = S.clock(g, 'f'); ck = ck.outputs[0] if hasattr(ck, 'outputs') else ck; t = M('MULTIPLY', M('MAXIMUM', M('SUBTRACT', ck, at('t0')), 0.), 1 / 24.); sc = N.new('ShaderNodeVectorMath'); sc.operation = 'SCALE'; L.new(at('vel', 'FLOAT_VECTOR'), sc.inputs[0]); L.new(t, sc.inputs['Scale']); fall = N.new('ShaderNodeCombineXYZ'); L.new(M('MULTIPLY', M('MULTIPLY', t, t), -.075), fall.inputs[2]); ad = N.new('ShaderNodeVectorMath'); L.new(sc.outputs[0], ad.inputs[0]); L.new(fall.outputs[0], ad.inputs[1])
    sp_ = N.new('GeometryNodeSetPosition'); L.new(ad.outputs[0], sp_.inputs['Offset']); gi, go = N.new('NodeGroupInput'), N.new('NodeGroupOutput'); L.new(gi.outputs[0], sp_.inputs['Geometry']); m2p = N.new('GeometryNodeMeshToPoints'); L.new(sp_.outputs[0], m2p.inputs['Mesh']); L.new(M('MULTIPLY', at('sz'), M('GREATER_THAN', t, 0.)), m2p.inputs['Radius']); s_ = N.new('GeometryNodeSetMaterial'); L.new(m2p.outputs[0], s_.inputs['Geometry']); grains(S); s_.inputs['Material'].default_value = bpy.data.materials["B3_grain"]; L.new(s_.outputs[0], go.inputs[0])
    o = A.points(S, "B3_slide", P0, dict(t0=T0, vel=V, sz=sz)); o.modifiers.new("d", 'NODES').node_group = g; S.show([o], 195, 335)
def grains(S):'''),
 ("    if S.needs(160, 335): dust(S, A)","    if S.needs(160, 335): dust(S, A); steam(S, A); slide(S, A)"),
])
