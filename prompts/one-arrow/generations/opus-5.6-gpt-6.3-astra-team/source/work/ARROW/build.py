"""publish/ARROW.blend: ARROW_A, ARROW_FOE.   tools/q.py cpu -- --python work/ARROW/build.py -- [nopub]"""
import sys, os; sys.path.insert(0, 'core'); sys.path.insert(0, 'work/ARROW')
from common import *
import numpy as np, geo as G, mats as M, math, importlib
reset(); sc = bpy.context.scene; import cam; C1 = [float(x) for x in cam.at(1)['loc']]
def props(o, **k):
    for a, b in dict(dict(frost=1., soot=0., ember=0., wet=1., dust=0., mir=0., close=0., efire=0., mir2=0., env=0., enva=0., envc=0., ready=0., fric=0., cx=C1[0], cy=C1[1], cz=C1[2]), **k).items(): o[a] = float(b)
def drops(name, mat, seed=5, n=26):
    """melted snow: flat sessile drops on the flats, merged into one mesh"""
    r = np.random.default_rng(seed); ac = G.Acc(); pts = []
    for i in range(4000):
        if len(pts) >= n: break
        s = .080 * (r.random() ** .55) * .97 + .003; rad = float(np.clip(np.exp(r.normal(-7.35, .55)), .00016, .0016)); side = r.choice([1, -1]); up = r.choice([1, -1]); w = float(G.pc(G.W_A, np.array([s / .08]))[0]) * 1e-3; h = float(G.pc(G.H_A, np.array([s / .08]))[0]) * 1e-3
        u = r.random() * .82 + .06
        if (1 - u) * w < rad * 1.25 or u * w < rad * .8: continue
        y = side * u * w
        if any(abs(s - q[0]) + abs(y - q[1]) < 1.15 * (rad + q[2]) and q[3] == up for q in pts): continue
        pts.append((s, y, rad, up)); z0 = h * (1 - u) + .06 * h * math.sin(math.pi * u) * .5 + 1e-6; sl = -h / w * side
        m, k = 14, 28; a = np.linspace(0, 2 * np.pi, k, endpoint=False); q = np.linspace(1e-3, 1, m); el = 1 + r.random() * .5; ph = r.random() * 6; wob = 1 + .10 * np.sin(2 * a + ph) + .06 * np.sin(3 * a + 2 * ph); H = rad * (.42 + .2 * r.random())
        X = q[:, None] * rad * wob * el * np.cos(a); Y = q[:, None] * rad * wob * np.sin(a); Z = H * (1 - q[:, None] ** 2) ** .62
        P = np.stack([-s + X, y + Y, up * (z0 + sl * Y + Z - 2e-6)], -1); ac.grid(P, 0, wrap=True, flip=up < 0)
        B = np.stack([-s + X[::-1], y + Y[::-1], up * (z0 + sl * Y[::-1] - 4e-6)], -1); ac.grid(B, 0, wrap=True, flip=up < 0)
    return ac.mesh(name, [mat])
def arrow(tag, foe=False):
    c = coll("ARROW_" + tag); st = M.steel(f"ARROW_{tag}_STEEL", foe, not foe); ac = G.Acc()
    if foe: G.head(ac, Lh=.058, Wk=G.W_F, Hk=G.H_F, neck=.034, seed=9, nick=False, bulge=.05, nu=360, nv=26, forge0=.72)
    else: G.head(ac)
    h = ac.mesh(f"ARROW_{tag}_HEAD", [st]); c.objects.link(h); G.flexkeys(h); props(h)
    ms = [st, M.bamboo(f"ARROW_{tag}_BAMBOO", foe), M.silk(f"ARROW_{tag}_SILK", *(((.060, .0085, .0070), (.020, .0055, .0050), (.17, .065, .045), .7) if not foe else ((.030, .030, .034), (.012, .012, .014), (.20, .19, .18), .6))), M.horn(f"ARROW_{tag}_HORN"), M.feather(f"ARROW_{tag}_FEATHER", foe), M.quill(f"ARROW_{tag}_QUILL", foe)]
    ac = G.Acc(); G.shaft(ac, seed=4); G.wrap(ac, .0915, .122, .00466, seed=1, pitch=.00030); G.wrap(ac, .1235, .1262, .00452, seed=2, pitch=.00028)
    G.wrap(ac, .823, .839, .00470, seed=3, pitch=.00028); G.wrap(ac, .9635, .9795, .0050, seed=4, pitch=.00028); G.nock(ac)
    for k in range(3): G.feather(ac, math.radians(90 + 120 * k), seed=20 + k + (50 if foe else 0), hmax=.0185 if not foe else .0185, fray=1.0 if not foe else .8)
    b = ac.mesh(f"ARROW_{tag}_SHAFT", ms); c.objects.link(b); G.flexkeys(b); props(b); print(tag, "head", len(h.data.polygons), "shaft", len(b.data.polygons), "verts", len(b.data.vertices))
    if not foe: d = drops("ARROW_A_DROPS", M.water("ARROW_WATER")); c.objects.link(d); G.flexkeys(d); props(d); print("drops", len(d.data.polygons))
    return c
arrow("A"); arrow("FOE", True)
if "nopub" not in args(): publish("ARROW")
