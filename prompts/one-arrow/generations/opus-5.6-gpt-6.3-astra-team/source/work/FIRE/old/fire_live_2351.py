"""FIRE: every flame, its lamp, smoke, embers. Owner: FIRE.   build(S) places everything; the table of all fires is core/firetable.py (pure python, everybody may read it).
Each fire = lamp(s) FIRE_L_<name> (warm, flickering on path.tw) + flame cards baked from the film camera (work/FIRE/bake.py -> cache/FIRE/<name>/), else a glowing stand-in.
WIND = where smoke, sparks and flags blow to (m/s, world).   fire.LAMP scales all lamps, fire.GLOW all flames."""
import bpy, os, sys, math, json, random
from mathutils import Vector
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import path
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
def P(*a): return os.path.join(ROOT, *a)
from firetable import *
LAMP = 1.; GLOW = 1.

def flicker(f, seed):
    """smooth 1 +- .2 on the world clock, so it hangs in the flight and lives in B1 and B8"""
    t = path.tw(f); return 1 + .11 * math.sin(t * 23.1 + seed * 1.7) + .07 * math.sin(t * 41.7 + seed * 3.1) + .05 * math.sin(t * 9.3 + seed)
def rhythm(f):
    """light of the great fire as the simulated flames give it (castle = slow swell, torch = fast part), with the flare of the falling roof from f822. 1 = normal. For lamps on A in B8"""
    global _RH
    try: _RH
    except NameError: _RH = {int(k): v for k, v in json.load(open(P("core", "fire_rhythm.json")))["gain"].items()}
    a = max(740, min(864, f)); i = int(a); return _RH[i] + (_RH[min(864, i + 1)] - _RH[i]) * (a - i)
def _coll():
    c = bpy.data.collections.get("FIRE") or bpy.data.collections.new("FIRE")
    if c.name not in bpy.context.scene.collection.children: bpy.context.scene.collection.children.link(c)
    return c
def _key(o, dp, keys):
    pr = bpy.context.preferences.edit; old = pr.keyframe_new_interpolation_type; pr.keyframe_new_interpolation_type = 'LINEAR'
    for f, v in keys: setattr(o, dp, v); o.keyframe_insert(dp, frame=f)
    pr.keyframe_new_interpolation_type = old
def _frames(r):
    """key frames dense where the world clock is fast (B1, B8), sparse in the flight"""
    return [f for f in range(max(1, r[0]), min(864, r[1]) + 1) if f <= 100 and f % 2 == 1 or 100 < f < 816 and f % 12 == 0 or f >= 816 or f in r]
def lamp(name, at, watt, r, size=.3, color=(1, .43, .12)):
    l = bpy.data.lights.new("FIRE_L_" + name, 'POINT'); l.color = color; l.shadow_soft_size = size; l.energy = watt
    o = bpy.data.objects.new("FIRE_L_" + name, l); _coll().objects.link(o); o.location = at; s = sum(map(ord, name))
    _key(l, "energy", [(f, watt * LAMP * flicker(f, s)) for f in _frames(r)]); o.visible_camera = False; return o
def _glow_mat(name, col, e):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial"); em = nt.nodes.new("ShaderNodeEmission"); em.inputs[0].default_value = (*col, 1); em.inputs[1].default_value = e
    nt.links.new(em.outputs[0], out.inputs[0]); m.cycles.emission_sampling = 'NONE'; return m
def _standin(name, d):
    import bmesh
    rnd = random.Random(name); me = bpy.data.meshes.new("FIRE_S_" + name); bm = bmesh.new(); n = {"great": 26, "wood": 7, "torch": 2, "house": 7}[d["kind"]]
    for i in range(n):
        h = d["h"] * rnd.uniform(.35, 1); w = d["w"] / n ** .5 * rnd.uniform(.25, .5); x = rnd.uniform(-.5, .5) * d["w"]; y = rnd.uniform(-.2, .2) * d["w"]
        vs = [bm.verts.new((y + w * k * math.cos(a) + z * h * .12, x + w * k * math.sin(a) + z * h * .25, z * h)) for z, k in ((0, .7), (.2, 1), (.5, .7), (.8, .28)) for a in [j * math.tau / 7 for j in range(7)]] + [bm.verts.new((y + h * .12, x + h * .28, h))]
        for r in range(3):
            for j in range(7): bm.faces.new((vs[r * 7 + j], vs[r * 7 + (j + 1) % 7], vs[r * 7 + 7 + (j + 1) % 7], vs[r * 7 + 7 + j]))
        for j in range(7): bm.faces.new((vs[21 + j], vs[21 + (j + 1) % 7], vs[28]))
    bm.to_mesh(me); bm.free(); o = bpy.data.objects.new("FIRE_S_" + name, me); me.materials.append(bpy.data.materials.get("FIRE_STANDIN") or _glow_mat("FIRE_STANDIN", (1, .32, .05), 9)); _coll().objects.link(o); o.location = d["at"]
    for a in ("visible_diffuse", "visible_shadow"): setattr(o, a, False)
    return o
def _mix(nt, a, b, fac): 
    n = nt.nodes.new("ShaderNodeMix"); n.data_type = 'RGBA'; n.clamp_factor = True; so = [i for i in n.inputs if i.enabled]
    for i, v in ((0, fac), (1, a), (2, b)):
        if hasattr(v, "node"): nt.links.new(v, so[i])
        else: so[i].default_value = v if i == 0 else (*v, 1)
    return next(o for o in n.outputs if o.enabled)
def _math(nt, op, a, b=0., clamp=False):
    n = nt.nodes.new("ShaderNodeMath"); n.operation = op; n.use_clamp = clamp
    for i, v in enumerate((a, b)):
        if hasattr(v, "node"): nt.links.new(v, n.inputs[i])
        else: n.inputs[i].default_value = v
    return n.outputs[0]
SKYSMOKE = (.085, .105, .135); FIRESMOKE = (1., .33, .085)
def card_material(name, first, last, flame=9., smoke=1.1, sky=1., power=1.6):
    """R flame, G smoke lit by fire, B smoke lit by the sky, A opacity (premultiplied)"""
    im = bpy.data.images.load(first, check_existing=True); im.source = 'SEQUENCE'; im.colorspace_settings.name = 'Non-Color'; im.alpha_mode = 'CHANNEL_PACKED'
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); L = nt.links.new; m.cycles.emission_sampling = 'NONE'; m.use_backface_culling = False
    t = nt.nodes.new("ShaderNodeTexImage"); t.image = im; t.extension = 'CLIP'; t.interpolation = 'Linear'; u = t.image_user; n0 = int(first[-8:-4]); u.frame_start = n0; u.frame_offset = n0 - 1; u.frame_duration = last - n0 + 1; u.use_cyclic = False; u.use_auto_refresh = True
    sp = nt.nodes.new("ShaderNodeSeparateColor"); L(t.outputs[0], sp.inputs[0]); R, G, B = sp.outputs
    col = _mix(nt, (1., .19, .02), (1., .50, .13), _math(nt, 'POWER', _math(nt, 'MAXIMUM', R, 0.), .8)); e1 = nt.nodes.new("ShaderNodeEmission"); L(col, e1.inputs[0]); L(_math(nt, 'MULTIPLY', _math(nt, 'POWER', _math(nt, 'MAXIMUM', R, 0.), power), flame * GLOW), e1.inputs[1])
    e2 = nt.nodes.new("ShaderNodeEmission"); e2.inputs[0].default_value = (*FIRESMOKE, 1); L(_math(nt, 'MULTIPLY', G, smoke * GLOW), e2.inputs[1])
    e3 = nt.nodes.new("ShaderNodeEmission"); e3.inputs[0].default_value = (*SKYSMOKE, 1); L(_math(nt, 'MULTIPLY', B, sky), e3.inputs[1])
    tr = nt.nodes.new("ShaderNodeBsdfTransparent"); g = nt.nodes.new("ShaderNodeCombineColor"); inv = _math(nt, 'SUBTRACT', 1., t.outputs[1], True); [L(inv, g.inputs[i]) for i in range(3)]; L(g.outputs[0], tr.inputs[0]); x = None
    for e in (e1, e2, e3, tr):
        if x is None: x = e; continue
        ad = nt.nodes.new("ShaderNodeAddShader"); L(x.outputs[0], ad.inputs[0]); L(e.outputs[0], ad.inputs[1]); x = ad
    out = nt.nodes.new("ShaderNodeOutputMaterial"); L(x.outputs[0], out.inputs[0]); return m
def rgb_material(name, first, last, gain=1.):
    """card with baked colour: premultiplied linear RGB + opacity"""
    im = bpy.data.images.load(first, check_existing=True); im.source = 'SEQUENCE'; im.colorspace_settings.name = 'Non-Color'; im.alpha_mode = 'CHANNEL_PACKED'
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); L = nt.links.new; m.cycles.emission_sampling = 'NONE'; t = nt.nodes.new("ShaderNodeTexImage"); t.image = im; t.extension = 'EXTEND'; u = t.image_user; n0 = int(first[-8:-4]); u.frame_start = n0; u.frame_offset = n0 - 1; u.frame_duration = last - n0 + 1; u.use_auto_refresh = True
    e = nt.nodes.new("ShaderNodeEmission"); L(t.outputs[0], e.inputs[0]); e.inputs[1].default_value = gain; tr = nt.nodes.new("ShaderNodeBsdfTransparent"); g = nt.nodes.new("ShaderNodeCombineColor"); inv = _math(nt, 'SUBTRACT', 1., t.outputs[1], True); [L(inv, g.inputs[i]) for i in range(3)]; L(g.outputs[0], tr.inputs[0]); ad = nt.nodes.new("ShaderNodeAddShader"); L(e.outputs[0], ad.inputs[0]); L(tr.outputs[0], ad.inputs[1]); out = nt.nodes.new("ShaderNodeOutputMaterial"); L(ad.outputs[0], out.inputs[0]); return m
def card_mesh():
    me = bpy.data.meshes.get("FIRE_CARD")
    if me: return me.copy()
    me = bpy.data.meshes.new("FIRE_CARD"); me.from_pydata([(-.5, -.5, 0), (.5, -.5, 0), (.5, .5, 0), (-.5, .5, 0)], [], [(0, 1, 2, 3)]); uv = me.uv_layers.new(name="UV")
    for i, c in enumerate(((0, 0), (1, 0), (1, 1), (0, 1))): uv.data[i].uv = c
    return me.copy()
def cards(S, name, d, **look):
    """the baked cards of one fire: keyed every frame (place, turn, size), hidden where there is no picture"""
    try: C = json.load(open(P("cache", "FIRE", name, "cards.json")))
    except FileNotFoundError: return None
    obs = []
    for s, F in C.items():
        fr = sorted(int(f) for f in F)
        if hasattr(S, "needs") and not any(S.needs(f, f, 0) for f in fr): obs.append(None); continue
        o = bpy.data.objects.new(f"FIRE_C_{name}_{s}", card_mesh()); _coll().objects.link(o); o.data.materials.append(card_material(f"FIRE_C_{name}_{s}", P("cache", "FIRE", name, f"s{s}_{fr[0]:04d}.exr"), fr[-1], **look))
        for a in ("visible_diffuse", "visible_shadow", "visible_volume_scatter"): setattr(o, a, False)
        yaw = None; pr = bpy.context.preferences.edit; old = pr.keyframe_new_interpolation_type; pr.keyframe_new_interpolation_type = 'LINEAR'; run = set(fr)
        for f in fr:
            x, y, z, w, sx, sy = F[str(f)]; yaw = w if yaw is None else yaw + (w - yaw + math.pi) % math.tau - math.pi
            o.location = (x, y, z); o.rotation_euler = (math.pi / 2, 0, yaw + math.pi / 2); o.scale = (sx, sy, 1)
            for dp in ("location", "rotation_euler", "scale"): o.keyframe_insert(dp, frame=f)
        pr.keyframe_new_interpolation_type = 'CONSTANT'
        for f in [1] + [f for a in fr for f in (a, a + 1)]:
            if (f in run) != (f - 1 in run) or f == 1: o.hide_render = f not in run; o.keyframe_insert("hide_render", frame=f)
        pr.keyframe_new_interpolation_type = old; obs.append(o)
    return obs
LOOKS = {"great": dict(flame=9., smoke=.9, sky=1.), "wood": dict(flame=9.5, smoke=.7, sky=1., power=2.1), "house": dict(flame=9., smoke=.8, sky=1., power=1.8), "torch": dict(flame=10., smoke=.7, sky=1.)}
def lamps(name, d):
    x, y, z = d["at"]; h = d["h"]
    if d["kind"] == "great":
        for i, (dy, dz, k) in enumerate(((-18, 7, .3), (0, 13, .45), (17, 8, .25))): lamp(f"{name}{i}", (x + 9, y + dy * 1.1, z + dz + 11), d["watt"] * k * 1.2, d["r"], size=8)
    else: lamp(name, (x + (2.5 if d["kind"] == "house" else 0), y, z + h * (1.55 if d["kind"] == "house" else .45)), d["watt"], d["r"], size=h * .16)
def _attr(me, name, kind, dom, data):
    import numpy as np
    a = me.attributes.new(name, kind, dom); a.data.foreach_set("vector" if kind == 'FLOAT_VECTOR' else "value", np.asarray(data, np.float32).ravel())
def coal_material(name="FIRE_COAL", glow=2.2):
    """charred wood: black alligator cracks, grey ash on the edges, glowing in the cracks where 'hot' is high"""
    m = bpy.data.materials.get(name)
    if m: return m
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; L = nt.links.new; N = nt.nodes.new; bs = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'); co = N("ShaderNodeTexCoord")
    v = N("ShaderNodeTexVoronoi"); v.feature = 'DISTANCE_TO_EDGE'; v.inputs["Scale"].default_value = 21; mp = N("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (1, 1, .5); nd = N("ShaderNodeTexNoise"); nd.inputs["Scale"].default_value = 9; nd.inputs["Detail"].default_value = 6
    ad = N("ShaderNodeVectorMath"); ad.operation = 'MULTIPLY_ADD'; ad.inputs[1].default_value = (.05,) * 3; L(nd.outputs["Color"], ad.inputs[0]); L(co.outputs["Object"], ad.inputs[2]); L(ad.outputs[0], mp.inputs[0]); L(mp.outputs[0], v.inputs["Vector"])
    crack = _math(nt, 'SUBTRACT', 1., _math(nt, 'MULTIPLY', v.outputs["Distance"], 9.), True); n2 = N("ShaderNodeTexNoise"); n2.inputs["Scale"].default_value = 3.1; n2.inputs["Detail"].default_value = 3; L(co.outputs["Object"], n2.inputs["Vector"])
    hot = N("ShaderNodeAttribute"); hot.attribute_name = "hot"; where = _math(nt, 'MULTIPLY', _math(nt, 'SUBTRACT', _math(nt, 'ADD', n2.outputs["Fac" if "Fac" in n2.outputs else 0], _math(nt, 'MULTIPLY', hot.outputs["Fac"], .22)), .70), 5., True)
    g = _math(nt, 'MULTIPLY', _math(nt, 'POWER', crack, 1.6), where); face = _math(nt, 'MULTIPLY', _math(nt, 'POWER', where, 3.), .10); g = _math(nt, 'ADD', g, face)
    L(_mix(nt, (.012, .011, .011), (.16, .15, .14), _math(nt, 'MULTIPLY', _math(nt, 'SUBTRACT', nd.outputs[0], .56), 3., True)), bs.inputs["Base Color"]); bs.inputs["Roughness"].default_value = .72
    L(_mix(nt, (1., .13, .012), (1., .36, .06), g), bs.inputs["Emission Color"]); L(_math(nt, 'MULTIPLY', g, glow), bs.inputs["Emission Strength"]); b = N("ShaderNodeBump"); b.inputs["Distance"].default_value = .012; b.inputs["Strength"].default_value = .9; b.invert = True; L(crack, b.inputs["Height"]); L(b.outputs[0], bs.inputs["Normal"])
    m.cycles.emission_sampling = 'NONE'; return m
def wood(S, name, caps, at, yaw=0., scale=1., n=14, ring=12, collection=None):
    """charred logs for the capsules (a, b, radius, strength) of a flame set: crooked, split, thinner where burnt"""
    import numpy as np; rnd = np.random.default_rng(sum(map(ord, name))); V = []; Fc = []; H = []; base = 0
    for a, b, r, st in caps:
        a, b = np.array(a, float), np.array(b, float); d = b - a; l = np.linalg.norm(d); d /= l; a = a - d * .1; b = b + d * .12; u = np.cross(d, (.3, .2, .9)); u /= np.linalg.norm(u); w = np.cross(d, u); ph = rnd.uniform(0, 9, 6); r = r * .85; sq = rnd.uniform(.75, 1.)
        for i in range(n + 1):
            t = i / n; c = a + (b - a) * t + u * .018 * math.sin(t * 7 + ph[0]) + w * .018 * math.sin(t * 5 + ph[1]); rr = r * (1 - .22 * abs(2 * t - 1) ** 3 + .10 * math.sin(t * 17 + ph[2])) * (.55 if i in (0, n) else 1)
            for j in range(ring): an = math.tau * j / ring; k = rr * (1 + .13 * math.sin(3 * an + ph[3] + 4 * t) + .07 * math.sin(7 * an + 9 * t + ph[4]) + rnd.normal(0, .035)); V.append(c + u * math.cos(an) * k + w * math.sin(an) * k * sq); H.append(min(1, st * (.35 + .65 * math.sin(math.pi * t)) + rnd.normal(0, .06)))
        for i in range(n):
            for j in range(ring): p = base + i * ring; q = (j + 1) % ring; Fc.append((p + j, p + q, p + ring + q, p + ring + j))
        Fc += [tuple(base + j for j in range(ring))[::-1], tuple(base + n * ring + j for j in range(ring))]; base = len(V)
    me = bpy.data.meshes.new("FIRE_W_" + name); me.from_pydata([tuple(v) for v in V], [], Fc); _attr(me, "hot", 'FLOAT', 'POINT', H); me.polygons.foreach_set("use_smooth", [True] * len(Fc)); me.materials.append(coal_material())
    o = bpy.data.objects.new("FIRE_W_" + name, me); (collection or _coll()).objects.link(o); o.location = at; o.rotation_euler = (0, 0, math.radians(yaw)); o.scale = (scale,) * 3; return o
def ash(S, name, at, r):
    """melted ring: wet black ash and coals on the ground, ragged edge"""
    import numpy as np; rnd = np.random.default_rng(sum(map(ord, name)) + 5); n, m = 14, 40; V = [(at[0], at[1], 0)]; ph = rnd.uniform(0, 9, 4)
    for i in range(1, n + 1):
        for j in range(m): a = math.tau * j / m; q = r * i / n * (1 + .16 * math.sin(2 * a + ph[0]) + .10 * math.sin(5 * a + ph[1])); V.append((at[0] + q * math.cos(a), at[1] + q * 1.15 * math.sin(a), 0))
    gz = getattr(S, "ground_z", lambda x, y: 0.); V = [(x, y, float(gz(x, y)) + .018 + .02 * abs(rnd.normal()) * (1 - math.hypot(x - at[0], y - at[1]) / r / 1.4)) for x, y, _ in V]
    F = [(0, 1 + j, 1 + (j + 1) % m) for j in range(m)] + [(1 + i * m + j, 1 + (i + 1) * m + j, 1 + (i + 1) * m + (j + 1) % m, 1 + i * m + (j + 1) % m) for i in range(n - 1) for j in range(m)]
    me = bpy.data.meshes.new("FIRE_ASH_" + name); me.from_pydata(V, [], F); _attr(me, "edge", 'FLOAT', 'POINT', [min(1, math.hypot(x - at[0], (y - at[1]) / 1.15) / r) for x, y, z in V]); me.polygons.foreach_set("use_smooth", [True] * len(F))
    ma = bpy.data.materials.get("FIRE_ASH")
    if not ma:
        ma = bpy.data.materials.new("FIRE_ASH"); ma.use_nodes = True; nt = ma.node_tree; L = nt.links.new; N = nt.nodes.new; bs = next(x for x in nt.nodes if x.type == 'BSDF_PRINCIPLED'); co = N("ShaderNodeTexCoord"); a = N("ShaderNodeAttribute"); a.attribute_name = "edge"
        n1 = N("ShaderNodeTexNoise"); n1.inputs["Scale"].default_value = 5.5; n1.inputs["Detail"].default_value = 9; L(co.outputs["Object"], n1.inputs["Vector"]); n2 = N("ShaderNodeTexNoise"); n2.inputs["Scale"].default_value = 38; n2.inputs["Detail"].default_value = 5; L(co.outputs["Object"], n2.inputs["Vector"])
        al = _math(nt, 'MULTIPLY', _math(nt, 'SUBTRACT', _math(nt, 'ADD', n1.outputs[0], .55), a.outputs["Fac"]), 4., True); L(al, bs.inputs["Alpha"]); L(_mix(nt, (.012, .011, .011), (.20, .19, .185), _math(nt, 'MULTIPLY', _math(nt, 'SUBTRACT', n2.outputs[0], .55), 4., True)), bs.inputs["Base Color"]); bs.inputs["Roughness"].default_value = .5
        g = _math(nt, 'MULTIPLY', _math(nt, 'MULTIPLY', _math(nt, 'SUBTRACT', n2.outputs[0], .6), 7., True), _math(nt, 'SUBTRACT', .75, _math(nt, 'MULTIPLY', a.outputs["Fac"], 1.6), True)); bs.inputs["Emission Color"].default_value = (1, .13, .012, 1); L(_math(nt, 'MULTIPLY', g, 2.6), bs.inputs["Emission Strength"]); b = N("ShaderNodeBump"); b.inputs["Distance"].default_value = .03; L(n2.outputs[0], b.inputs["Height"]); L(b.outputs[0], bs.inputs["Normal"]); ma.cycles.emission_sampling = 'NONE'
    me.materials.append(ma); o = bpy.data.objects.new("FIRE_ASH_" + name, me); _coll().objects.link(o); o.visible_shadow = False; return o
def ash_near(S, name, at, r):
    """the two fires the camera passes at 2 m: burnt ground with real relief - black wet lumps, coals, charred ends, sunk into the trampled snow at a ragged edge"""
    import numpy as np; from ground import fbm, ss; rnd = np.random.default_rng(sum(map(ord, name)) + 905); n, m = 58, 210; sd = 700 + len(name); R = r * 1.12
    q = np.concatenate(([0.], np.repeat(np.arange(1, n + 1) / n, m))); an = np.concatenate(([0.], np.tile(np.arange(m) * math.tau / m, n))); x = at[0] + R * q * np.cos(an); y = at[1] + R * 1.15 * q * np.sin(an)
    gz = getattr(S, "ground_z", None); g0 = np.asarray(gz(x, y), float) if gz else np.zeros(len(x)); big, mid, fine = (fbm(x * k, y * k, sd + i, 3) for i, k in enumerate((3.2, 9.5, 27.)))
    rim = ss(.80, 1., q); e = np.clip(q + (.55 * fbm(x * 2.1, y * 2.1, sd + 7, 3) + .22 * mid) * (1 - rim) + .25 * rim, 0, 1.3); h = .022 * big + .062 * np.maximum(mid, -.15) + .020 * fine; z = g0 + .022 + h - .10 * ss(.62, 1.0, e)
    V = np.stack((x, y, z), 1); F = [(0, 1 + j, 1 + (j + 1) % m) for j in range(m)] + [(1 + i * m + j, 1 + (i + 1) * m + j, 1 + (i + 1) * m + (j + 1) % m, 1 + i * m + (j + 1) % m) for i in range(n - 1) for j in range(m)]; nf = len(F)
    top = np.clip(.5 + h * 14, 0, 1); hot = np.zeros(len(V)); VV = [V]; base = len(V); E = [e]; T = [top]; H = [hot]
    # coals and charred ends: crooked prisms of 5-7 sides, lying in the ash
    for i in range(330):
        a = rnd.uniform(0, math.tau); d = R * .86 * math.sqrt(rnd.uniform(0, 1)) ; long = i < 34; L_ = rnd.uniform(.09, .34) if long else float(np.clip(rnd.lognormal(math.log(.034), .45), .014, .085)); w = rnd.uniform(.010, .024) if long else L_ * rnd.uniform(.32, .55)
        c = np.array([at[0] + d * math.cos(a), at[1] + 1.15 * d * math.sin(a), 0.]); k = int(np.argmin((x - c[0]) ** 2 + (y - c[1]) ** 2)); c[2] = z[k] + w * .35; yaw = rnd.uniform(0, math.tau); pit = rnd.normal(0, .16 if long else .4); ax = np.array([math.cos(yaw) * math.cos(pit), math.sin(yaw) * math.cos(pit), math.sin(pit)]); u = np.cross(ax, (0, 0, 1.)); u /= np.linalg.norm(u); v = np.cross(ax, u); s = int(rnd.integers(5, 8)); nr = 5 if long else 3; P_ = []
        for t in np.linspace(-.5, .5, nr):
            bend = u * w * rnd.normal(0, .45 if long else .12); k2 = 1 - (.35 + .2 * rnd.uniform()) * (abs(t) > .45); P_ += [c + ax * L_ * (t + rnd.normal(0, .03)) + bend + (u * math.cos(math.tau * j / s) + v * math.sin(math.tau * j / s)) * w * k2 * rnd.uniform(.72, 1.18) for j in range(s)]
        F += [(base + b * s + j, base + b * s + (j + 1) % s, base + (b + 1) * s + (j + 1) % s, base + (b + 1) * s + j) for b in range(nr - 1) for j in range(s)] + [tuple(base + j for j in range(s))[::-1], tuple(base + (nr - 1) * s + j for j in range(s))]
        VV.append(np.array(P_)); k = len(P_); base += k; E.append(np.zeros(k)); T.append(np.full(k, .3)); H.append(np.full(k, float(np.clip(1.15 - d / R * 1.25 + rnd.normal(0, .25), 0, 1))))
    me = bpy.data.meshes.new("FIRE_ASH_" + name); me.from_pydata(np.concatenate(VV).tolist(), [], F); _attr(me, "edge", 'FLOAT', 'POINT', np.concatenate(E)); _attr(me, "top", 'FLOAT', 'POINT', np.concatenate(T)); _attr(me, "hot", 'FLOAT', 'POINT', np.concatenate(H)); me.polygons.foreach_set("use_smooth", [i < nf for i in range(len(F))])
    ma = bpy.data.materials.get("FIRE_ASH_NEAR")
    if not ma:
        ma = bpy.data.materials.new("FIRE_ASH_NEAR"); ma.use_nodes = True; nt = ma.node_tree; L = nt.links.new; N = nt.nodes.new; bs = next(i for i in nt.nodes if i.type == 'BSDF_PRINCIPLED'); co = N("ShaderNodeTexCoord"); ed, tp = N("ShaderNodeAttribute"), N("ShaderNodeAttribute"); ed.attribute_name, tp.attribute_name = "edge", "top"
        def nz(sc, de): t = N("ShaderNodeTexNoise"); t.inputs["Scale"].default_value = sc; t.inputs["Detail"].default_value = de; L(co.outputs["Object"], t.inputs["Vector"]); return t.outputs[0]
        def sm(v, a, b): t = N("ShaderNodeMapRange"); t.interpolation_type = 'SMOOTHSTEP'; L(v, t.inputs[0]); t.inputs[1].default_value = a; t.inputs[2].default_value = b; return t.outputs[0]
        n1, n2, n3 = nz(7., 6), nz(34., 6), nz(120., 3); pale = _math(nt, 'MULTIPLY', sm(_math(nt, 'ADD', tp.outputs["Fac"], _math(nt, 'MULTIPLY', _math(nt, 'SUBTRACT', n2, .5), 1.4)), .62, 1.0), sm(n1, .46, .62)); slush = _math(nt, 'MULTIPLY', sm(ed.outputs["Fac"], .50, .86), sm(_math(nt, 'ADD', n2, _math(nt, 'MULTIPLY', tp.outputs["Fac"], .35)), .58, .78))
        c1 = _mix(nt, (.0075, .0070, .0068), (.022, .018, .015), sm(n2, .40, .66)); c2 = _mix(nt, c1, (.105, .100, .096), pale); L(_mix(nt, c2, (.30, .29, .29), slush), bs.inputs["Base Color"]); L(_math(nt, 'ADD', .34, _math(nt, 'MULTIPLY', sm(n1, .40, .60), .52)), bs.inputs["Roughness"])
        L(sm(_math(nt, 'SUBTRACT', _math(nt, 'ADD', 1.02, _math(nt, 'MULTIPLY', _math(nt, 'SUBTRACT', n2, .5), .9)), ed.outputs["Fac"]), .0, .14), bs.inputs["Alpha"])
        b1, b2 = N("ShaderNodeBump"), N("ShaderNodeBump"); b1.inputs["Distance"].default_value = .030; b2.inputs["Distance"].default_value = .006; L(n2, b1.inputs["Height"]); L(n3, b2.inputs["Height"]); L(b1.outputs[0], b2.inputs["Normal"]); L(b2.outputs[0], bs.inputs["Normal"])
    me.materials.append(ma); me.materials.append(coal_material()); me.polygons.foreach_set("material_index", [int(i >= nf) for i in range(len(F))]); o = bpy.data.objects.new("FIRE_ASH_" + name, me); _coll().objects.link(o); return o
# ---------------------------------------------------------------- embers and ash in the air
def _flakes():
    """8 curled ash flakes (1 = 1 m wide, scaled per ember), hot rims"""
    import numpy as np; c = bpy.data.collections.get("FIRE_FLAKES")
    if c: return c
    c = bpy.data.collections.new("FIRE_FLAKES"); m = bpy.data.materials.new("FIRE_EMBER"); m.use_nodes = True; nt = m.node_tree; L = nt.links.new; N = nt.nodes.new; bs = next(x for x in nt.nodes if x.type == 'BSDF_PRINCIPLED')
    h = N("ShaderNodeAttribute"); h.attribute_name = "ember"; r = N("ShaderNodeAttribute"); r.attribute_name = "rim"; lc = N("ShaderNodeAttribute"); lc.attribute_name = "lco"; ad = N("ShaderNodeVectorMath"); ad.operation = 'MULTIPLY_ADD'; L(h.outputs["Fac"], ad.inputs[0]); ad.inputs[1].default_value = (971., 613., 377.); L(lc.outputs["Vector"], ad.inputs[2]); n = N("ShaderNodeTexNoise"); n.inputs["Scale"].default_value = 4.; n.inputs["Detail"].default_value = 6; L(ad.outputs[0], n.inputs["Vector"])
    # ash plate with glowing veins and rim; only the hottest flakes glow all over, and even they unevenly
    ve = _math(nt, 'SUBTRACT', 1., _math(nt, 'MULTIPLY', _math(nt, 'ABSOLUTE', _math(nt, 'SUBTRACT', n.outputs[0], .5)), 9.), True); f = _math(nt, 'MULTIPLY', _math(nt, 'ADD', _math(nt, 'MULTIPLY', _math(nt, 'MULTIPLY', r.outputs["Fac"], n.outputs[0]), 1.15), _math(nt, 'MULTIPLY', _math(nt, 'POWER', ve, 2.), .55)), 1., True)
    f = _math(nt, 'MAXIMUM', f, _math(nt, 'MULTIPLY', _math(nt, 'MULTIPLY', _math(nt, 'SUBTRACT', h.outputs["Fac"], .72), 3., True), _math(nt, 'MULTIPLY', _math(nt, 'SUBTRACT', n.outputs[0], .30), 2.2, True)))
    e = _math(nt, 'MULTIPLY', f, h.outputs["Fac"]); L(_mix(nt, (1., .060, .003), (1., .30, .045), e), bs.inputs["Emission Color"]); L(_math(nt, 'MULTIPLY', _math(nt, 'POWER', e, 1.8), 20.), bs.inputs["Emission Strength"]); bs.inputs["Base Color"].default_value = (.045, .043, .042, 1); bs.inputs["Roughness"].default_value = .9; m.cycles.emission_sampling = 'NONE'
    for k in range(8):
        rnd = np.random.default_rng(40 + k); nu, nv = 9, 6; asp = rnd.uniform(.35, .9); V = []; R = []; cu, cv, tw = rnd.uniform(.4, 2.2), rnd.uniform(-.8, .8), rnd.uniform(-.6, .6)
        for i in range(nu + 1):
            for j in range(nv + 1):
                u, v = i / nu - .5, j / nv - .5; q = max(abs(u), abs(v)) * 2; jag = (max(abs(u), abs(v)) / max(1e-6, math.hypot(u, v)) if q > 0 else 1) * (1 + (rnd.uniform(-.22, .12) if q > .95 else 0)); x, y = u * jag, v * asp * jag * (1 - .7 * u * u * (k % 3)); an = x * cu; V.append((math.sin(an) / cu, y * math.cos(x * tw), (1 - math.cos(an)) / cu + cv * y * y + x * math.sin(x * tw) * .2 + rnd.normal(0, .014))); R.append(max(0, q * 2 - 1))
        F = [(i * (nv + 1) + j, (i + 1) * (nv + 1) + j, (i + 1) * (nv + 1) + j + 1, i * (nv + 1) + j + 1) for i in range(nu) for j in range(nv)]
        me = bpy.data.meshes.new(f"FIRE_FLAKE{k}"); me.from_pydata(V, [], F); _attr(me, "rim", 'FLOAT', 'POINT', R); _attr(me, "lco", 'FLOAT_VECTOR', 'POINT', V); me.materials.append(m); o = bpy.data.objects.new(f"FIRE_FLAKE{k}", me); c.objects.link(o)
    return c
def _ember_nodes(S):
    """points carry vel, seed, size, heat; everything moves on path.tw: position + vel * t + turbulence, tumbling"""
    g = bpy.data.node_groups.new("FIRE_EMBERS", 'GeometryNodeTree'); g.interface.new_socket("Geometry", in_out='INPUT', socket_type='NodeSocketGeometry'); g.interface.new_socket("Geometry", in_out='OUTPUT', socket_type='NodeSocketGeometry'); N = g.nodes.new; L = g.links.new
    gi, go = N("NodeGroupInput"), N("NodeGroupOutput"); T = S.clock(g, lambda f: path.tw(f) - 1.16).outputs[0]
    def at(name, t='FLOAT'): n = N("GeometryNodeInputNamedAttribute"); n.data_type = t; n.inputs[0].default_value = name; return next(o for o in n.outputs if o.enabled and o.name == "Attribute")
    def vm(op, a, b=None, sc=None):
        n = N("ShaderNodeVectorMath"); n.operation = op
        for i, v in enumerate((a, b)):
            if v is None: continue
            if hasattr(v, "node"): L(v, n.inputs[i])
            else: n.inputs[i].default_value = v
        if sc is not None: L(sc, n.inputs["Scale"]) if hasattr(sc, "node") else setattr(n.inputs["Scale"], "default_value", sc)
        return n.outputs[0]
    ps = N("GeometryNodeInputPosition").outputs[0]; dr = vm('SCALE', at("vel", 'FLOAT_VECTOR'), None, T); nz = N("ShaderNodeTexNoise"); nz.noise_dimensions = '4D'; nz.inputs["Scale"].default_value = .9; nz.inputs["Detail"].default_value = 2.; L(ps, nz.inputs["Vector"]); L(_math(g, 'MULTIPLY', T, 1.3), nz.inputs["W"]); n0 = N("ShaderNodeTexNoise"); n0.noise_dimensions = '4D'; n0.inputs["Scale"].default_value = .9; n0.inputs["Detail"].default_value = 2.; L(ps, n0.inputs["Vector"]); n0.inputs["W"].default_value = 0.
    sw = vm('SCALE', vm('SUBTRACT', nz.outputs["Color"], n0.outputs["Color"]), None, 1.1); sp = N("GeometryNodeSetPosition"); L(gi.outputs[0], sp.inputs[0]); L(vm('ADD', dr, sw), sp.inputs["Offset"])
    ci = N("GeometryNodeCollectionInfo"); ci.inputs[0].default_value = _flakes(); ci.inputs[1].default_value = True; ci.inputs[2].default_value = True; ip = N("GeometryNodeInstanceOnPoints"); L(sp.outputs[0], ip.inputs["Points"]); L(ci.outputs[0], ip.inputs["Instance"]); ip.inputs["Pick Instance"].default_value = True
    pt = N("GeometryNodeMeshToPoints"); g.links.remove(ip.inputs["Points"].links[0]); L(sp.outputs[0], pt.inputs[0]); L(pt.outputs[0], ip.inputs["Points"])
    L(vm('ADD', at("rot0", 'FLOAT_VECTOR'), vm('SCALE', at("spin", 'FLOAT_VECTOR'), None, T)), ip.inputs["Rotation"]); L(at("size"), ip.inputs["Scale"]); rz = N("GeometryNodeRealizeInstances"); L(ip.outputs[0], rz.inputs[0]); L(rz.outputs[0], go.inputs[0]); return g
def _rot(q):
    import numpy as np; w, x, y, z = q; return np.array([[1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)], [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)], [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]])
def embers(S, seed=77):
    """glowing and dead flakes for the whole flight: thick near the fires, a few near the lens, almost none in the cold gap (x 57-72)"""
    import numpy as np; rnd = np.random.default_rng(seed); P0 = []; SZ = []; HT = []; KD = []
    try: FC = json.load(open(P("core", "cams", "FILM.json")))["f"]
    except Exception: FC = []
    try: cam = np.array([e["loc"] for e in json.load(open(P("core", "cams", "FILM.json")))["f"]])
    except Exception: cam = np.array([(path.tip(f)[0] - .6, -.1, path.tip(f)[2] + .1) for f in range(0, 866)])
    dens = lambda x: np.interp(x, [-25, -5, 0, 6, 24, 36, 43, 47, 52, 56, 59, 66, 74, 80, 95, 112], [.5, .5, .35, .45, .5, .8, 1.1, 1.8, 2.6, 1.6, .25, .05, .10, .5, .8, .6]); n = 26000; x = rnd.uniform(-25, 112, n); k = rnd.uniform(0, 2.6, n) < dens(x); x = x[k]; n = len(x)
    r = rnd.gamma(1.6, 3.2, n) + .15; a = rnd.uniform(0, math.tau, n); y = r * np.cos(a) * 1.25; z = 1.7 + r * np.sin(a) * .75; k = (z > .06) & (z < 11); x, y, z = x[k], y[k], z[k]
    p = np.stack((x, y, z), 1); d = np.full(len(p), 9.); 
    for i in range(0, len(cam), 2): d = np.minimum(d, np.linalg.norm(p - cam[i], axis=1))
    p = p[d > .34]; sz = np.clip(rnd.lognormal(math.log(.0042), .55, len(p)), .0012, .016); heat = np.where(rnd.uniform(size=len(p)) < .5, rnd.uniform(.45, 1., len(p)), rnd.uniform(0, .16, len(p))); P0.append(p); SZ.append(sz); HT.append(heat)
    # chosen ones that cross the lens, 11-30 cm away
    fr = np.array([196, 214, 236, 258, 283, 301, 322, 341, 352, 366, 402, 415, 428, 437, 445, 452, 459, 497, 503, 509, 516, 522, 530, 541, 700, 716]); c = cam[fr]; an = rnd.uniform(0, math.tau, len(fr)); q = rnd.uniform(.11, .30, len(fr)); P0.append(c + np.stack((rnd.uniform(.12, .5, len(fr)), q * np.cos(an) * 1.3, q * np.sin(an) * .8), 1)); SZ.append(rnd.uniform(.0025, .009, len(fr))); HT.append(np.where(rnd.uniform(size=len(fr)) < .7, rnd.uniform(.5, 1, len(fr)), .1))
    p, sz, heat = np.concatenate(P0), np.concatenate(SZ), np.concatenate(HT); n = len(p); vel = np.stack((WIND[0] + rnd.normal(0, .35, n), WIND[1] * .8 + rnd.normal(0, .45, n), rnd.normal(.55, .5, n) + .8 * (heat > .4)), 1)
    # B8 close (f806-864): the depth of field turns every ember, near or far, into a disc of 50-90 px: none in the right two thirds (his mask and eye), none nearer than the eye, on the left only small ones
    keep = np.ones(n, bool); extra = []
    try:
        F8 = [e for e in json.load(open(P("core", "cams", "FILM.json")))["f"] if 806 <= int(e["n"]) <= 864]
        for e in F8:
            w, x, y, z = e["quat"]; M = np.array([[1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)], [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)], [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]])
            c = (p + vel * (path.tw(int(e["n"])) - 1.16) - np.array(e["loc"])) @ M; d = np.maximum(-c[:, 2], 1e-3); k = e["lens"] / 36; u = .5 + c[:, 0] / d * k; v = c[:, 1] / d * k; inside = (c[:, 2] < 0) & (np.abs(v) < .36) & (u > -.06) & (u < 1.06)
            keep &= ~(inside & ((u > .32) | (d < 1.2 * e["focus"]))); sz = np.where(inside, np.minimum(sz, .0016 * np.maximum(d, 1.)), sz)
            if int(e["n"]) in (819, 825, 830, 836, 842):          # chosen ones, soft, 1.5-3 m behind him: come out from behind the helmet and drift off to the left (R11 was saved with them at 22:04: do not change, R10 overlaps)
                i = (819, 825, 830, 836, 842).index(int(e["n"])); dd = (2.6, 1.7, 3.0, 1.5, 2.2)[i]; uu, vv = (.17, .24, .10, .20, .13)[i], (.07, -.06, .12, .03, -.10)[i]; b = np.array(((uu - .5) / k * dd, vv / k * dd, -dd)); ve = np.array((WIND[0] + .1 * i, WIND[1] * (.55 + .08 * i), .25 + .12 * (i % 3)))
                extra.append((M @ b + np.array(e["loc"]) - ve * (path.tw(int(e["n"])) - 1.16), .0019 * dd, .75 + .05 * (i % 3), ve))
    except Exception as x: print("FIRE embers B8:", x, flush=True)
    p, sz, heat, vel = p[keep], sz[keep], heat[keep], vel[keep]
    if extra: p = np.concatenate((p, [q[0] for q in extra])); sz = np.append(sz, [q[1] for q in extra]); heat = np.append(heat, [q[2] for q in extra]); vel = np.concatenate((vel, [q[3] for q in extra]))
    n = len(p)
    # open field and walk-up (f486-764): an ember that crosses close to the lens smears to a glowing brick: gone when nearer than 60 cm, else at most 9 px (only sizes change, so the other embers of the film stay as they are)
    for e in FC:
        if not 486 <= int(e["n"]) <= 764: continue
        c = (p + vel * (path.tw(int(e["n"])) - 1.16) - np.array(e["loc"])) @ _rot(e["quat"]); d = np.maximum(-c[:, 2], 1e-3); k = e["lens"] / 36; near = (c[:, 2] < .05) & (np.abs(c[:, 0]) < d * .62 / k + .03) & (np.abs(c[:, 1]) < d * .38 / k + .03)
        sz = np.where(near & (d < .60), 1e-5, np.where(near, np.minimum(sz, 9. * d / (k * 1920)), sz))
    # sparks of the great fire: big burning pieces, seen from 60-145 m
    m = 2600; gy = rnd.normal(4, 15, m); gz = rnd.gamma(2., 8., m); g = np.stack((rnd.uniform(126, 152, m), gy + gz * .35, 12 + gz), 1); p = np.concatenate((p, g)); sz = np.concatenate((sz, np.clip(rnd.lognormal(math.log(.075), .5, m), .03, .3))); heat = np.concatenate((heat, rnd.uniform(.35, .95, m) * np.clip(1.25 - gz / 60, .25, 1))); vel = np.concatenate((vel, np.stack((rnd.normal(-.5, 1.2, m), rnd.normal(3.2, 1.5, m), rnd.gamma(3., 2., m)), 1)))
    me = bpy.data.meshes.new("FIRE_EMBERS"); me.vertices.add(len(p)); me.vertices.foreach_set("co", p.astype(np.float32).ravel()); n = len(p)
    _attr(me, "vel", 'FLOAT_VECTOR', 'POINT', vel); _attr(me, "size", 'FLOAT', 'POINT', sz); _attr(me, "ember", 'FLOAT', 'POINT', heat); _attr(me, "rot0", 'FLOAT_VECTOR', 'POINT', rnd.uniform(0, math.tau, (n, 3))); _attr(me, "spin", 'FLOAT_VECTOR', 'POINT', rnd.normal(0, 5, (n, 3)))
    o = bpy.data.objects.new("FIRE_EMBERS", me); _coll().objects.link(o); md = o.modifiers.new("fly", 'NODES'); md.node_group = _ember_nodes(S)
    for a in ("visible_diffuse", "visible_shadow"): setattr(o, a, False)
    print("FIRE embers:", n); return o
def fall_light(S):
    """the roof of TURRET2 (left of the keep) caves in from f505 on (work/FIRE/fall.py, same slow clock): flare in the smoke above it"""
    if not S.needs(498, 780): return
    def te(f): return max(0., 12 * (path.tw(min(f, 600)) - path.tw(505))) + (5 * (path.tw(min(f, 780)) - path.tw(600)) if f > 600 else 0.)
    import ground; z = float(ground.ground_z(141., 25.)); l = lamp("GREAT_FALL", (149., 25., z + 17.), 1., (498, 780), 5.); l.data.animation_data_clear(); keys = []
    for f in range(498, 781, 3): t = te(f); u = min(1., t / .30); keys.append((f, 1.5e5 * LAMP * (u * u * (3 - 2 * u)) * (.15 + .85 * math.exp(-max(0., t - .34) / .22)) + 1.))
    _key(l.data, "energy", keys); return l
def ash_flake():
    """large burnt flakes close to the lens: grey curling ash, only parts of the edge still glow"""
    m = bpy.data.materials.get("FIRE_ASH_FLAKE")
    if m: return m
    m = bpy.data.materials.new("FIRE_ASH_FLAKE"); m.use_nodes = True; nt = m.node_tree; N = nt.nodes.new; L = nt.links.new; bs = next(x for x in nt.nodes if x.type == 'BSDF_PRINCIPLED'); m.cycles.emission_sampling = 'NONE'
    r = N("ShaderNodeAttribute"); r.attribute_name = "rim"; lc = N("ShaderNodeAttribute"); lc.attribute_name = "lco"
    def nz(s, d): n = N("ShaderNodeTexNoise"); n.inputs["Scale"].default_value = s; n.inputs["Detail"].default_value = d; L(lc.outputs["Vector"], n.inputs["Vector"]); return n.outputs[0]
    def ss(x, a, b): q = N("ShaderNodeMapRange"); q.interpolation_type = 'SMOOTHSTEP'; L(x, q.inputs[0]); q.inputs[1].default_value = a; q.inputs[2].default_value = b; return q.outputs[0]
    big, fine = nz(1.7, 2), nz(9., 5); edge = _math(nt, 'MULTIPLY', ss(_math(nt, 'ADD', r.outputs["Fac"], _math(nt, 'MULTIPLY', _math(nt, 'SUBTRACT', fine, .5), .5)), .72, .98), ss(big, .46, .60))
    L(_mix(nt, (.018, .017, .017), (.115, .110, .108), ss(fine, .35, .70)), bs.inputs["Base Color"]); bs.inputs["Roughness"].default_value = .95; L(_mix(nt, (1., .13, .012), (1., .36, .070), edge), bs.inputs["Emission Color"]); L(_math(nt, 'MULTIPLY', edge, 7.), bs.inputs["Emission Strength"]); return m
def spark_mat():
    """sparks of the falling roof: only light, orange to gold (deep red turns pink in front of the blue sky)"""
    m = bpy.data.materials.get("FIRE_SPARK")
    if m: return m
    m = bpy.data.materials.new("FIRE_SPARK"); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); N = nt.nodes.new; L = nt.links.new; m.cycles.emission_sampling = 'NONE'
    h = N("ShaderNodeAttribute"); h.attribute_name = "ember"; e = N("ShaderNodeEmission"); L(_mix(nt, (1., .27, .022), (1., .46, .095), h.outputs["Fac"]), e.inputs[0]); L(_math(nt, 'MULTIPLY', _math(nt, 'POWER', h.outputs["Fac"], 2.2), 34.), e.inputs[1])
    o = N("ShaderNodeOutputMaterial"); L(e.outputs[0], o.inputs[0]); return m
def pc2_mesh(S, name, folder, base, vis):
    """a baked swarm (npz + pc2): flakes, scraps, sparks.  vis = ((frame, hidden), ...)"""
    import numpy as np; D = np.load(P("cache", "FIRE", folder, base + ".npz")); me = bpy.data.meshes.new(name); V, Fq = D["rest"], D["faces"]; me.vertices.add(len(V)); me.vertices.foreach_set("co", V.astype(np.float32).ravel()); me.loops.add(Fq.size); me.loops.foreach_set("vertex_index", Fq.ravel()); me.polygons.add(len(Fq)); me.polygons.foreach_set("loop_start", np.arange(0, Fq.size, Fq.shape[1], dtype=np.int32)); me.update(calc_edges=True); me.polygons.foreach_set("use_smooth", np.ones(len(Fq), bool))
    _attr(me, "ember", 'FLOAT', 'POINT', D["heat"]); _attr(me, "rim", 'FLOAT', 'POINT', D["rim"]); _attr(me, "lco", 'FLOAT_VECTOR', 'POINT', D["lco"]); _flakes(); o = bpy.data.objects.new(name, me); _coll().objects.link(o); me.materials.append(ash_flake() if name == "FIRE_LENS" else bpy.data.materials["FIRE_EMBER"])
    if name == "FIRE_FALL": me.materials.append(spark_mat()); me.polygons.foreach_set("material_index", [1 if i < int(D["nsp"]) else 0 for i in range(len(Fq))])          # sparks light, rafters charred
    mc = o.modifiers.new("fly", 'MESH_CACHE'); mc.cache_format = 'PC2'; mc.filepath = P("cache", "FIRE", folder, base + ".pc2"); mc.frame_start = float(D["F0"]); mc.interpolation = 'LINEAR'; mc.deform_mode = 'OVERWRITE'; o["blur"] = 1
    for f, h in vis: o.hide_render = h; o.keyframe_insert("hide_render", frame=f)
    return o
def build(S):
    sys.path.insert(0, P("work", "FIRE")); import sets
    for name, d in FIRES.items():
        if hasattr(S, "needs") and not S.needs(*d["r"]): continue
        lamps(name, d)
        if cards(S, name, d, **LOOKS[d['kind']]) is None: _standin(name, d)
        if d["kind"] == "wood": wood(S, name, sets.SETS[d["set"]]["caps"], d["at"], d.get("yaw", 0), d.get("scale", 1)); (ash_near if name in ("CART", "STAKES") else ash)(S, name, d["at"], 1.35 * d.get("scale", 1))
    embers(S); fall_light(S); NEW = os.environ.get("FIRE_FALL", "new") == "new"          # roof of TURRET2: second version f498-756 (core/firefall.py), the first one from f757 on
    for name, folder, base, vis in (("FIRE_LENS", "lens", "lens", ((1, True), (498, False), (548, True))), ("FIRE_FALL", "fall", "fall", ((1, True), (757 if NEW else 498, False), (800, True)))):
        if os.path.exists(P("cache", "FIRE", folder, base + ".pc2")) and (name != "FIRE_LENS" or os.environ.get("FIRE_LENS")) and (name != "FIRE_FALL" or os.environ.get("FIRE_FALL") != "off") and any(S.needs(a[0], b[0]) for a, b in zip(vis, vis[1:]) if not a[1]): pc2_mesh(S, name, folder, base, vis)
    if NEW: import firefall, types; firefall.build(S, types.SimpleNamespace(**globals()))
    return _coll()
