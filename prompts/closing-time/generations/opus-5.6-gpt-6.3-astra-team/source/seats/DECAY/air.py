"""Cobwebs, hanging dust threads, motes in the light, falling drops. All movement is a function of the frame (DECAY_sway)."""
from soup import *
import litter as lt, plants as pl, decay as dk, json
R = np.random.default_rng(404)
def M_web(): return lt.mat("DECAY_web", lambda g: g.diffuse(g.mixc((.30, .28, .25), (.16, .145, .125), g.attr("rnd")), 1.0))
def M_mote():
    def b(g): e = g.node("ShaderNodeBsdfDiffuse"); e.inputs[0].default_value = (.75, .72, .66, 1); t = g.node("ShaderNodeBsdfTranslucent"); t.inputs[0].default_value = (.75, .72, .66, 1); return g.mixs(.5, dk.V(g, e.outputs[0]), dk.V(g, t.outputs[0]))
    return lt.mat("DECAY_mote", b)
def M_drop(): return lt.mat("DECAY_drop", lambda g: g.mixs(g.fresnel(1.33), g.diffuse((.02, .02, .02)), g.glossy((1, 1, 1), .0)))
def thread(S, p, L, r, w=.0007, sagx=0.0):
    """one hanging dust thread, lumpy"""
    n = 7; t = np.linspace(0, 1, n); a = r.uniform(0, 6.28); P = np.c_[p[0] + math.cos(a) * .05 * L * np.sin(t * r.uniform(1, 4)), p[1] + math.sin(a) * .05 * L * np.sin(t * r.uniform(1, 4)), p[2] - L * t]; v, f = tube(P, w * (1 + .9 * r.random(n)) * (1.2 - .6 * t), 3); S.add(v, f, M_web(), rnd=[r.random()], sway=np.append(np.repeat(t ** 1.3, 3), 1.0))
def strand(S, a, b, r, sag=.12, w=.0008, dust=.5):
    """a loaded cobweb strand between two points, with clumps and short rags"""
    a, b = np.array(a, float), np.array(b, float); L = np.linalg.norm(b - a); n = max(6, int(L / .05)); t = np.linspace(0, 1, n); P = a + (b - a) * t[:, None]; P[:, 2] -= sag * L * 4 * t * (1 - t) * r.uniform(.6, 1.3); P += r.normal(0, .002, P.shape); s = np.sin(t * np.pi); v, f = tube(P, w * (1 + r.random(n) ** 3 * 3), 3); S.add(v, f, M_web(), rnd=[r.random()], sway=np.append(np.repeat(s * .8, 3), 0.0))
    for i in range(1, n - 1):
        if r.random() < dust: thread(S, P[i], r.exponential(.035) + .008, r, w * .8)
def corner_web(S, c, u, v, size, r, spokes=9):
    """old sheet web in a corner: c corner point, u and v the two edge directions"""
    c, u, v = np.array(c, float), pl.nrm(np.array(u, float)), pl.nrm(np.array(v, float)); E = []
    for k in range(spokes): a = k / (spokes - 1) * math.pi / 2; E.append(c + (u * math.cos(a) + v * math.sin(a)) * size * r.uniform(.6, 1.05))
    for e in E: strand(S, c, e, r, .03, .0005, .12)
    for q in np.linspace(.2, .95, 8):
        for k in range(spokes - 1):
            if r.random() < .8: strand(S, c + (E[k] - c) * q, c + (E[k + 1] - c) * q, r, .10, .0004, .1)
def build(Z):
    C, K, E, F = Soup(), Soup(), Soup(), Soup(); r = R
    # threads under the gallery edges, both sides, and from the tube bars and ceiling grid of the void
    for k in range(520):
        x = r.uniform(4.2, 39.5); s = r.choice([-1, 1]); y = s * (ct.VOID_Y + r.uniform(-.02, .05)); S = K if x < 29.5 else E
        if np.sin(x * 1.9 + s) + np.sin(x * .73) > -.35: thread(S, (x, y, 4.12), min(r.exponential(.07) + .02, .45), r, r.uniform(.0005, .0011))
    for b, (x, t0, t1) in ct.BANKS.items():
        if 7 < x < 40:
            for k in range(44): thread(K if x < 29.5 else E, (x + r.uniform(-.06, .06), r.uniform(-3.25, 3.25), ct.BAR_Z - .03), min(r.exponential(.10) + .03, .7), r, r.uniform(.0006, .0014))
    # long loaded strands: rail to rail corners, clock post, palms to walls, blade signs to the soffit, benches
    for a, b, S, sag in [((.10, .06, 2.55), (.02, .30, 2.98), C, .10), ((-.08, -.08, 2.3), (.05, -.32, 2.98), C, .16), ((6.0, 5.1, 2.9), (6.9, 3.65, 4.15), C, .10), ((6.3, -5.0, 3.0), (7.4, -3.62, 4.15), C, .12), ((6.3, -5.9, 2.4), (6.9, -6.98, 2.9), C, .14), ((12.4, -5.0, 3.35), (13.1, -5.9, 3.9), K, .18), ((12.0, -5.0, 3.3), (11.2, -4.6, 4.18), K, .12), ((15.5, 5.0, 3.3), (16.3, 5.9, 3.95), K, .16),
                         ((21.4, -5.0, 3.3), (22.2, -5.9, 3.9), K, .15), ((25.5, 5.0, 3.3), (24.7, 5.9, 3.95), K, .15), ((16.05, -4.93, .40), (16.05, -4.93, .04), K, .0), ((17.6, -4.47, .39), (17.2, -4.47, .02), K, .1), ((29.6, -1.55, .9), (29.2, -1.9, .02), E, .1), ((29.6, .02, .95), (29.55, .9, .9), E, .15), ((36.6, 4.6, 2.3), (35.6, 5.95, 2.9), E, .12)]:
        for k in range(4): strand(S, np.array(a) + r.normal(0, .03, 3), np.array(b) + r.normal(0, .05, 3), r, sag * r.uniform(.6, 1.5))
    for k in range(26):                                                  # soffit corners behind the fascias
        x = r.uniform(8, 41); s = r.choice([-1, 1]); corner_web(K if x < 29.5 else E, (x, s * 5.98, 4.19), (r.choice([-1, 1]), 0, 0), (0, 0, -1), r.uniform(.12, .38), r)
    for x, y, z, u, v in ((7.52, 3.70, 4.1, (0, 1, 0), (0, 0, -1)), (7.52, -3.70, 4.1, (0, -1, 0), (0, 0, -1)), (4.25, -6.98, 4.15, (1, 0, 0), (0, 0, -1)), (4.25, 6.98, 4.15, (1, 0, 0), (0, 0, -1))): corner_web(C, (x, y, z), u, v, .5, r, 12)
    for k in range(130): thread(F, (41.45, r.uniform(-6.9, 6.9), 9.38), r.exponential(.10) + .03, r, r.uniform(.0006, .0013))
    for k in range(18): x = r.uniform(43, 65); y = r.uniform(-11, 11); z = ct.FOOD_ROOF_Z[0] + (x - 41.5) / 24 * 3 - .12; strand(F, (x, y, z), (x + r.normal(0, .8), y + r.normal(0, .8), z - .05), r, .25, .0011, .8)
    for S, n in ((C, "COURT"), (K, "CONC"), (E, "ESC"), (F, "FOOD")): pl.sway(S.obj(f"DECAY_webs_{n}", Z[n], True), Flutter=.022, Bend=0, Z0=0, Height=1, Speed=.8, Calm=.18); print("webs", n, S.tris())
    # motes: denser where light falls. Around the path (0.35 to 4 m from the lens), and a dense small cloud in front of the opening macro
    cam = ct.load("camera.json"); P = np.array([c["pos"] for c in cam["frames"]]); q = np.array([c["quat"] for c in cam["frames"]]); v, f = lt.blob(1, .3); f = [t for t in f]
    ov = np.array([(1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1)]) * np.array([1, .6, .8]); of = [(4, 0, 2), (4, 2, 1), (4, 1, 3), (4, 3, 0), (5, 2, 0), (5, 1, 2), (5, 3, 1), (5, 0, 3)]
    def fwd(i): w, x, y, z = q[i]; return np.array([-2 * (x * z + w * y), -2 * (y * z - w * x), -(1 - 2 * (x * x + y * y))])
    M = {k: Soup() for k in ("COURT", "CONC", "ESC", "FOOD")}
    def cloud(S, pts, lo, hi): m = len(pts); s = np.exp(r.uniform(math.log(lo), math.log(hi), m)); S.add(ov, of, M_mote(), (rotz(r.uniform(0, 6, m)) @ rotx(r.uniform(0, 6, m))) * s[:, None, None], pts, sway=np.ones(6), smooth=False)
    i0 = r.integers(0, 100, 1500); d = r.uniform(.12, 3.2, 1500); c0 = P[i0] + np.array([fwd(i) for i in i0]) * d[:, None] + r.normal(0, 1, (1500, 3)) * (d * .42)[:, None]; c0 = c0[~((np.abs(c0[:, 0]) < .5) & (np.abs(c0[:, 1]) < .5) & (np.abs(c0[:, 2] - 3.4) < .55))]; cloud(M["COURT"], c0, .00007, .00032)
    i1 = r.integers(100, 1440, 5200); d = .45 + 4.0 * r.random(5200) ** .7; c1 = P[i1] + np.array([fwd(i) for i in i1]) * d[:, None] + r.normal(0, 1, (5200, 3)) * (d * .5)[:, None]
    for z, a, b in (("COURT", -99, 7.5), ("CONC", 7.5, 29.5), ("ESC", 29.5, 41.5), ("FOOD", 41.5, 99)): g = (c1[:, 0] >= a) & (c1[:, 0] < b); cloud(M[z], c1[g], .00018, .00062)
    for k, S in M.items(): pl.sway(S.obj(f"DECAY_motes_{k}", Z[k], True), Flutter=.11, Bend=0, Z0=0, Height=1, Speed=.10, Calm=.55); print("motes", k, S.tris())
    # drops: fall for the frames before every DRIP event
    v, f = tube(np.c_[np.zeros(7), np.zeros(7), np.linspace(-1, 1, 7)] , np.array([.05, .6, .9, 1, .85, .5, .1]), 8); me = bpy.data.meshes.new("DECAY_drop"); me.from_pydata([tuple(p * [1, 1, 1.25]) for p in v], [], f); me.materials.append(M_drop()); me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
    for e in ct.events():
        if not e["id"].startswith("DRIP"): continue
        x, y, z = e["pos"]; f0 = e["frame"]; top = (9.4 if abs(y) < 3.6 else 4.2) if z < 3 else 10.6; h = top - z; T = math.sqrt(2 * h / 9.81); o = bpy.data.objects.new("DECAY_" + e["id"], me); Z["FOOD" if x > 41.5 else "COURT" if x < 7.5 else "CONC"].objects.link(o); n = int(T * 24)
        for k in range(n + 2): fr = f0 - n - 1 + k; t = max(0, T - (f0 - fr) / 24); o.location = (x, y, max(z - .01, top - 4.905 * t * t)); o.keyframe_insert("location", frame=fr)
        for fr, s in ((f0 - n - 2, 0), (f0 - n - 1, .0028), (f0, .0028), (f0 + 1, 0)): o.scale = (s,) * 3; o.keyframe_insert("scale", frame=fr)
        try:
            for c in dk._fcurves(o):
                for kp in c.keyframe_points: kp.interpolation = "CONSTANT" if "scale" in c.data_path else "LINEAR"
        except Exception as ex: print(ex)
