p="core/world.py"; s=open(p,encoding="utf-8").read()
a=s.index("def build(S):")
s=s[:a]+'''def scatter(S, name, coll, P3, rz, sc, k, tilt=None):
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
    B = [(68.5, -15.5, 1.05, 0, .4), (61., 19.5, .9, 1, 2.2), (74., 23., 1.1, 2, 4.), (47., -24., 1.05, 0, 1.2), (30., 21., .95, 1, 5.2), (92., -27., 1.1, 0, 3.), (104., 20., 1., 2, .8), (13., -27., 1., 1, 2.8), (108., -34., .95, 0, 5.), (88., 41., 1.05, 1, 1.)]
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
    x, y = pick(330, lambda x, y: .30 * tread(x, y) ** 2); m = len(x); scatter(S, "hats", L("hat"), np.column_stack([x, y, ground_z(x, y) - .005]), g.uniform(0, 6.28, m), g.uniform(.94, 1.06, m), g.integers(0, 3, m), g.normal(0, .08, (m, 2)))
    x, y = pick(170, lambda x, y: .30 * tread(x, y) ** 2, 9., .8); ok = np.abs(y) > 1.6; x, y = x[ok], y[ok]; m = len(x); scatter(S, "shields", L("shield"), np.column_stack([x, y, ground_z(x, y) - .01]), g.uniform(0, 6.28, m), 1., g.integers(0, 3, m))
    x, y = pick(260, lambda x, y: .4 * tread(x, y) ** 2, 8.); m = len(x); scatter(S, "rags", L("rag"), np.column_stack([x, y, ground_z(x, y) - .012]), g.uniform(0, 6.28, m), g.uniform(.7, 1.2, m), g.integers(0, 3, m))
    x, y = pick(2600, lambda x, y: .5 * tread(x, y), 5., .1); m = len(x); scatter(S, "straw", L("straw"), np.column_stack([x, y, ground_z(x, y) + .012]), g.uniform(0, 6.28, m), g.uniform(.6, 1.2, m), g.integers(0, 3, m))
    # dry grass that looks out of the snow: tufts in families
    c = g.uniform((-28, -45), (112, 45), (520, 2)); c = np.concatenate([c, g.uniform((52, -14), (78, 14), (46, 2))]); q = (c[g.integers(0, len(c), 9000)] + g.normal(0, .55, (9000, 2))); f = np.clip(1.1 - 1.3 * tread(q[:, 0], q[:, 1]), .04, 1) * .8; q = q[(g.random(len(q)) < f) & (np.abs(q[:, 1]) > .5)]; m = len(q); scatter(S, "grass", L("grass"), np.column_stack([q, ground_z(q[:, 0], q[:, 1]) + .005]), g.uniform(0, 6.28, m), g.uniform(.45, 1.25, m) * np.where(g.random(m) < .5, .7, 1), g.integers(0, 6, m), g.normal(0, .10, (m, 2)))
    # field fence along the empty snow, half fallen
    fx = np.arange(56, 78, 1.75); fy = -8.6 + .9 * np.sin(fx * .21) + .1 * g.normal(size=len(fx)); ok = g.random(len(fx)) > .22; fx, fy = fx[ok], fy[ok]; m = len(fx); scatter(S, "fence", L("fence"), np.column_stack([fx, fy, ground_z(fx, fy)]), np.arctan(.9 * .21 * np.cos(fx * .21)) + g.normal(0, .05, m), 1., g.integers(0, 3, m), g.normal(0, .05, (m, 2)))
    # clods kicked loose
    x, y = pick(30000, lambda x, y: .55 * np.minimum(tread(x, y), 1) * (np.abs(y) < 12), 4., .0); m = len(x); s = np.clip(np.exp(g.normal(np.log(.026), .55, m)), .008, .11); scatter(S, "clods", S.asset("publish/CLODS.blend", "CL_bits"), np.column_stack([x, y, ground_z(x, y) + .010 + s * .22]), g.uniform(0, 6.28, m), s, g.integers(0, 12, m), g.uniform(0, 6.28, (m, 2)))
def _walk(o):
    if isinstance(o, dict):
        yield o
        for v in o.values(): yield from _walk(v)
    elif isinstance(o, list):
        for v in o: yield from _walk(v)
def build(S):
    c = append_collection("publish/WORLD_GROUND.blend", "WORLD_GROUND"); near, far = ground_material(), ground_material(True)
    for o in c.objects: o.data.materials.clear(); o.data.materials.append(near if o.name.startswith("WG_near") else far)
    if S.needs(97, 864): append_collection("publish/WORLD_FORT.blend", "WORLD_FORT")
    forest(S); litter(S)
'''
open(p,"w",encoding="utf-8").write(s)
p="work/WORLD/build_clods.py"; s=open(p,encoding="utf-8").read()
if "CL_bits" not in s:
    s=s.replace('publish("CLODS")','''cb = coll("CL_bits")          # light lumps for the ground, 1 m wide: 0-4 mud, 5-9 slush, 10-11 snow
for i in range(12):
    q = bv * (1 + .6 * (R.random((len(bv), 1)) - .5)) * R.uniform(.55, 1., 3); me = mesh(f"WORLD_bit{i:02d}", q, bf, np.full(len(q), R.random())); me.materials.clear(); me.materials.append(MT["mud" if i < 5 else "slush" if i < 10 else "snow"]); cb.objects.link(bpy.data.objects.new(f"WORLD_bit{i:02d}", me))
publish("CLODS")''',1)
    open(p,"w",encoding="utf-8").write(s)
