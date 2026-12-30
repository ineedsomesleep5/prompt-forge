"""POSE: what the soldiers wear. VAR[(side, n)] = colours and choice of parts; colours are dry linear values."""
import bpy, math, random
from mathutils import Vector, Matrix
import samurai as SM
IND, IND2, NAVY, GREY = (.030, .048, .085), (.055, .075, .110), (.012, .017, .030), (.085, .082, .075)
RED, RUST, BRICK, OCHRE, HEMP, BROWN, DARK, BONE = (.105, .016, .011), (.085, .034, .017), (.13, .035, .02), (.16, .095, .035), (.17, .13, .085), (.060, .036, .022), (.016, .014, .013), (.24, .20, .145)
VAR = {
 ("A", 1): dict(lac=(.0050, .0050, .0056), lace=IND, robe=NAVY, hakama=IND, hemp=IND2, glove=BROWN, sash=GREY, sode="LR", cloth="A", crest="disc"),
 ("A", 2): dict(lac=(.030, .017, .011), lace=(.030, .034, .040), robe=GREY, hakama=NAVY, hemp=IND, glove=DARK, sash=HEMP, sode="L", fuki=0, cloth="A", crest=None),
 ("A", 3): dict(lac=(.0060, .0052, .0048), lace=HEMP, robe=HEMP, hakama=(.045, .050, .058), hemp=NAVY, glove=BROWN, sash=IND, sode="", lames=4, cloth="A", crest="bar"),
 ("A", 4): dict(lac=(.0058, .0064, .0066), lace=(.020, .030, .060), robe=(.050, .046, .042), hakama=(.018, .024, .040), hemp=(.040, .055, .080), glove=(.045, .028, .018), sash=BROWN, sode="LR", cloth="A", crest="plate"),
 ("A", 5): dict(lac=(.040, .030, .024), lace=NAVY, robe=IND2, hakama=GREY, hemp=GREY, glove=DARK, sash=NAVY, sode="R", fuki=0, lames=4, cloth="A", crest=None),
 ("A", 6): dict(lac=(.0055, .0048, .0046), lace=(.10, .080, .052), robe=IND, hakama=(.026, .036, .058), hemp=NAVY, glove=BROWN, sash=BROWN, sode="LR", cloth="A", crest="bar"),
 ("B", 1): dict(lac=(.070, .020, .012), lace=(.022, .017, .014), robe=HEMP, hakama=RUST, hemp=BROWN, glove=BROWN, sash=DARK, mask=(.030, .012, .009), sode="LR", cloth="A", crest="disc"),
 ("B", 2): dict(lac=(.0068, .0054, .0050), lace=RED, robe=BROWN, hakama=(.050, .020, .015), hemp=RUST, glove=DARK, sash=HEMP, mask=(.012, .010, .009), sode="R", fuki=0, cloth="A", crest=None),
 ("B", 3): dict(lac=(.050, .026, .015), lace=HEMP, robe=(.044, .031, .023), hakama=BROWN, hemp=HEMP, glove=BROWN, sash=(.060, .034, .022), mask=(.060, .020, .012), sode="", lames=4, cloth="A", crest="bar"),
 ("B", 4): dict(lac=(.048, .0085, .0062), lace=(.030, .022, .018), robe=(.055, .040, .030), hakama=(.075, .024, .017), hemp=(.060, .032, .020), glove=(.050, .024, .015), sash=DARK, mask=(.075, .010, .006), sode="LR", cloth="A", crest="leaf"),
 ("B", 5): dict(lac=(.0085, .0060, .0052), lace=BRICK, robe=RUST, hakama=DARK, hemp=BROWN, glove=DARK, sash=OCHRE, mask=(.040, .024, .016), sode="L", cloth="A", crest="disc"),
 ("B", 6): dict(lac=(.026, .018, .014), lace=(.080, .058, .036), robe=(.10, .075, .050), hakama=(.058, .023, .016), hemp=DARK, glove=BROWN, sash=BROWN, mask=(.018, .010, .008), sode="", fuki=0, cloth="A", crest=None),
}
def select(c, V, name):
    n = V.get("lames", 5)
    for o in list(c.objects):
        k = o.name.split(".")[0] if not o.name[-2:] in (".L", ".R") else o.name
        kill = any(x in o.name for x in ("_crest", "_horn", "_tail", "moustache", "_back_tassel"))
        if not V.get("fuki", 1) and "fukigaeshi" in o.name: kill = True
        if "_sode" in o.name and not any(f".{s}" in o.name for s in V["sode"]): kill = True
        for i in range(n + 1, 6):
            if f"_lame{i}" in o.name: kill = True
        if "agemaki" in o.name and name[-1] in "2468": kill = True
        if kill: bpy.data.objects.remove(o)
def _lits(m):
    """colour literals of a material in a stable order: value -> sockets"""
    r = {}
    for n in m.node_tree.nodes:
        for s in n.inputs:
            if s.type == 'RGBA' and not s.is_linked and s.enabled and n.type != 'BSDF_PRINCIPLED':
                v = tuple(round(x, 4) for x in s.default_value[:3])
                if v != (.5, .5, .5): r.setdefault(v, []).append(s)
    return r
def tint(m, col, idx, hsv=0.):
    L = _lits(m); ks = list(L); ref = max(ks[0]); rnd = random.Random(m.name + str(col)).uniform(.88, 1.12)
    for i in idx:
        if i < len(ks):
            g = max(ks[i]) / ref; g = g ** .75
            for s in L[ks[i]]: s.default_value = tuple(min(.8, x * g * rnd) for x in col) + (1,)
def dry(m, kind):
    """ONE STRIKE's suits were soaking wet: take the water film off. cloth: no coat; lacquer: matter, dusty"""
    t = m.node_tree
    for b in [n for n in t.nodes if n.type == 'BSDF_PRINCIPLED']:
        cw, ro, cr = b.inputs["Coat Weight"], b.inputs["Roughness"], b.inputs["Coat Roughness"]
        def feed(sock, op, k, clamp=True):
            x = t.nodes.new("ShaderNodeMath"); x.operation = op; x.use_clamp = clamp; x.inputs[1].default_value = k
            if sock.is_linked: src = sock.links[0].from_socket; t.links.new(src, x.inputs[0])
            else: x.inputs[0].default_value = sock.default_value
            t.links.new(x.outputs[0], sock)
        if kind == "cloth":
            for l in list(cw.links): t.links.remove(l)
            cw.default_value = 0.; feed(ro, 'ADD', .22)
        else: feed(cw, 'MULTIPLY', .85); feed(cr, 'ADD', .07); feed(ro, 'ADD', .06)
    m["dry"] = 1
CLOTHS = ("silk", "cord", "lace", "stitch", "leather", "cloth", "sash", "hemp", "lining", "thread", "asa", "kikko", "tabi", "straw", "glove", "SILK", "SAGEO")
def dry_all(c):
    """for A and B too: samurai.load(..) then look_soldier.dry_all(coll)"""
    for m in {s.material for o in c.all_objects if hasattr(o, "material_slots") for s in o.material_slots if s.material}:
        if m.node_tree and not m.get("dry") and not m.name.startswith("CLOTH_") and "eye" not in m.name and "STEEL" not in m.name: dry(m, "cloth" if any(k in m.name for k in CLOTHS) else "hard")
def colours(c, V, name):
    seen = set()
    for o in c.all_objects:
        if not hasattr(o, "material_slots"): continue
        for sl in o.material_slots:
            m = sl.material
            if m is None or m in seen or not m.node_tree or m.name.startswith("CLOTH_"): continue
            seen.add(m); n = m.name
            if "lacquer" in n: tint(m, V["lac"], (0, 1))
            elif n.startswith(("KIT_lace", "KIT_cord")): tint(m, V["lace"], (0, 1, 3))
            elif n.startswith(("KABUTO_A_silk", "KABUTO_B_silk", "KABUTO_A_cord", "KABUTO_B_cord")): tint(m, V["lace"] if "knots" not in n and "cord" not in n else V["sash"], (0, 1, 2, 4))
            elif "SLEEVES_hemp" in n or "SLEEVES_lining" in n: tint(m, V["hemp"], (0, 1, 2, 3))
            elif "LEGS_asa" in n or "LEGS_kikko" in n: tint(m, V["hemp"], (0, 1, 2, 3))
            elif "LEGS_tabi" in n: tint(m, V.get("tabi", (.030, .030, .034)), (0, 1, 2))
            elif "HANDS_glove" in n: tint(m, V["glove"], (0, 1, 2, 3, 4))
            elif "KIT_sash" in n: tint(m, V["sash"], (0, 1, 2))
            elif "KIT_cloth" in n: tint(m, V["robe"], (0, 1, 2))
            elif "MASK_oni" in n and V.get("mask"): tint(m, V["mask"], (0, 1, 2))
            elif n.startswith("KATANA") and ("SILK" in n or "SAGEO" in n): tint(m, V["sash"], (0,))
    dry_all(c)
def cloth_mats(CM, V, name):
    q = lambda c, k=.55: tuple(x * k for x in c) + (1,); f = lambda c: tuple(c) + (1,); h = V["hakama"]; n = "CLOTH_" + name + "_"
    s = CM.cloth(n + "sash", f(V["sash"]), q(V["sash"]), trans=.03, thread=.0010)
    return dict(collar=CM.cloth(n + "collar", f(tuple(min(.35, x * 1.8 + .02) for x in V["robe"])), trans=.03, thread=.0007), robe=CM.cloth(n + "robe", f(V["robe"]), q(V["robe"]), trans=.03, thread=.0008),
        trousers=CM.cloth(n + "trousers", f(h), q(h), trans=.02, thread=.0009, **(dict(stripe=.0045, stripe_col=tuple(min(.5, x * 1.8) for x in h) + (1,)) if name[-1] in "13" and max(h) < .06 else {})), tailA=s, sash1=s, sash2=s, fray=CM.thread_mat(n + "fray", f(tuple(x * .8 for x in h))))
def open_left(c, rig, k):
    """an open left hand: the right one mirrored (it has the opening shape keys)"""
    for o in [o for o in c.objects if o.get("hand") == "R" and o.get("part") == "HANDS"]:
        n = o.copy(); n.data = o.data.copy(); c.objects.link(n); n.name = o.name.replace("_R_", "_Lopen_"); n["hand"] = "L"; n.parent = None
        for kb in n.data.shape_keys.key_blocks: kb.value = {"open1": .85 * k, "open2": .15}.get(kb.name, 0.)
        n.data.transform(Matrix.Translation((0, 0, -.145)) @ Matrix.Scale(-1, 4, (1, 0, 0)), shape_keys=True); n.data.flip_normals(); n.matrix_parent_inverse = Matrix.Identity(4); n.matrix_basis = Matrix.Identity(4); n.matrix_world = Matrix.Identity(4); bpy.context.view_layer.update(); SM.attach(n, rig)
def blade(name, c, rows, mat, bone="sword"):
    """rows: (z, y_edge, y_back, thickness) -> bevelled blade, edge towards -Y"""
    vs, fs = [], []
    for z, a, b, t in rows: m = a + (b - a) * .62; vs += [(0, a, z), (t, m, z), (t * .55, b, z), (-t * .55, b, z), (-t, m, z)]
    for i in range(len(rows) - 1):
        for k in range(5): q = (k + 1) % 5; fs.append((i * 5 + k, i * 5 + q, i * 5 + 5 + q, i * 5 + 5 + k))
    o = SM.mesh(name, vs, fs, c, mat, bone, False); return o
def weapon(c, w, V, name):
    if w not in ("yari", "naginata"): return
    wood = SM.mat("POSE_shaft_" + name, (.050, .022, .013) if name[-1] in "1" else (.10, .062, .034), .42); st = SM.mat("POSE_steel_" + name, (.46, .45, .44), .30, 1); ir = SM.mat("POSE_iron_" + name, (.05, .042, .037), .5, .8)
    r = random.Random(name); L0, L1 = (-1.5, 1.86) if w == "yari" else (-1.0, 1.15); n = 40; ph = r.uniform(0, 6)
    pts = [(.004 * math.sin(3.1 * t + ph) + .0012 * math.sin(17 * t), .005 * math.sin(2.3 * t + ph * 2), t) for t in [L0 + (L1 - L0) * i / n for i in range(n + 1)]]
    a = SM.tube(f"POSE_{name}_shaft", pts, [.0155 + .0012 * math.sin(9 * p[2] + ph) - .0012 * (p[2] - L0) / (L1 - L0) for p in pts], c, wood, "sword", 18)
    e = pts[-1]
    for z0, z1, rr in ((L0 - .03, L0 + .05, .0185), (L1 - .16, L1 - .145, .0185), (L1 - .08, L1 + .02, .0178), (L1 - .30, L1 - .285, .0182)): SM.tube(f"POSE_{name}_ring", [(0, 0, z0), (0, 0, z0 + .003), (0, 0, z1 - .003), (0, 0, z1)], [rr * .9, rr, rr, rr * .9], c, ir, "sword", 20)
    if w == "yari": blade(f"POSE_{name}_blade", c, [(L1, -.007, .007, .006), (L1 + .06, -.008, .008, .007), (L1 + .08, -.015, .015, .0055), (L1 + .16, -.0135, .0135, .005), (L1 + .24, -.0125, .0125, .0045), (L1 + .30, -.007, .007, .003), (L1 + .325, -.0004, .0004, .0004)], st)
    else: blade(f"POSE_{name}_blade", c, [(L1 + .55 * t, -.014 - .010 * t + .055 * t * t * t - .012 * math.sin(t * 3.1), .016 + .055 * t ** 2.2 - .004 * math.sin(t * 3.1), .0045 * (1 - .5 * t)) for t in [i / 24 for i in range(24)]] + [(L1 + .56, .0585, .0600, .0004)], st)
    tie = SM.mat("POSE_tie_" + name, tuple(V["sash"]), .85)           # cloth strip wound under the head
    SM.tube(f"POSE_{name}_wrap", [(0, 0, L1 - .27 + .006 * i) for i in range(20)], [.0172 + .0016 * (i % 3 == 1) for i in range(20)], c, tie, "sword", 18)
def crest(c, rig, kind, V):
    if not kind: return
    m = SM.mat("POSE_crest_" + kind, (.20, .125, .05) if kind not in ("blades", "plate") else (.050, .041, .033), .48 if kind != "plate" else .56, 1); f = Vector((0, -.178, 1.755)); vs, fs = [], []; R = 24
    if kind == "disc": out = [(.042 * math.cos(2 * math.pi * i / R), .042 * math.sin(2 * math.pi * i / R) + .05) for i in range(R)]
    elif kind == "bar": out = [(-.008, 0), (.008, 0)] + [((.074 + (.004 if i % 2 else 0)) * math.sin(math.radians(56 - i * 8)), .010 + (.074 + (.004 if i % 2 else 0)) * math.cos(math.radians(56 - i * 8))) for i in range(15)]      # an open fan
    elif kind == "leaf": w = lambda t: .0065 + .0155 * math.sin(math.pi * min(1, t) ** .75) ** 1.3; T = [i / 14 for i in range(14)]; out = [(w(t) * (1 if t < .8 else max(0, (1 - t) / .2) ** .8), t * .118) for t in T] + [(0, .121)] + [(-w(t) * (1 if t < .8 else max(0, (1 - t) / .2) ** .8), t * .118) for t in reversed(T)]      # upright leaf blade
    elif kind == "plate": out = [(-.017, 0), (.017, 0), (.030, .010), (.038, .026), (.036, .046), (.030, .050), (.021, .038), (.010, .042), (0, .055), (-.010, .042), (-.021, .038), (-.030, .050), (-.036, .046), (-.038, .026), (-.030, .010)]      # low, wide, notched iron plate, black with age
    elif kind == "plank": out = [(-.013, 0), (.013, 0), (.0165, .030), (.0195, .092), (.0135, .101), (-.0135, .101), (-.0195, .092), (-.0165, .030)]      # plain iron plate, corners cut
    else: out = [(-.016, 0), (.016, 0), (.040, .022), (.072, .062), (.088, .112), (.078, .118), (.058, .076), (.030, .046), (0, .034), (-.030, .046), (-.058, .076), (-.078, .118), (-.088, .112), (-.072, .062), (-.040, .022)]
    if kind == "blades":                       # smooth the outline (closed Catmull-Rom), keep the two tips
        P_, q = [Vector(p) for p in out], []; N = len(P_); tips = {5, 6, 11, 12}
        for i in range(N):
            a, b, d, e = P_[i - 1], P_[i], P_[(i + 1) % N], P_[(i + 2) % N]
            if i in tips and (i + 1) % N in tips: q.append(b); continue
            ta = (d - a) * .5 if i not in tips else (d - b); tb = (e - b) * .5 if (i + 1) % N not in tips else (d - b)
            for k in range(6): t = k / 6; q.append((2 * t ** 3 - 3 * t * t + 1) * b + (t ** 3 - 2 * t * t + t) * ta + (3 * t * t - 2 * t ** 3) * d + (t ** 3 - t * t) * tb)
        out = [tuple(p) for p in q]
    n = len(out)
    for s in (-.0011, .0011): vs += [f + Vector((x + (.0025 * math.sin(z * 90) if kind == "plate" else 0), s + z * (-.10 if kind != "plate" else .16) + (x * x * 5. if kind == "plate" else 0), z)) for x, z in out]
    fs = [tuple(range(n)), tuple(range(2 * n - 1, n - 1, -1))] + [(i, i + n, (i + 1) % n + n, (i + 1) % n) for i in range(n)]
    o = SM.mesh("POSE_crest", vs, fs, c, m, "head", False); b = o.modifiers.new("b", 'BEVEL'); b.width = .0006; b.segments = 2; SM.attach(o, rig)
    y0 = {'disc': .010}.get(kind, .004); ir = SM.mat('POSE_crest_iron', (.045, .036, .028), .5, 1)      # socket on the visor root and the prong that carries the crest
    for nm, pts, rr, fl in (('prong', [(0, -.158, 1.700), (0, -.168, 1.722), (0, -.1765, 1.745), (0, -.1795, 1.772)], [.0052, .0050, .0044, .0036], .45), ('socket', [(0, -.150, 1.696), (0, -.166, 1.705), (0, -.171, 1.722)], [.0105, .0100, .0085], .55)):
        t = SM.tube('POSE_crest_' + nm, pts, rr, c, ir, 'head', 14, fl); SM.attach(t, rig)
CLOSE = ('thrown1', 'kick1', 'parry1', 'cut1')      # pass the lens at 1.4-2.6 m: fine cloth, fine helmet and mask
WRAP = dict(thrown1=17, cross2=18, kick1=11, guard2=12, parry1=13, run1=14, cut2=15, thrust2=16)      # seed; colour = seed % 4
MINO = dict(smash1=21, fallen1=22, stagger1=23)
CLOSEST = ('kick1', 'kneel1', 'crawl1', 'parry1', 'fallen1')        # the lens comes nearer than 1.5 m (the crossing pair has mail of real rings)
def mail_and_dents(c, name):
    """rings of iron mail on the sleeve cloth, dents in lacquer and iron: shading only"""
    done = set()
    for o in c.objects:
        if o.type != 'MESH': continue
        for sl in o.material_slots:
            m = sl.material
            if not m or not m.node_tree or m.name in done: continue
            done.add(m.name); nt = m.node_tree; N, L = nt.nodes, nt.links.new; b = next((x for x in N if x.type == 'BSDF_PRINCIPLED'), None); low = m.name.lower()
            if b is None: continue
            def mt(op, x, y=0., z=None):
                q = N.new('ShaderNodeMath'); q.operation = op
                for i, v in enumerate((x, y) if z is None else (x, y, z)):
                    if isinstance(v, (int, float)): q.inputs[i].default_value = v
                    else: L(v, q.inputs[i])
                return q.outputs[0]
            nrm = b.inputs['Normal'].links[0].from_socket if b.inputs['Normal'].is_linked else None
            if 'sleeves_hemp' in low:
                uv = N.new('ShaderNodeUVMap'); sx = N.new('ShaderNodeSeparateXYZ'); L(uv.outputs[0], sx.inputs[0]); a = .0088; ds = []
                for k in (0., .5):
                    x = mt('SUBTRACT', mt('FRACT', mt('ADD', mt('DIVIDE', sx.outputs[0], a), k)), .5); y = mt('MULTIPLY', mt('SUBTRACT', mt('FRACT', mt('ADD', mt('DIVIDE', sx.outputs[1], a * 1.2), k)), .5), 1.2); ds.append(mt('ABSOLUTE', mt('SUBTRACT', mt('SQRT', mt('ADD', mt('MULTIPLY', x, x), mt('MULTIPLY', y, y))), .47)))
                d = mt('DIVIDE', mt('MINIMUM', *ds), .115); h = mt('SQRT', mt('MAXIMUM', mt('SUBTRACT', 1., mt('MULTIPLY', d, d)), 0.)); k = mt('MINIMUM', mt('MULTIPLY', h, 1.8), 1.); no = N.new('ShaderNodeTexNoise'); no.inputs['Scale'].default_value = 55.; tc = N.new('ShaderNodeTexCoord'); L(tc.outputs['Object'], no.inputs['Vector'])
                bp = N.new('ShaderNodeBump'); bp.inputs['Distance'].default_value = .0012; bp.inputs['Strength'].default_value = 1.; L(h, bp.inputs['Height']); nrm and L(nrm, bp.inputs['Normal']); L(bp.outputs[0], b.inputs['Normal'])
                for nm, col in (('Base Color', (.052, .045, .040, 1)), ('Roughness', .40), ('Metallic', .85)):
                    i = b.inputs[nm]; mx = N.new('ShaderNodeMix'); mx.data_type = 'RGBA' if nm == 'Base Color' else 'FLOAT'; I = [q for q in mx.inputs if q.enabled]; O = next(q for q in mx.outputs if q.enabled)
                    L(k, I[0]); (L(i.links[0].from_socket, I[1]) if i.is_linked else setattr(I[1], 'default_value', i.default_value)); I[2].default_value = col; L(O, i)
            elif any(q in low for q in ('iron', 'lacq', 'urushi', 'lame', 'bowl')) and 'crest' not in low:
                tc = N.new('ShaderNodeTexCoord'); v = N.new('ShaderNodeTexVoronoi'); v.feature = 'SMOOTH_F1'; v.inputs['Scale'].default_value = 26.; L(tc.outputs['Object'], v.inputs['Vector']); g = N.new('ShaderNodeTexNoise'); g.inputs['Scale'].default_value = 9.; L(tc.outputs['Object'], g.inputs['Vector'])
                h = mt('MULTIPLY', mt('MINIMUM', v.outputs['Distance'], .45), mt('MAXIMUM', mt('SUBTRACT', g.outputs[0], .52), 0.)); bp = N.new('ShaderNodeBump'); bp.inputs['Distance'].default_value = .05; bp.inputs['Strength'].default_value = .8; L(h, bp.inputs['Height']); nrm and L(nrm, bp.inputs['Normal']); L(bp.outputs[0], b.inputs['Normal'])
    print("MAIL", name, sorted(q for q in done if 'hemp' in q.lower() or any(k in q.lower() for k in ('iron', 'lacq', 'urushi', 'lame', 'bowl')))[:14])
def breath(m, k):
    """rime where a man has breathed through his face cloth for an hour (UV of wear.face_wrap: metres, mouth at u = 0, v = .148)"""
    nt = m.node_tree; N, L = nt.nodes, nt.links.new; b = next(x for x in N if x.type == 'BSDF_PRINCIPLED')
    def mt(op, x, y=0.):
        q = N.new('ShaderNodeMath'); q.operation = op
        for i, v in enumerate((x, y)):
            if isinstance(v, (int, float)): q.inputs[i].default_value = v
            else: L(v, q.inputs[i])
        return q.outputs[0]
    uv = N.new('ShaderNodeUVMap'); sx = N.new('ShaderNodeSeparateXYZ'); L(uv.outputs[0], sx.inputs[0]); du = mt('MINIMUM', sx.outputs[0], mt('SUBTRACT', .56, sx.outputs[0])); dv = mt('MULTIPLY', mt('SUBTRACT', sx.outputs[1], .150), 1.25); r = mt('SQRT', mt('ADD', mt('MULTIPLY', du, du), mt('MULTIPLY', dv, dv)))
    def noise(sc, d): q = N.new('ShaderNodeTexNoise'); q.inputs['Scale'].default_value = sc; q.inputs['Detail'].default_value = d; L(uv.outputs[0], q.inputs['Vector']); return q.outputs[0]
    a, c = noise(95., 5.), noise(1500., 3.); q = mt('ADD', mt('MULTIPLY', mt('SUBTRACT', .062, r), 16.), mt('MULTIPLY', mt('SUBTRACT', a, .5), 2.2)); q = mt('MINIMUM', mt('MAXIMUM', q, 0.), 1.); q = mt('MULTIPLY', mt('MULTIPLY', q, mt('MINIMUM', mt('MAXIMUM', mt('MULTIPLY', mt('SUBTRACT', c, .36), 4.), .15), 1.)), .62 * k)
    for nm, col in (('Base Color', (.27, .29, .32, 1)), ('Roughness', .92)):
        i = b.inputs[nm]; mx = N.new('ShaderNodeMix'); mx.data_type = 'RGBA' if nm == 'Base Color' else 'FLOAT'; I = [z for z in mx.inputs if z.enabled]; O = next(z for z in mx.outputs if z.enabled); L(q, I[0]); (L(i.links[0].from_socket, I[1]) if i.is_linked else setattr(I[1], 'default_value', i.default_value)); I[2].default_value = col; L(O, i)
    nrm = b.inputs['Normal'].links[0].from_socket if b.inputs['Normal'].is_linked else None; bp = N.new('ShaderNodeBump'); bp.inputs['Distance'].default_value = .0008; bp.inputs['Strength'].default_value = .9; L(q, bp.inputs['Height']); nrm and L(nrm, bp.inputs['Normal']); L(bp.outputs[0], b.inputs['Normal'])
def extras(c, rig, D, V, name, P0):
    import wear as WR, mats as CM
    if V.get("crest"): crest(c, rig, V.get("crest"), V)
    if name in WRAP:
        for o in list(c.objects):
            if (o.name.startswith("MASK_") and "_skin" not in o.name and "_eye" not in o.name) or "chincord" in o.name: bpy.data.objects.remove(o)
        col = [(.034, .042, .058), (.13, .11, .080), (.028, .043, .082), (.105, .022, .014)][WRAP[name] % 4]; m = CM.cloth("CLOTH_" + name + "_wrap", tuple(col) + (1,), tuple(x * .55 for x in col) + (1,), trans=.03, thread=.0012 if name == "cross2" else .0009); breath(m, 1. if name == "cross2" else .7); WR.face_wrap(c, rig, m, SM.mat("POSE_wrapcord_" + name, V["sash"], .85), WRAP[name], 3 if name.startswith("cross") or name in CLOSE else 1)
    if name == 'thrown1': WR.scarf_end(c, rig, m, 4, [(.040, .100, 1.468), (.062, .165, 1.452), (.085, .235, 1.480), (.100, .285, 1.560), (.085, .315, 1.660), (.110, .365, 1.735)]); WR.scarf_end(c, rig, m, 9, [(-.010, .110, 1.462), (-.020, .180, 1.440), (-.050, .245, 1.455), (-.085, .300, 1.520), (-.095, .345, 1.590)], .040)
    WR.hood(c, rig); WR.fill(c, rig)
    if name in CLOSEST: mail_and_dents(c, name)
    if name in WRAP: WR.soot(c)
    if name in MINO: WR.mino(c, rig, D, P0, MINO[name])
