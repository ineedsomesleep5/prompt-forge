"""ARMY: everybody who is not a hero. Data: publish/ARMY.blend (collections ARMY_SOL, ARMY_SPEAR, ARMY_FLAG), core/army_layout.npz (work/ARMY/layout.py), core/army_meta.json.
Everything is instanced by geometry nodes on fixed points; sway, spear and banner motion are functions of path.tw(f) through S.clock. Same picture from any section."""
import bpy, json, math, os
import numpy as np
from mathutils import Vector, Matrix
from common import P
RANGE = (1, 864)
B8 = 815      # from here the world runs at real speed: everybody moves. Before that only levels 0-1 do (a moving instance costs .65 ms per frame, a still one nothing)
TABLE = (2.6, 9., 24.)      # metres from the closest camera pass: level 0 | 1 | 2 | 3
def sm(a, b, f): t = min(max((f - a) / (b - a), 0.), 1.); return t * t * (3 - 2 * t)
def breathe(f):
    """extra seconds for the crowd only: while the world stands almost still, weight still shifts and spear tips still sway (film time, eased, never backwards)"""
    return 2.6 * (.5 * sm(130, 330, f) + .5 * (min(max((f - 130) / 200, 0.), 1.))) + 2.6 * (.5 * sm(610, 812, f) + .5 * (min(max((f - 610) / 202, 0.), 1.)))
def eul(d, turn):
    """euler XYZ that turns +Z onto d after a turn about Z"""
    if turn > 50:       # cloth on a back pole: hangs to leeward (+Y)
        z = Vector(d).normalized(); y = Vector((0, 1, 0)); y = (y - z * y.dot(z)).normalized(); return (Matrix((y.cross(z), y, z)).transposed() @ Matrix.Rotation(turn - 100, 3, 'Z')).to_euler()
    return (Vector(d).to_track_quat('Z', 'Y').to_matrix() @ Matrix.Rotation(turn, 3, 'Z')).to_euler()
def points(S, name, co, attrs):
    me = bpy.data.meshes.new(name); me.vertices.add(len(co)); me.vertices.foreach_set('co', np.asarray(co, np.float32).ravel())
    for k, v in attrs.items():
        v = np.asarray(v); vec = v.ndim == 2; a = me.attributes.new(k, 'FLOAT_VECTOR' if vec else 'INT' if v.dtype.kind == 'i' else 'FLOAT', 'POINT'); a.data.foreach_set('vector' if vec else 'value', (v.astype(np.int32) if v.dtype.kind == 'i' else v.astype(np.float32)).ravel())
    me.update(); o = bpy.data.objects.new(name, me); S.scene.collection.objects.link(o); return o
def tree(S, name, coll, moving=True, flutter=False):
    """Instance on points. pos = point + sway*off - (rotation*z)*b ; rotation = sway * extra(spear) * rot ; attributes off b rot scl idx ph amp frq ext"""
    g = bpy.data.node_groups.new(name, 'GeometryNodeTree'); g.interface.new_socket("Geometry", in_out='INPUT', socket_type='NodeSocketGeometry'); g.interface.new_socket("Geometry", in_out='OUTPUT', socket_type='NodeSocketGeometry'); N, L = g.nodes, g.links
    def n(t, **k):
        q = N.new(t)
        for a, v in k.items(): setattr(q, a, v)
        return q
    def at(nm, ty='FLOAT'): q = n('GeometryNodeInputNamedAttribute', data_type=ty); q.inputs['Name'].default_value = nm; return next(o for o in q.outputs if o.enabled and o.name == 'Attribute')
    def m(op, a, b=None, c=None):
        q = n('ShaderNodeMath', operation=op)
        for i, v in enumerate((a, b, c)):
            if v is None: continue
            if isinstance(v, (int, float)): q.inputs[i].default_value = v
            else: L.new(v, q.inputs[i])
        return q.outputs[0]
    def vm(op, a, b=None, scale=None):
        q = n('ShaderNodeVectorMath', operation=op); L.new(a, q.inputs[0])
        if b is not None: L.new(b, q.inputs[1])
        if scale is not None: L.new(scale, q.inputs['Scale'])
        return q.outputs[0]
    if moving: ck = S.clock(g, lambda f: S.tw(f) + breathe(f)); t = ck.outputs[0] if hasattr(ck, 'outputs') else ck
    else: q = n('ShaderNodeValue'); q.outputs[0].default_value = S.tw(B8 - 1) + breathe(B8 - 1); t = q.outputs[0]      # frozen exactly where the moving copy takes over
    ph, amp, frq, ext = at('ph'), at('amp'), at('frq'), at('ext'); w = m('MULTIPLY_ADD', t, frq, ph)
    def sway(k, a1, a2, extra=None):
        s1 = m('SINE', m('MULTIPLY', w, k)); s2 = m('SINE', m('MULTIPLY_ADD', w, k * .73, 1.3)); s3 = m('SINE', m('MULTIPLY_ADD', w, k * 2.3, 2.1))
        x = m('MULTIPLY', m('MULTIPLY_ADD', s3, .3, s1), m('MULTIPLY', amp if extra is None else extra, a1)); y = m('MULTIPLY', m('MULTIPLY_ADD', s3, -.3, s2), m('MULTIPLY', amp if extra is None else extra, a2))
        c = n('ShaderNodeCombineXYZ'); L.new(x, c.inputs[0]); L.new(y, c.inputs[1]); e = n('FunctionNodeEulerToRotation'); L.new(c.outputs[0], e.inputs[0]); return e.outputs[0]
    sw = sway(1., .010, .014); sx = sway(1.31, 1., .8, ext)
    def rr(a, b): q = n('FunctionNodeRotateRotation'); q.rotation_space = 'GLOBAL'; L.new(a, q.inputs[0]); L.new(b, q.inputs[1]); return q.outputs[0]      # a then b
    e = n('FunctionNodeEulerToRotation'); L.new(at('rot', 'FLOAT_VECTOR'), e.inputs[0]); ro = rr(rr(e.outputs[0], sx), sw)
    def rv(v, r_): q = n('FunctionNodeRotateVector'); q.inputs[0].default_value = (0, 0, 1); (L.new(v, q.inputs[0]) if v is not None else 0); L.new(r_, q.inputs[1]); return q.outputs[0]
    off = at('off', 'FLOAT_VECTOR'); move = vm('SUBTRACT', rv(off, sw), vm('SCALE', rv(None, ro), scale=at('b')))
    sp = n('GeometryNodeSetPosition'); L.new(move, sp.inputs['Offset']); gi, go = n('NodeGroupInput'), n('NodeGroupOutput'); L.new(gi.outputs[0], sp.inputs['Geometry'])
    ci = n('GeometryNodeCollectionInfo'); ci.inputs['Collection'].default_value = coll; ci.inputs['Separate Children'].default_value = True; ci.inputs['Reset Children'].default_value = True
    ip = n('GeometryNodeInstanceOnPoints'); L.new(sp.outputs[0], ip.inputs['Points']); L.new(ci.outputs[0], ip.inputs['Instance']); ip.inputs['Pick Instance'].default_value = True; L.new(at('idx', 'INT'), ip.inputs['Instance Index']); L.new(ro, ip.inputs['Rotation']); L.new(at('scl'), ip.inputs['Scale']); 
    if not flutter: L.new(ip.outputs[0], go.inputs[0]); return g
    # war banners: waves run through the cloth from the pole to the free edge (rco.y), none at the top bar
    rl = n('GeometryNodeRealizeInstances'); L.new(ip.outputs[0], rl.inputs[0]); q = n('ShaderNodeSeparateXYZ'); L.new(at('rco', 'FLOAT_VECTOR'), q.inputs[0]); u = m('MAXIMUM', m('SUBTRACT', q.outputs[1], .035), 0.); h = m('MULTIPLY', m('SUBTRACT', 5.09, q.outputs[2]), 1.6); q2 = n('ShaderNodeClamp'); L.new(h, q2.inputs[0]); top = q2.outputs[0]
    def wave(ku, kz, w_, p_): return m('SINE', m('ADD', m('MULTIPLY_ADD', u, ku, m('MULTIPLY', q.outputs[2], kz)), m('MULTIPLY_ADD', t, -w_, m('MULTIPLY_ADD', at('ph'), p_, p_))))
    a = m('MULTIPLY', m('MULTIPLY', u, top), .17); x = m('MULTIPLY', a, m('ADD', wave(7.5, 1.3, 11., 1.), m('MULTIPLY', wave(15., -2.6, 23., 2.3), .35))); y = m('MULTIPLY', m('MULTIPLY', a, .45), wave(5., 3.1, 8.5, 1.7)); z = m('MULTIPLY', m('MULTIPLY', a, .5), wave(4., -.8, 6.5, .6)); c = n('ShaderNodeCombineXYZ'); [L.new(v, c.inputs[i]) for i, v in enumerate((x, y, z))]
    s2 = n('GeometryNodeSetPosition'); L.new(rl.outputs[0], s2.inputs['Geometry']); L.new(c.outputs[0], s2.inputs['Offset']); L.new(s2.outputs[0], go.inputs[0]); return g
def weights(f, F):
    """Catmull-Rom weights of the key poses at film frame f"""
    n = len(F); u = float(np.interp(f, F, range(n))); i = min(int(u), n - 2); t = u - i; w = np.zeros(n); c = (-.5 * t + t * t - .5 * t ** 3, 1 - 2.5 * t * t + 1.5 * t ** 3, .5 * t + 2 * t * t - 1.5 * t ** 3, -.5 * t * t + .5 * t ** 3)
    for k, v in zip((i - 1, i, i + 1, i + 2), c): w[min(max(k, 0), n - 1)] += v
    return w
def actors(S, lib):
    """men near the lens who move: one real mesh each, key poses in the attributes p1.., blended by keyed weights; the spear is a rigid object on the same weights"""
    if not S.needs(150, 330): return
    A = json.load(open(P(FILES[3]))); c = S.asset(lib, "ARMY_ACT"); cp = S.asset(lib, "ARMY_SPEAR"); SP_ = {o.name.split(".")[0]: o for o in cp.objects}
    for q, a in enumerate(A):
        src = next(o for o in c.objects if o.name.split(".")[0] == "ACT_" + a["name"]); o = bpy.data.objects.new("ARMY_" + a["name"], src.data); S.scene.collection.objects.link(o); o.location = (*a["at"], a["z"]); o.rotation_euler[2] = a["yaw"]; o["rnd"] = .37 + .21 * q; o["dk"] = 0.; n = len(a["keys"])
        g = bpy.data.node_groups.new("ARMY_act_" + a["name"], 'GeometryNodeTree'); g.interface.new_socket("Geometry", in_out='INPUT', socket_type='NodeSocketGeometry'); g.interface.new_socket("Geometry", in_out='OUTPUT', socket_type='NodeSocketGeometry'); N, L = g.nodes, g.links; acc = None
        for j in range(n):
            if j: v = N.new('GeometryNodeInputNamedAttribute'); v.data_type = 'FLOAT_VECTOR'; v.inputs['Name'].default_value = f"p{j}"; v = next(x for x in v.outputs if x.enabled and x.name == 'Attribute')
            else: v = N.new('GeometryNodeInputPosition').outputs[0]
            ck = S.clock(g, (lambda f, j=j: float(weights(f, a["f"])[j]))); ck = ck.outputs[0] if hasattr(ck, 'outputs') else ck; m = N.new('ShaderNodeVectorMath'); m.operation = 'SCALE'; L.new(v, m.inputs[0]); L.new(ck, m.inputs['Scale']); m = m.outputs[0]
            if acc is not None: t = N.new('ShaderNodeVectorMath'); L.new(acc, t.inputs[0]); L.new(m, t.inputs[1]); m = t.outputs[0]
            acc = m
        s = N.new('GeometryNodeSetPosition'); L.new(acc, s.inputs['Position']); gi, go = N.new('NodeGroupInput'), N.new('NodeGroupOutput'); L.new(gi.outputs[0], s.inputs['Geometry']); L.new(s.outputs[0], go.inputs[0]); o.modifiers.new("act", 'NODES').node_group = g
        K = a["keys"]; G, D, b = np.array([k["grip"] for k in K]), np.array([k["dir"] for k in K]), np.array([k["b"] for k in K]); p = bpy.data.objects.new("ARMY_spear_" + a["name"], SP_[f"AP_{a['spear']:03d}_0"].data); p["rnd"] = .3 + .2 * q; p.parent = o; S.scene.collection.objects.link(p); p.rotation_mode = 'QUATERNION'
        def at(f): w = weights(f, a["f"]); d = Vector(w @ D).normalized(); return Vector(w @ G) - d * float(w @ b), d.to_track_quat('Z', 'Y')
        S.bake(p, "location", lambda f: at(f)[0]); S.bake(p, "rotation_quaternion", lambda f: at(f)[1]); S.show([o, p], 100, 335)
    print("ARMY actors", [a["name"] for a in A])
FILES = ["core/army_layout.npz", "core/army_meta.json", "publish/ARMY.blend", "core/army_actors.json"]
def chosen(S, men, meta):
    """the men (and horses) whose heads really turn: the largest ones in the picture. -> {index: (first frame, last frame, kind)}"""
    out = {}; sol = meta["soldiers"]
    for tag, F, k, n, wmin in (("B", range(168, 312, 6), men[:, 0] < 25.8, 16, .35), ("A", range(684, 792, 9), men[:, 0] >= 60, 22, 2.)):
        i = np.where(k & (np.abs(men[:, 1]) < 24))[0]; m = men[i]; hp = np.array([sol[int(v)]["hat"] for v in m[:, 4]]) * m[:, 3:4]; c, q = np.cos(m[:, 2]), np.sin(m[:, 2]); H = np.c_[m[:, 0] + c * hp[:, 0] - q * hp[:, 1], m[:, 1] + q * hp[:, 0] + c * hp[:, 1], hp[:, 2] + np.array([S.ground_z(float(x), float(y)) for x, y in m[:, :2]])]; sc = np.zeros(len(i)); fb = np.zeros(len(i)); best = np.zeros(len(i))
        for f in F:
            cm = S.cam_at(f); v = H - np.array(cm.loc[:]); z = v @ np.array(cm.fwd[:]); w = 18 / cm.lens; inn = (z > wmin) & (np.abs(v @ np.array(cm.right[:])) < z * w * 1.05) & (np.abs(v @ np.array(cm.up[:])) < z * w * .62); g_ = np.where(inn, np.minimum(1 / np.maximum(z, .01), 1.6), 0); sc += g_; u = g_ > best; fb[u] = f; best[u] = g_[u]
        ride = np.array([sol[int(v)]["pose"][:4] == "RIDE" for v in m[:, 4]]); sc = sc * np.where(ride, 1.8, 1.) * (m[:, 6] > .01)      # amp 0 = measured to the centimetre, stands still
        for j in np.argsort(-sc)[:n]:
            if sc[j] > 0: out[int(i[j])] = (tag, float(fb[j]), bool(ride[j]))
    return out
LIVE = dict(B=(1, 330), A=(470, 864))      # film frames in which a living man is a real object; in sections without them he stands in the group like everybody
def living(S, cs, men, meta, gz, lv, who):
    """one real object each on the shared mesh; the head (hw) and a horse's neck (hh) turn about their joint by keyed angles of the film frame"""
    for i, (tag, f0, ride) in who.items():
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
def dry_skin():
    """near faces of side B: wind-dry skin with soot instead of a wet shine; hair() does the same for the combed hair (two lamp reflections on black read as eyes at f193-205). Only for the front file"""
    m = next(m for m in bpy.data.materials if m.name.split(".")[0] == "ARMY_skin"); T = m.node_tree; b = next(n for n in T.nodes if n.type == "BSDF_PRINCIPLED"); b.inputs["Specular IOR Level"].default_value = .33
    r = b.inputs["Roughness"].links[0].from_node; i = [k for k in r.inputs if k.enabled]; assert r.type == "MIX" and len(i) == 3; i[1].default_value, i[2].default_value = .55, .74
    k = [q for n in T.nodes if n.type == "MATH" for q in n.inputs if q.enabled and not q.is_linked and abs(q.default_value - .65) < 1e-4]; assert len(k) == 1; k[0].default_value = .52
    c = [q for n in T.nodes if n.type == "MIX" for q in n.inputs if q.enabled and q.type == "RGBA" and not q.is_linked and abs(q.default_value[0] - .030) < 1e-4]; assert len(c) == 1; c[0].default_value = (.034, .024, .018, 1.); hair_strands(); print("ARMY dry skin, combed hair", flush=True)
def hair_strands():
    """combed hair instead of polished leather: strands run back to the knot at the nape (0, .056, 1.622), dull, with a broken faint sheen"""
    m = next(m for m in bpy.data.materials if m.name.split(".")[0] == "ARMY_hair"); T = m.node_tree; N, L = T.nodes, T.links; b = next(n for n in N if n.type == "BSDF_PRINCIPLED"); co = next(n for n in N if n.type == "ATTRIBUTE" and n.attribute_name == "rco").outputs["Vector"]
    def M(op, x, y=None):
        n = N.new("ShaderNodeMath"); n.operation = op
        for i, v in enumerate((x, y)):
            if v is None: continue
            if isinstance(v, (int, float)): n.inputs[i].default_value = v
            else: L.new(v, n.inputs[i])
        return n.outputs[0]
    q = N.new("ShaderNodeSeparateXYZ"); L.new(co, q.inputs[0]); w = N.new("ShaderNodeTexNoise"); w.inputs["Scale"].default_value = 24; w.inputs["Detail"].default_value = 2; L.new(co, w.inputs["Vector"]); an = M("ADD", M("ARCTAN2", q.outputs[0], M("SUBTRACT", q.outputs[2], 1.618)), M("MULTIPLY", M("SUBTRACT", w.outputs[0], .5), .16)); h = []
    for k, r, sd in ((26., 9., 0.), (95., 16., 7.)):      # locks and strands
        c = N.new("ShaderNodeCombineXYZ"); L.new(M("MULTIPLY", an, k), c.inputs[0]); L.new(M("MULTIPLY", q.outputs[1], r), c.inputs[1]); c.inputs[2].default_value = sd; t = N.new("ShaderNodeTexNoise"); t.inputs["Scale"].default_value = 1.; t.inputs["Detail"].default_value = 3; L.new(c.outputs[0], t.inputs["Vector"]); h.append(t.outputs[0])
    H = M("ADD", M("MULTIPLY", h[0], .6), M("MULTIPLY", h[1], .4)); u = N.new("ShaderNodeBump"); u.inputs["Strength"].default_value = 1.; u.inputs["Distance"].default_value = .0042; L.new(H, u.inputs["Height"]); L.new(u.outputs[0], b.inputs["Normal"])
    r = N.new("ShaderNodeMapRange"); L.new(H, r.inputs[0]); [setattr(r.inputs[i], "default_value", v) for i, v in ((1, .38), (2, .62), (3, .9), (4, 4.2))]; src = b.inputs["Base Color"].links[0].from_socket; x = N.new("ShaderNodeVectorMath"); x.operation = "SCALE"; L.new(src, x.inputs[0]); L.new(r.outputs[0], x.inputs["Scale"]); L.new(x.outputs[0], b.inputs["Base Color"])
    g = N.new("ShaderNodeMapRange"); L.new(H, g.inputs[0]); [setattr(g.inputs[i], "default_value", v) for i, v in ((1, .35), (2, .65), (3, .78), (4, .52))]; L.new(g.outputs[0], b.inputs["Roughness"]); b.inputs["Specular IOR Level"].default_value = .28
def layout(): d = np.load(P(FILES[0])); return d["men"], d["spears"], d["flags"], json.load(open(P(FILES[1])))
def build(S):
    if S.opt.get("army") == "stage": FILES[:] = [f"work/ARMY/stage/{f.split('/')[-1]}" for f in FILES]      # --set army=stage: ARMY's own tests
    men, sp, fl, meta = layout(); nl = meta["levels"]; ns = meta["spear_levels"]; gz = np.array([S.ground_z(float(x), float(y)) for x, y in men[:, :2]]); out = []
    lib = FILES[2] if S.needs(1, 470) else FILES[2].replace("ARMY.blend", "ARMY_late.blend")      # after f470 only A's side is shown: same names, same indices, a fifth of the memory
    cs = S.asset(lib, "ARMY_SOL"); cp = S.asset(lib, "ARMY_SPEAR"); cf = S.asset(lib, "ARMY_FLAG")
    if S.needs(1, 470): dry_skin()
    d, _ = S.lod(np.c_[men[:, :2], gz + 1.5], .5); lv = np.minimum(np.searchsorted(TABLE, d), nl - 1); T = {}; dk = .9 * np.clip((.85 - np.abs(men[:, 1])) / .35, 0, 1) * (men[:, 0] < 25)      # hats right behind the arrow's point carry little snow: the point must read
    has = "neck" in meta["soldiers"][0]; who = {i: v for i, v in chosen(S, men, meta).items() if S.needs(*LIVE[v[0]])} if has else {}; living(S, cs, men, meta, gz, lv, who); alive = np.zeros(len(men), bool); alive[list(who)] = True
    nearA = np.zeros(len(men), bool); k_ = np.where(men[:, 0] >= 60)[0]; c_ = np.array([S.cam_at(f).loc[:] for f in (690, 715, 740, 760)]); nearA[k_] = np.min([np.hypot(men[k_, 0] - c[0], men[k_, 1] - c[1]) for c in c_], 0) < 21
    def add(kind, coll_, tag, co, at, a, b, mv):
        if len(co) == 0 or b < a or not S.needs(a, b): return
        if (kind, mv) not in T: T[kind, mv] = tree(S, f"ARMY_{kind}_{'mv' if mv else 'st'}", coll_, mv, kind == "flags")
        o = points(S, f"ARMY_{kind}_{tag}_{'mv' if mv else 'st'}{a}", co, at); o.modifiers.new("inst", 'NODES').node_group = T[kind, mv]; S.show([o], a, b)
    V8 = [S.cam_at(f) for f in (B8, 830, 846)]
    def seen8(co):
        """could the picture of B8 (real speed) show this point? wide margin"""
        k = np.zeros(len(co), bool)
        for c in V8: v = np.asarray(co, float) - np.array(c.loc[:]); z = v @ np.array(c.fwd[:]); w = 18 / c.lens * 1.35; k |= (z > 0) & (np.abs(v @ np.array(c.right[:])) < z * w + 3) & (np.abs(v @ np.array(c.up[:])) < z * w * .5625 + 4)
        return k
    def split(kind, coll_, tag, co, at, near, a, b):
        """near ones always move; the rest stands still, those in the picture of B8 only until B8"""
        k8 = seen8(co) if b >= B8 else np.zeros(len(co), bool)
        for t, k, mv, a_, b_ in (("n", near, True, a, b), ("s", ~near & ~k8, False, a, b), ("t", ~near & k8, False, a, min(b, B8 - 1)), ("m", ~near & k8, True, max(a, B8), b)): add(kind, coll_, tag + t, co[k], {n: v[k] for n, v in at.items()}, a_, b_, mv)
    # B's side is behind us after B3, the melee after B5 (fixed film frames)
    for g, k, a, b in (("B", men[:, 0] < 25.8, 1, 330), ("M", (men[:, 0] >= 25.8) & (men[:, 0] < 60), 1, 470), ("A", men[:, 0] >= 60, 1, 864)):
        i = np.where(k & ~alive)[0]; m = men[i]; n = len(i)
        split("men", cs, g, np.c_[m[:, :2], gz[i]], dict(rot=np.c_[m[:, 0] * 0, m[:, 0] * 0, m[:, 2]], scl=m[:, 3], idx=m[:, 4].astype(int) * nl + lv[i], ph=m[:, 5], amp=m[:, 6], frq=m[:, 7], ext=np.zeros(n), off=np.zeros((n, 3)), b=np.zeros(n), rnd=m[:, 8], dk=dk[i]), (lv[i] < 2) | nearA[i], a, b)
        q = np.where(np.isin(sp[:, 11].astype(int), np.where(k)[0]))[0]; s = sp[q]; j = s[:, 11].astype(int); n = len(q); E = np.array([eul(x[5:8], x[10]) for x in s]).reshape(-1, 3); w = np.c_[s[:, :2] + s[:, 2:4], gz[j] + s[:, 4]]
        dd, _ = S.lod(w + s[:, 5:8] * 1., 1.6); ls = np.minimum(np.searchsorted((3.4, 14.), dd), ns - 1); rr = np.random.default_rng(5).random(len(sp))[q]
        split("spears", cp, g, np.c_[s[:, :2], gz[j]], dict(rot=E, scl=np.ones(n), idx=s[:, 9].astype(int) * ns + ls, ph=men[j, 5], amp=men[j, 6] * np.where(alive[j], .2, 1.), frq=men[j, 7], ext=(.012 + .03 * rr ** 2) * np.minimum(men[j, 6] * 4, 1.), off=s[:, 2:5], b=s[:, 8], rnd=rr), (lv[j] < 2) | nearA[j], a, b)
        f = fl[(fl[:, 0] < 25.8) if g == "B" else (fl[:, 0] >= 60) if g == "A" else fl[:, 0] < -999]
        if len(f):
            z = np.array([S.ground_z(float(x), float(y)) for x, y in f[:, :2]]); n = len(f); dd, _ = S.lod(np.c_[f[:, :2], z + 3], 2.)
            split("flags", cf, g, np.c_[f[:, :2], z], dict(rot=np.c_[f[:, 6], f[:, 7], f[:, 2]], scl=f[:, 3], idx=f[:, 4].astype(int), ph=f[:, 5], amp=np.full(n, .6), frq=np.full(n, 2.2), ext=np.zeros(n), off=np.zeros((n, 3)), b=np.zeros(n), rnd=f[:, 5] / 6.3), dd < 9, a, b)
    actors(S, lib)
    print("ARMY men per level", [int((lv == k).sum()) for k in range(4)], "spears", len(sp), "flags", len(fl), flush=True)
