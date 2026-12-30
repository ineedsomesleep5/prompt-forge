"""WORLD: ground, land, forest, fortress, things lying about.  Owner: WORLD.   build(S);  ground_z(x, y) = height for feet, posts, props (pure python, also  from ground import ground_z)
The land: flat within a few cm for |y| < 9, then a shallow valley: sides rise (y 30: +0.7 m, y 60: +2.4 m), behind B it rises, ahead a hill from x 100 (x 120: +3.4 m, x 145: +12.8 m) with the fortress."""
import bpy, os, sys, math
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import P, append_collection
from ground import ground_z, terrain, road_y, fbm, ss
RANGE = (1, 864)
PH = lambda i, f: P("assets", "ph", i, "textures", f)

class NT:
    """tiny node builder: n = NT(tree);  x = n.math('ADD', a, b);  everything takes sockets or numbers"""
    def __init__(s, nt): s.nt = nt
    def node(s, t, ins=None, **props):
        n = s.nt.nodes.new(t)
        for k, v in props.items(): setattr(n, k, v)
        for k, v in (ins or {}).items(): s.set(n.inputs[k], v)
        return n
    def set(s, sock, v):
        if isinstance(v, bpy.types.NodeSocket): s.nt.links.new(v, sock)
        elif v is not None:
            if hasattr(sock.default_value, "__len__") and not hasattr(v, "__len__"): v = (v,) * len(sock.default_value)
            elif hasattr(v, "__len__") and len(sock.default_value) == 4 and len(v) == 3: v = (*v, 1)
            sock.default_value = v
    def math(s, op, a, b=None, c=None, clamp=False):
        n = s.nt.nodes.new("ShaderNodeMath"); n.operation = op; n.use_clamp = clamp
        for i, v in enumerate((a, b, c)): s.set(n.inputs[i], v) if v is not None else None
        return n.outputs[0]
    def vmath(s, op, a, b=None, scale=None):
        n = s.nt.nodes.new("ShaderNodeVectorMath"); n.operation = op; s.set(n.inputs[0], a)
        if b is not None: s.set(n.inputs[1], b)
        if scale is not None: s.set(n.inputs["Scale"], scale)
        return n.outputs["Value"] if op in ("LENGTH", "DOT_PRODUCT", "DISTANCE") else n.outputs[0]
    def map(s, v, a, b, c=0., d=1., smooth=True): return s.node("ShaderNodeMapRange", {0: v, 1: a, 2: b, 3: c, 4: d}, interpolation_type='SMOOTHSTEP' if smooth else 'LINEAR').outputs[0]
    def mix(s, f, a, b, mode='MIX'):
        n = s.nt.nodes.new("ShaderNodeMix"); n.data_type = 'RGBA'; n.blend_type = mode; n.clamp_factor = True; i = {k.identifier: k for k in n.inputs}; s.set(i["Factor_Float"], f); s.set(i["A_Color"], a); s.set(i["B_Color"], b); return next(o for o in n.outputs if o.identifier == "Result_Color")
    def fmix(s, f, a, b): return s.math('ADD', a, s.math('MULTIPLY', f, s.math('SUBTRACT', b, a)))
    def noise(s, vec, scale, detail=3, rough=.55, col=False, dist=0.):
        n = s.node("ShaderNodeTexNoise", {"Vector": vec, "Scale": scale, "Detail": detail, "Roughness": rough, "Distortion": dist}); return n.outputs["Color" if col else 0]
    def img(s, path, vec, data=False, ext='REPEAT'):
        n = s.nt.nodes.new("ShaderNodeTexImage"); n.image = bpy.data.images.load(path, check_existing=True); n.extension = ext
        if data: n.image.colorspace_settings.name = 'Non-Color'
        if vec is not None: s.nt.links.new(vec, n.inputs[0])
        return n.outputs[0]
    def xf(s, vec, scale, rot=0., loc=(0, 0, 0)): return s.node("ShaderNodeMapping", {"Vector": vec, "Scale": (scale,) * 3 if not hasattr(scale, "__len__") else scale, "Rotation": (0, 0, rot), "Location": loc}).outputs[0]
    def sep(s, c): return s.node("ShaderNodeSeparateColor", {0: c}).outputs
def new_mat(name):
    m = bpy.data.materials.get(name)
    if m: return m, None
    m = bpy.data.materials.new(name); m.use_nodes = True; m.node_tree.nodes.clear(); return m, NT(m.node_tree)

def ground_material(far=False):
    """trampled snow, slush, mud, puddles with thin ice. Attribute g = (mud, snow thickness, water, how much it was walked on)"""
    m, n = new_mat("WORLD_ground_far" if far else "WORLD_ground")
    if n is None: return m
    pos = n.node("ShaderNodeNewGeometry").outputs["Position"]; g = n.node("ShaderNodeAttribute", attribute_name="g"); mud, snow, wat = n.sep(g.outputs["Color"])[:3]; comp = g.outputs["Alpha"]; wat = n.math("MULTIPLY", wat, n.fmix(n.map(n.node("ShaderNodeSeparateXYZ", {0: pos}).outputs[0], 51., 56., 1., 0.), 1., n.map(n.math("ADD", n.math("MULTIPLY", n.noise(pos, 11., 4), .66), n.math("MULTIPLY", n.noise(pos, 38., 3), .34)), .47, .58)));          # on the fight floor mud and slush break the water in the prints: ragged glints, no gold tiles
    dist = n.node("ShaderNodeCameraData").outputs["View Distance"]; calm = n.math('MULTIPLY', n.map(dist, 2.5, 9.), n.map(n.node("ShaderNodeSeparateXYZ", {0: pos}).outputs[0], 50., 57., 1., .12))          # fine speckle calms down with distance on the fight floor, the big patches stay
    n1 = n.noise(pos, 1.3, 4); n2 = n.noise(pos, 9., 3); n3 = n.noise(pos, 60., 3)
    # real scan of trampled snow + soil, two turned copies so nothing repeats
    pick = n.map(n.noise(pos, .55, 2), .46, .54); a = n.xf(pos, 1 / 2.1, .35); b = n.xf(pos, 1 / 2.9, 2.2, (3.1, 1.7, 0))
    scan = n.mix(pick, n.img(PH("snow_03", "snow_03_diff_4k.jpg"), a), n.img(PH("snow_03", "snow_03_diff_4k.jpg"), b)); sh = n.fmix(pick, n.img(PH("snow_03", "snow_03_disp_4k.png"), a, 1), n.img(PH("snow_03", "snow_03_disp_4k.png"), b, 1))
    lum = n.node("ShaderNodeRGBToBW", {0: scan}).outputs[0]; bare = n.fmix(n.math('MULTIPLY', calm, .72), n.map(lum, .62, .22), .55)
    # how much soil shows: the walked map decides, the scan and the noise give the edge
    k = n.math('ADD', n.math('MULTIPLY', mud, 1.25), n.math('MULTIPLY', n.math('SUBTRACT', bare, .55), n.math('MULTIPLY', n.math('ADD', mud, n.math('MULTIPLY', comp, .22)), .9))); k = n.math('ADD', k, n.math('MULTIPLY', n.math('SUBTRACT', n1, .5), n.math('MULTIPLY', comp, .5)))
    soil = n.map(k, .50, .98); slush = n.map(k, .14, .66)
    # colours (albedo). Snow never above .80
    clean = n.mix(n.map(n2, .3, .75), (.79, .80, .80), (.70, .725, .74)); dirty = n.mix(n.map(n3, .3, .7), (.62, .61, .595), (.45, .43, .40)); sn = n.mix(n.math('MULTIPLY', comp, n.map(n1, .25, .75, .25, .85)), clean, dirty)
    wetsnow = n.mix(n.map(n2, .35, .7), (.47, .45, .42), (.33, .305, .275)); mt = n.mix(pick, n.img(PH("brown_mud_03", "brown_mud_03_diff_4k.jpg"), a), n.img(PH("brown_mud_03", "brown_mud_03_diff_4k.jpg"), b)); dirt = n.mix(1., mt, n.mix(n.map(n1, .35, .7), (.50, .485, .465), (.84, .81, .77)), 'MULTIPLY'); dirt = n.mix(.55, dirt, n.node("ShaderNodeRGBToBW", {0: dirt}).outputs[0])          # black-brown, never rusty: wet red-brown under firelight reads as blood
   
    col = n.mix(soil, n.mix(slush, sn, wetsnow), dirt); col = n.mix(n.math('MULTIPLY', wat, .9), col, (.020, .026, .032))
    # it is snowing: a thin fresh veil on whatever is not wet
    veil = n.math('MULTIPLY', n.fmix(n.math('MULTIPLY', calm, .75), n.map(n.math('ADD', n.math('MULTIPLY', n.noise(pos, 26., 4), .75), n.math('MULTIPLY', n3, .35)), .36, .66), n.map(n.noise(pos, 5.5, 4), .32, .68)), n.map(n.noise(pos, .8, 3), .30, .66, .92, .28)); veil = n.math('MULTIPLY', veil, n.fmix(soil, 1., .55)); veil = n.math('MULTIPLY', veil, n.math('SUBTRACT', 1., wat)); col = n.mix(veil, col, (.68, .70, .72))
    rough = n.fmix(slush, n.fmix(comp, .72, .55), n.map(n2, .3, .7, .22, .55)); rough = n.fmix(soil, rough, n.map(n2, .35, .65, .38, .64)); rough = n.fmix(wat, rough, n.map(n.noise(pos, 22, 4), .42, .66, .10, .30))
    # relief below the mesh: scan height, lumps, grains (metres)
    h = n.math('MULTIPLY', n.math('SUBTRACT', sh, .5), n.fmix(comp, .003, .012)); h = n.math('ADD', h, n.math('MULTIPLY', n2, n.fmix(comp, .003, .007))); h = n.math('ADD', h, n.math('MULTIPLY', n3, n.fmix(soil, .0022, .0035)))
    if not far: h = n.math('ADD', h, n.math('MULTIPLY', n.noise(pos, 420., 2), n.map(dist, 1.5, 6., .0011, .0)))
    h = n.math('MULTIPLY', h, n.fmix(wat, 1., .06)); bump = n.node("ShaderNodeBump", {"Height": h, "Strength": 1., "Distance": 1.}).outputs[0]
    p = n.node("ShaderNodeBsdfPrincipled", {"Base Color": col, "Roughness": rough, "IOR": 1.33, "Normal": bump}); out = p.outputs[0]; n.set(p.inputs["Specular Tint"], n.mix(n.math('MAXIMUM', soil, wat), (1., 1., 1.), (.50, .80, 1.)))          # what wet mud mirrors of the fires turns gold, never red
    if not far:
        p.subsurface_method = 'RANDOM_WALK'; n.set(p.inputs["Subsurface Weight"], n.math('MULTIPLY', n.math('SUBTRACT', 1., slush), n.map(dist, 4., 9., .55, 0.))); p.inputs["Subsurface Radius"].default_value = (.9, 1., 1.25); p.inputs["Subsurface Scale"].default_value = .012
        # crystals: few tiny mirrors, each turned its own way
        v = n.node("ShaderNodeTexVoronoi", {"Vector": pos, "Scale": 900.}); r = n.sep(v.outputs["Color"]); on = n.math('MULTIPLY', n.math('GREATER_THAN', r[0], .965), n.math('MULTIPLY', n.math('SUBTRACT', 1., slush), n.map(dist, 1.5, 6., 1., .0)))
        nn = n.vmath('NORMALIZE', n.vmath('ADD', n.node("ShaderNodeNewGeometry").outputs["Normal"], n.vmath('SCALE', n.vmath('SUBTRACT', v.outputs["Color"], (.5, .5, .5)), scale=2.6)))
        gl = n.node("ShaderNodeBsdfAnisotropic", {"Color": (.9, .93, 1.), "Roughness": .10, "Normal": nn}); mx = n.node("ShaderNodeMixShader", {0: n.math('MULTIPLY', on, .5), 1: out, 2: gl.outputs[0]}); out = mx.outputs[0]
        # glitter of the crust farther off: bigger, rarer facets that flash and go out as we fly past
        v = n.node("ShaderNodeTexVoronoi", {"Vector": pos, "Scale": 210.}); r = n.sep(v.outputs["Color"]); on = n.math('MULTIPLY', n.math('MULTIPLY', n.math('GREATER_THAN', r[1], .982), n.math('LESS_THAN', v.outputs["Distance"], .30)), n.math('MULTIPLY', n.math('SUBTRACT', 1., slush), n.math('MULTIPLY', n.map(dist, 2., 4., 0., 1.), n.map(dist, 9., 20., 1., 0.)))); nn = n.vmath('NORMALIZE', n.vmath('ADD', n.node("ShaderNodeNewGeometry").outputs["Normal"], n.vmath('SCALE', n.vmath('SUBTRACT', v.outputs["Color"], (.5, .5, .5)), scale=1.5))); gl = n.node("ShaderNodeBsdfAnisotropic", {"Color": (.95, .97, 1.), "Roughness": .06, "Normal": nn}); mx = n.node("ShaderNodeMixShader", {0: n.math('MULTIPLY', on, .8), 1: out, 2: gl.outputs[0]}); out = mx.outputs[0]
    n.node("ShaderNodeOutputMaterial", {"Surface": out}); return m

def scatter(S, name, coll, P3, rz, sc, k, tilt=None):
    """instances of the objects of a collection (index k, alphabetical) on points"""
    from snow import _cloud_mesh, _scatter
    if not len(P3): return None
    e = np.zeros((len(P3), 3), np.float32); e[:, 2] = rz
    if tilt is not None: e[:, :2] = tilt
    o = bpy.data.objects.new("WORLD_" + name, _cloud_mesh("WORLD_" + name, np.asarray(P3, np.float32), s=np.broadcast_to(np.asarray(sc, np.float32), (len(P3),)).copy(), k=np.asarray(k, np.int32), e=e)); S.scene.collection.objects.link(o); m = o.modifiers.new("gn", 'NODES'); m.node_group = _scatter("WORLD_" + name, coll); return o
def _spread(g, xy, dist, taken=None):
    """drop points that are closer than dist to an earlier one"""
    out = list(taken) if taken is not None else []; n0 = len(out); cell = {}
    for i, q in enumerate(out): cell.setdefault((int(q[0] // dist), int(q[1] // dist)), []).append(q)
    keep = []
    for i, q in enumerate(xy):
        c = (int(q[0] // dist), int(q[1] // dist))
        if any((q[0] - r[0]) ** 2 + (q[1] - r[1]) ** 2 < dist * dist for a in (-1, 0, 1) for b in (-1, 0, 1) for r in cell.get((c[0] + a, c[1] + b), ())): continue
        cell.setdefault(c, []).append(q); keep.append(i)
    return np.array(keep, int)
def forest(S):
    g = np.random.default_rng(61); lib = {k: S.asset("publish/WORLD_TREES.blend", "WT_" + k) for k in ("big", "far", "bush", "bare")}
    # behind B: a dark wall of cedars, opening a little over the road
    n = 900; x = -g.uniform(13.5, 62, n); y = g.uniform(-66, 66, n); ok = (np.abs(y - road_y(x)) > 3.2 + .05 * -x) & (x < -13.5 - 5 * np.exp(-(y / 9.) ** 2) - 3 * vn(y / 7, 3)); xy = np.stack([x, y], 1)[ok]; xy = xy[_spread(g, xy, 3.4)]
    # both sides of the valley: the first rows are real trees
    n = 2600; x = g.uniform(-60, 128, n); s = g.choice([-1, 1], n); y = s * (66 + 26 * g.random(n) ** 1.3 + 7 * fbm(x / 17, s, 91, 3)); q = np.stack([x, y], 1)[fbm(x / 14, y / 14, 93, 3) > -.22]; xy = np.concatenate([xy, q[_spread(g, q, 4.2)]]); z = terrain(xy[:, 0], xy[:, 1]) - .1; m = len(xy)
    scatter(S, "cedars", lib["big"], np.column_stack([xy, z]), g.uniform(0, 6.28, m), g.uniform(.55, 1.08, m), g.integers(0, 5, m))
    # hills: woods in patches
    n = 26000; x = g.uniform(-260, 700, n); y = g.uniform(-420, 420, n); ok = ((np.abs(y) > 92) | (x > 190) | (x < -62)) & (fbm(x / 60, y / 60, 95, 4) > -.03 + .10 * np.clip((x - 200) / 300, 0, 1)); x, y = x[ok], y[ok]; m = len(x)
    scatter(S, "woods", lib["far"], np.column_stack([x, y, terrain(x, y) - .5]), g.uniform(0, 6.28, m), g.uniform(.5, 1.0, m), g.integers(0, 3, m))
    n = 260; x = -g.uniform(11, 34, n); y = g.uniform(-40, 40, n); ok = np.abs(y - road_y(x)) > 3.0; x, y = x[ok], y[ok]; m = len(x); scatter(S, "bushes", lib["bush"], np.column_stack([x, y, terrain(x, y) + .02]), g.uniform(0, 6.28, m), g.uniform(.5, 1.3, m), g.integers(0, 4, m))
    # single bare trees: marks in the empty middle distance
    B = [(68.5, -15.5, 1.05, 0, .4), (72., 17.5, .9, 1, 2.2), (80., 30., 1.1, 2, 4.), (53., -25., 1.05, 0, 1.2), (37., 24., .95, 1, 5.2), (92., -27., 1.1, 0, 3.), (104., 20., 1., 2, .8), (12., -30., 1., 1, 2.8), (108., -34., .95, 0, 5.), (88., 41., 1.05, 1, 1.)]
    B = np.array(B); scatter(S, "bare", lib["bare"], np.column_stack([B[:, :2], terrain(B[:, 0], B[:, 1])]), B[:, 4], B[:, 2], B[:, 3].astype(int))
def vn(a, s):
    from ground import vnoise
    return vnoise(a, 0 * a + .5, s)
def tread(x, y):
    """rough copy of ground_sim.tread: where men fought"""
    a = .55 * ss(-34, -8, x) * (1 - ss(-4, 1, x)) + .72 * ss(-2, 4, x) * (1 - ss(20, 27, x)) + 1.0 * ss(21, 28, x) * (1 - ss(46, 55, x)) + .55 * ss(78, 81, x) * (1 - ss(83, 86, x)) + .75 * ss(82, 88, x) * (1 - ss(108, 122, x)); return a * (1 - .55 * ss(45, 70, np.abs(y)))
def litter(S):
    g = np.random.default_rng(71); L = lambda k: S.asset("publish/WORLD_PROPS.blend", "WP_" + k); men = []
    try:
        import json; men = [(float(v["x"]), float(v["y"])) for v in _walk(json.load(open(P("core", "fighters.json")))) if "x" in v and "y" in v]
    except Exception: pass
    men = np.array(men + [(0., 0.), (80.15, 0.)])
    def pick(n, fn, wide=7., keep=.45):
        x = g.uniform(-28, 112, n); y = np.where(g.random(n) < .55, g.normal(0, wide, n), g.uniform(-45, 45, n)); ok = g.random(n) < fn(x, y); x, y = x[ok], y[ok]; d = np.min(np.hypot(x[:, None] - men[:, 0], y[:, None] - men[:, 1]), 1); q = d > keep; return x[q], y[q]
    openg = lambda x, y: ss(53, 58, x) * (1 - ss(74, 79, x))
    x, y = pick(900, lambda x, y: .30 * tread(x, y) ** 2 + .05 * openg(x, y)); x = np.append(x, (62.6, 65.1, 66.0, 59.2, 70.4, 73.6)); y = np.append(y, (2.7, -2.1, 3.6, -3.4, 1.9, -2.9)); m = len(x)
    scatter(S, "arrows", L("arrow"), np.column_stack([x, y, ground_z(x, y) + .01]), g.normal(3.3, .7, m), g.uniform(.95, 1.05, m), g.integers(0, 5, m), np.stack([g.normal(0, .13, m), g.normal(0, .13, m)], 1))
    x, y = pick(420, lambda x, y: .35 * tread(x, y) ** 2); m = len(x); scatter(S, "spears", L("spear"), np.column_stack([x, y, ground_z(x, y) + .012]), g.uniform(0, 6.28, m), 1., g.integers(0, 4, m), np.stack([g.uniform(0, 6.28, m) * 0, g.normal(0, .012, m)], 1))
    x, y = pick(330, lambda x, y: .30 * tread(x, y) ** 2); m = len(x); dz = .035 * g.random(m); tw = g.uniform(0, 6.28, m); sz = g.uniform(.94, 1.06, m); ks = ~((np.abs(y) < 7) & (x > 2) & (x < 57)) * g.integers(0, 3, m); tl = g.normal(0, .20, (m, 2)); ok = ~((x > 22) & (x < 58) & (np.abs(y) < 13))          # none on the battle ground: snowed over with a dark hole they read as skulls (f301-325)
    scatter(S, "hats", L("hat"), np.column_stack([x, y, ground_z(x, y) - .005 - dz])[ok], tw[ok], sz[ok], ks[ok], tl[ok]); print("WORLD hats", int(ok.sum()), "of", m)
    x, y = pick(150, lambda x, y: .30 * tread(x, y) ** 2, 9., .8); ok = (np.abs(y) > 2.2) & (x < 55); x, y = x[ok], y[ok]; m = len(x); ks = np.where(g.random(m) < .12, 0, g.integers(1, 3, m)); tw = g.uniform(0, 6.28, m); ok = ~((x > 22) & (np.abs(y) < 20)); scatter(S, "shields", L("shield"), np.column_stack([x, y, ground_z(x, y) - .01])[ok], tw[ok], 1., ks[ok])          # none by the burning cart: the snow on a lying board shone there like a white card (f412-436)
    x, y = pick(260, lambda x, y: .4 * tread(x, y) ** 2, 8.); m = len(x); scatter(S, "rags", L("rag"), np.column_stack([x, y, ground_z(x, y) - .012]), g.uniform(0, 6.28, m), g.uniform(.7, 1.2, m), g.integers(0, 3, m))
    x, y = pick(2600, lambda x, y: .5 * tread(x, y), 5., .1); m = len(x); scatter(S, "straw", L("straw"), np.column_stack([x, y, ground_z(x, y) + .012]), g.uniform(0, 6.28, m), g.uniform(.6, 1.2, m), g.integers(0, 3, m))
    # what a camera at eye height finds on the fight floor: snapped spears that still stand, trampled straw
    def lay(k, P): P = np.array(P, float); scatter(S, "s_" + k, L(k), np.column_stack([P[:, :2], ground_z(P[:, 0], P[:, 1])]), P[:, 2], P[:, 3], P[:, 4].astype(int), P[:, 5:7])
    # no loose helmets: out of focus on the lane they read as something else
    q = np.random.default_rng(90); n = 46; x = q.uniform(4, 50, n); y = q.normal(0, 3.2, n); y = np.where(np.abs(y) < .75, np.sign(y + 1e-6) * (.75 + np.abs(y)), y); lay("stake", np.column_stack([x, y, q.uniform(0, 6.28, n), q.uniform(.85, 1.1, n), q.integers(0, 3, n), q.normal(0, .06, (n, 2))]))
    n = 60; x = q.uniform(5, 50, n); y = q.normal(0, 2.6, n); lay("heap", np.column_stack([x, y, q.uniform(0, 6.28, n), q.uniform(.7, 1.5, n), q.integers(0, 2, n), 0 * x, 0 * x]))
    # dry grass that looks out of the snow: tufts in families
    c = g.uniform((-28, -45), (112, 45), (520, 2)); c = np.concatenate([c, g.uniform((52, -14), (78, 14), (46, 2))]); q = (c[g.integers(0, len(c), 9000)] + g.normal(0, .55, (9000, 2))); f = np.clip(1.1 - 1.3 * tread(q[:, 0], q[:, 1]), .04, 1) * .8; q = q[(g.random(len(q)) < f) & (np.abs(q[:, 1]) > .5)]; m = len(q); rz, sc, k, tl = g.uniform(0, 6.28, m), g.uniform(.45, 1.25, m) * np.where(g.random(m) < .5, .7, 1), g.integers(0, 6, m), g.normal(0, .10, (m, 2))
    h = np.random.default_rng(73); keep = ~((q[:, 0] > 53) & (q[:, 0] < 79.5) & (np.abs(q[:, 1]) < 15)); A = []          # the empty snow: a few real clumps, tall in the middle and thin at the rim, long bare drifts between them
    for cx, cy, n, r, big in ((56.4, -4.9, 26, .55, 1.5), (58.2, 5.6, 40, .80, 1.8), (60.4, -7.8, 60, 1.1, 2.0), (63.6, 7.4, 18, .45, 1.3), (65.2, -5.6, 14, .35, 1.6), (66.9, 5.9, 34, .60, 1.5), (68.6, -9.2, 70, 1.3, 2.1), (71.8, 7.6, 46, .85, 1.9), (74.4, 3.6, 9, .30, 1.1), (75.4, -8.0, 38, .80, 1.7), (77.6, 6.4, 24, .55, 1.4), (61.8, 11.5, 60, 1.3, 1.9), (70.2, 12.6, 50, 1.2, 1.8), (62.0, -2.6, 5, .22, 1.0)):
        a = h.normal(0, 1, (n, 2)); d = np.hypot(a[:, 0], a[:, 1]); A.append(np.column_stack([cx + a[:, 0] * r * .62, cy + a[:, 1] * r * 1.35, np.clip(big * (1.05 - .36 * d), .42, None) * h.uniform(.75, 1.2, n)]))
    A.append(np.column_stack([h.uniform(54, 79, 26), h.uniform(-13, 13, 26), h.uniform(.35, .6, 26)])); A = np.concatenate(A); A = A[np.abs(A[:, 1]) > .6]; m = len(A)
    q = np.concatenate([q[keep], A[:, :2]]); scatter(S, "grass", L("grass"), np.column_stack([q, ground_z(q[:, 0], q[:, 1]) + .005]), np.append(rz[keep], h.uniform(0, 6.28, m)), np.append(sc[keep], A[:, 2]), np.append(k[keep], h.integers(0, 6, m)), np.concatenate([tl[keep], h.normal(0, .13, (m, 2))]))
    # stories in the empty field: a cart that broke down, two fallen banners, bales, a volley that fell short
    def put(k, P):
        P = np.array(P, float); scatter(S, "s_" + k, L(k), np.column_stack([P[:, :2], ground_z(P[:, 0], P[:, 1]) + P[:, 2]]), P[:, 3], P[:, 4], P[:, 5].astype(int), P[:, 6:8])
    put("cart", [(67.6, 4.9, -.10, 2.75, 1.05, 0, .05, -.04)]); put("bale", [(66.4, 3.7, -.05, .7, 1., 0, .1, .05), (69.3, 5.9, -.09, 2.1, 1., 1, .0, .3)]); put("banner", [(61.0, -3.7, .012, .35, 1., 0, 0, 0), (70.9, -4.4, .012, 2.5, 1., 1, 0, 0)])
    q = np.concatenate([np.random.default_rng(5).normal((64.4, 3.0), (1.5, .85), (13, 2)), np.random.default_rng(6).normal((72.6, -3.1), (1.7, .8), (11, 2))]); m = len(q); scatter(S, "volley", L("arrow"), np.column_stack([q, ground_z(q[:, 0], q[:, 1]) + .01]), g.normal(3.3, .22, m), g.uniform(.96, 1.04, m), g.integers(0, 5, m), np.stack([g.normal(0, .08, m), g.normal(.12, .08, m)], 1))
    # field fence along the empty snow, half fallen
    fx = np.arange(56, 78, 1.75); fy = -8.6 + .9 * np.sin(fx * .21) + .1 * g.normal(size=len(fx)); ok = g.random(len(fx)) > .22; fx, fy = fx[ok], fy[ok]; m = len(fx); scatter(S, "fence", L("fence"), np.column_stack([fx, fy, ground_z(fx, fy)]), np.arctan(.9 * .21 * np.cos(fx * .21)) + g.normal(0, .05, m), 1., g.integers(0, 3, m), g.normal(0, .05, (m, 2)))
    # clods kicked loose
    x, y = pick(30000, lambda x, y: .55 * np.minimum(tread(x, y), 1) * (np.abs(y) < 12), 4., .0); q = fbm(x / .9, y / .7, 177, 3) > .10; x, y = x[q], y[q]; m = len(x); s = np.clip(np.exp(g.normal(np.log(.020), .55, m)), .006, .075); scatter(S, "clods", S.asset("publish/CLODS.blend", "CL_bits"), np.column_stack([x, y, ground_z(x, y) + .010 + s * .22]), g.uniform(0, 6.28, m), s, np.where(s > .03, g.integers(0, 8, m), g.integers(0, 12, m)), g.uniform(0, 6.28, (m, 2)))
def _walk(o):
    if isinstance(o, dict):
        yield o
        for v in o.values(): yield from _walk(v)
    elif isinstance(o, list):
        for v in o: yield from _walk(v)
def build(S):
    c = append_collection("publish/WORLD_GROUND.blend", "WORLD_GROUND"); near, far = ground_material(), ground_material(True)
    for t, (x0, x1) in enumerate(((-9, 24), (24, 44), (44, 64), (64, 88))):          # tiles no rendered frame can see stay out of memory
        o = next((q for q in c.objects if q.name.startswith(f"WG_near{t}")), None); gx, gy = np.meshgrid(np.arange(x0, x1 + .1, 2.), (-8.5, -5, -2.5, -1, 0, 1, 2.5, 5, 8.5)); a, b = S.window(np.stack([gx.ravel(), gy.ravel(), 0 * gx.ravel()], 1), 1.2, near=4.)
        if o and not S.needs(int(a.min()) - 2, int(b.max()) + 2): me = o.data; bpy.data.objects.remove(o); bpy.data.meshes.remove(me); print("WORLD ground tile", t, "left out")
    for o in c.objects: o.data.materials.clear(); o.data.materials.append(near if o.name.startswith("WG_near") else far)
    if S.needs(97, 864): append_collection("publish/WORLD_FORT.blend", "WORLD_FORT")
    forest(S); litter(S)
