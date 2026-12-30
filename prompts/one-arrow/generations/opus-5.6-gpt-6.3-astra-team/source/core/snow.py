"""SNOW IN THE AIR for the whole flight.  Owner: WORLD.   build(S).   Everything moves on path.tw(f); the flakes next to the arrow are also thrown aside by it (arrow position).
Flakes are chosen once for the whole film from the camera path (cache/WORLD/snow_<hash>.npz, made again when FILM.json or path.py change), so every section sees the same ones.
near  < .55 m from the lens: real crystal clumps, each on its own course      mid < 2.4 m: smaller clumps, 12 streams      far < 15 m: specks, 14 streams
S.opt: snow=1 (amount)."""
import bpy, os, sys, json, math, hashlib
import numpy as np
from mathutils import Vector
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import P, append_collection
from world import NT
from ground import fbm, ss
RANGE = (1, 864)
WIND = np.array((-.30, 1.05, 0.)); FALL = -1.05            # m/s, same wind as FIRE
STEP = 2                                                          # camera sampling, frames
DENS = dict(near=215., mid=135., far=21.)                          # flakes per cubic metre
LIM = dict(near=12., mid=12., far=36.)                             # m: how far away a flake may already be seen (vis)

def _cams(S):
    F = np.arange(1, 847, STEP); C = [S.cam_at(int(f)) for f in F]; return F, np.array([c.loc[:] for c in C]), np.array([c.fwd[:] for c in C]), np.array([c.right[:] for c in C]), np.array([c.up[:] for c in C]), np.array([c.lens for c in C]), np.array([S.tw(int(f)) for f in F])
def _seen(cams, p, v, rmax, every=1):
    """closest distance while inside the picture (+ margin), first / last such frame. p sorted by x"""
    F, L, W, R, U, l, T = cams; n = len(p); best = np.full(n, 1e9, np.float32); a = np.full(n, 9999, np.int32); b = np.zeros(n, np.int32); allm = np.full(n, 1e9, np.float32); x0 = p[:, 0]; vm = np.abs(v[:, 0]).max() if n else 0
    for k in range(0, len(F), every):
        t = T[k]; i0, i1 = np.searchsorted(x0, (L[k, 0] - rmax - vm * t, L[k, 0] + rmax + vm * t)); q = p[i0:i1]
        if i1 <= i0: continue
        d = (q + v[i0:i1] * np.float32(t) - L[k].astype(np.float32)); w = d @ W[k].astype(np.float32); r2 = (d * d).sum(1); m = np.nonzero((r2 < rmax * rmax) & ((w > .02) | (r2 < .09)))[0]
        if not len(m): continue
        d, w, r = d[m], w[m], np.sqrt(r2[m]); x = np.abs(d @ R[k].astype(np.float32)); y = np.abs(d @ U[k].astype(np.float32)); tx = 18 / l[k]; ok = (w > .02) & (x < w * tx * 1.12 + .06) & (y < w * tx * .5625 * 1.12 + .06); ii = m + i0
        allm[ii] = np.minimum(allm[ii], r); j = ii[ok]; best[j] = np.minimum(best[j], r[ok]); a[j] = np.minimum(a[j], F[k]); b[j] = np.maximum(b[j], F[k])
    return best, a, b, allm
VERSION = 8              # raise it when the numbers above or the choice below change
def _tube(S, p, v, r=.085):
    """True = comes closer than r to the LENS PATH at any moment, also between two frames (at 20 cm a frame a flake can sit on the lens for one single picture)"""
    F = np.arange(0, 863); L = np.array([S.cam_at(int(f)).loc[:] for f in np.arange(0, 864)], np.float32); T = np.array([S.tw(int(f)) for f in np.arange(0, 864)], np.float32); bad = np.zeros(len(p), bool); o = np.argsort(p[:, 0]); X = p[o]; V = v[o]; vm = np.abs(v[:, 0]).max() if len(p) else 0
    for k in F:
        lo, hi = min(L[k, 0], L[k + 1, 0]) - r - vm * T[k + 1] - .01, max(L[k, 0], L[k + 1, 0]) + r + vm * T[k + 1] + .01; i0, i1 = np.searchsorted(X[:, 0], (lo, hi))
        if i1 <= i0: continue
        a = X[i0:i1] + V[i0:i1] * T[k] - L[k]; d = X[i0:i1] + V[i0:i1] * T[k + 1] - L[k + 1] - a; u = np.clip(-(a * d).sum(1) / np.maximum((d * d).sum(1), 1e-12), 0, 1); bad[o[i0:i1]] |= ((a + d * u[:, None]) ** 2).sum(1) < r * r
    return bad
def flakes(S):
    h = hashlib.md5(repr((VERSION, DENS, STEP, FALL, WIND.tolist())).encode() + open(P("core", "path.py"), "rb").read() + (open(P("core", "cams", "FILM.json"), "rb").read() if os.path.exists(P("core", "cams", "FILM.json")) else b"")).hexdigest()[:10]; fn = P("cache", "WORLD", f"snow_{h}.npz")
    if os.path.exists(fn): d = np.load(fn); return {k: d[k] for k in d.files}
    cams = _cams(S); rng = np.random.default_rng(77); O = {}; L = cams[1]; T1 = cams[6][-1]
    def cloud(r, dens, seed):         # uniform cloud round the whole path, tall enough for what falls in during the film
        lo = L.min(0) - r; hi = L.max(0) + r; lo[2] = -.1; pad = np.array((.4, 1.6, 1.3)) * T1; lo = lo - (pad * (0, 1, 0)); hi = hi + (pad * (1, .2, 1)); g = np.random.default_rng(seed); N = int(np.prod(hi - lo) * dens); out = []
        for q in range(0, N, 2000000):        # keep only what ever comes near the camera path
            p = lo + g.random((min(2000000, N - q), 3)) * (hi - lo); k = np.zeros(len(p), bool); X = L[::3]
            for t in np.linspace(0, T1, 3):
                pt = p + (WIND + (0, 0, FALL)) * t; i = np.clip(np.searchsorted(X[:, 0], pt[:, 0]), 0, len(X) - 1); k |= np.hypot(pt[:, 1] - X[i, 1], pt[:, 2] - X[i, 2]) < r + 1.0
            out.append(p[k])
        return np.concatenate(out)
    for nm, r, seed, G in (("near", .55, 1, 0), ("mid", 2.4, 2, 12), ("far", 15., 3, 14)):
        p = cloud(r, DENS[nm], seed).astype(np.float32); p = p[np.argsort(p[:, 0], kind='stable')]; EV = 4 if nm == 'far' else 1; g = np.random.default_rng(seed + 50); n = len(p)
        if G: gr = g.integers(0, G, n); gv = np.stack([WIND[0] + g.normal(0, .18, G), WIND[1] + g.normal(0, .28, G), FALL + g.normal(0, .18, G)], 1); v = gv[gr]; O[nm + "_gv"] = gv
        else: gr = np.zeros(n, int); v = np.stack([WIND[0] + g.normal(0, .22, n), WIND[1] + g.normal(0, .32, n), FALL + g.normal(0, .22, n)], 1)
        v = v.astype(np.float32); best, a, b, allm = _seen(cams, p, v, r + (0 if nm == "near" else .3), EV); lim = {"near": (.0, .55), "mid": (.55, 2.4), "far": (2.4, 15.)}[nm]; ok = (best > lim[0]) & (best <= lim[1]) & (b > 0)
        if nm == "near":        # nothing sits on the lens; few come closer than a hand
            ok &= (allm > .075) & ((best > .22) | (g.random(n) < .30))
        size = np.where(g.random(n) < {"near": .24, "mid": .26, "far": .17}[nm], np.clip(np.exp(g.normal(np.log(.0150), .32, n)), .009, .032), np.clip(np.exp(g.normal(np.log(.0042), .50, n)), .0014, .0110))          # many small ones, some big soft clumps
        fam = fbm(p[:, 0] / 2.6 + p[:, 2] * .55, p[:, 1] / 2.2 - p[:, 2] * .40, 140 + seed, 3); ok &= g.random(n) < np.clip(.62 + 1.25 * fam, .16, 1.)          # it comes in veils and gaps, not as an even rain
        if nm == "near": size = np.where(allm < .16, np.minimum(size, .0085), size)
        if nm == "far": size = np.minimum(size * 1.25, .0045 * best)
        i = np.nonzero(ok)[0]; i = i[~_tube(S, p[i], v[i], .085 if nm == "near" else .22)]; O[nm + "_p"] = p[i].astype(np.float32); O[nm + "_v"] = v[i].astype(np.float32); O[nm + "_g"] = gr[i].astype(np.int32); O[nm + "_s"] = size[i].astype(np.float32); O[nm + "_a"] = a[i]; O[nm + "_b"] = b[i]; O[nm + "_d"] = best[i]
    os.makedirs(P("cache", "WORLD"), exist_ok=True); tmp = fn + f".{os.getpid()}.npz"; np.savez(tmp, **O); os.replace(tmp, fn); print("SNOW new cloud", {k: len(v) for k, v in O.items() if k.endswith("_p")}, flush=True); return O

def _cloud_mesh(name, p, **att):
    me = bpy.data.meshes.new(name); me.vertices.add(len(p)); me.vertices.foreach_set("co", p.astype(np.float32).ravel())
    for k, v in att.items():
        t = 'FLOAT_VECTOR' if v.ndim == 2 else 'INT' if v.dtype.kind == 'i' else 'FLOAT'; a = me.attributes.new(k, t, 'POINT'); a.data.foreach_set("vector" if v.ndim == 2 else "value", (v.astype(np.int32) if t == 'INT' else v.astype(np.float32)).ravel())
    return me
def _named(n, name, typ): x = n.nt.nodes.new("GeometryNodeInputNamedAttribute"); x.data_type = typ; x.inputs["Name"].default_value = name; return next(o for o in x.outputs if o.enabled)
def _scatter(name, coll, clocks=None, real=False):
    """points + attributes (s size, k kind, e euler; near: v velocity, w wake, ph phase, om spin) -> instances"""
    g = bpy.data.node_groups.new(name, "GeometryNodeTree"); g.interface.new_socket("Geometry", in_out='INPUT', socket_type='NodeSocketGeometry'); g.interface.new_socket("Geometry", in_out='OUTPUT', socket_type='NodeSocketGeometry'); n = NT(g); gi = n.node("NodeGroupInput").outputs[0]; go = n.node("NodeGroupOutput")
    ci = n.node("GeometryNodeCollectionInfo", transform_space='ORIGINAL'); ci.inputs["Collection"].default_value = coll; ci.inputs["Separate Children"].default_value = True; ci.inputs["Reset Children"].default_value = True
    rot = _named(n, "e", 'FLOAT_VECTOR')
    if clocks:
        tw, tx = clocks(g); v = _named(n, "v", 'FLOAT_VECTOR'); ph = _named(n, "ph", 'FLOAT'); om = _named(n, "om", 'FLOAT'); W = _named(n, "w", 'FLOAT_VECTOR'); pos = n.node("GeometryNodeInputPosition").outputs[0]; x0 = n.node("ShaderNodeSeparateXYZ", {0: pos}).outputs[0]
        a = n.math('MULTIPLY_ADD', tw, om, ph); sway = n.node("ShaderNodeCombineXYZ", {0: n.math('MULTIPLY', n.math('SINE', a), .022), 1: n.math('MULTIPLY', n.math('COSINE', n.math('MULTIPLY', a, .83)), .022), 2: n.math('MULTIPLY', n.math('SINE', n.math('MULTIPLY', a, 1.7)), .008)}).outputs[0]
        back = n.math('MAXIMUM', n.math('SUBTRACT', tx, x0), 0.); push = n.math('SUBTRACT', 1., n.math('EXPONENT', n.math('MULTIPLY', back, -2.6)))
        off = n.vmath('ADD', n.vmath('ADD', n.vmath('SCALE', v, scale=tw), sway), n.vmath('SCALE', W, scale=push)); geo = n.node("GeometryNodeSetPosition", {"Geometry": gi, "Offset": off}).outputs[0]
        rot = n.vmath('ADD', rot, n.vmath('SCALE', (1., .6, .8), scale=n.math('ADD', n.math('MULTIPLY', n.math('MULTIPLY', tw, om), .8), n.math('MULTIPLY', push, n.math('MULTIPLY', n.vmath('LENGTH', W), 30.)))))
    else: geo = gi
    e2r = n.node("FunctionNodeEulerToRotation", {0: rot}).outputs[0]; ip = n.node("GeometryNodeInstanceOnPoints", {"Points": geo, "Instance": ci.outputs[0], "Pick Instance": True, "Instance Index": _named(n, "k", 'INT'), "Rotation": e2r, "Scale": _named(n, "s", 'FLOAT')}); n.set(go.inputs[0], n.node("GeometryNodeRealizeInstances", {0: ip.outputs[0]}).outputs[0] if real else ip.outputs[0]); return g
def _obj(name, me, tree, coll):
    o = bpy.data.objects.new(name, me); coll.objects.link(o)
    if tree: m = o.modifiers.new("gn", 'NODES'); m.node_group = tree
    return o
def wake(S, p, g):
    """where the passing arrow throws a flake (metres): out, round and along, strong only within a hand of the path"""
    from numpy import interp; X = np.linspace(-1, 80, 800); fr = [S.path.tip(f) for f in range(1, 847)]; xs = np.array([q[0] for q in fr]); zs = np.array([q[2] for q in fr]); z = interp(p[:, 0], xs, zs); y0 = p[:, 1]; z0 = p[:, 2] - z; r = np.hypot(y0, z0) + 1e-4; ur = np.stack([0 * r, y0 / r, z0 / r], 1); ut = np.stack([0 * r, -z0 / r, y0 / r], 1); k = np.exp(-(r / .085) ** 2)
    return ur * (np.maximum(.022 - r, 0) + .030 * k * g.uniform(.5, 1.2, len(p)))[:, None] + ut * (.045 * k * g.uniform(.3, 1.3, len(p)))[:, None] + np.array((1., 0, 0)) * (.055 * np.exp(-(r / .05) ** 2) * g.uniform(.2, 1.4, len(p)))[:, None]
def tune(S, D):
    """after watching preview v1: over the armies (B3) 40 % fewer, very different in size and faintness; behind B the same; nothing big crosses the mask in the first half second"""
    D = dict(D)
    for i, nm in enumerate(("near", "mid", "far")):
        p, s = D[nm + "_p"], D[nm + "_s"].copy(); v = D["near_v"] if nm == "near" else D[nm + "_gv"][D[nm + "_g"]]; g = np.random.default_rng(900 + i); n = len(p); x = p[:, 0] + v[:, 0] * 1.05; z3 = ss(2., 6., x) * (1 - ss(22., 31., x)); z1 = 1 - ss(.5, 3., x); z = np.maximum(z3, z1)
        keep = g.random(n) >= {"near": .10, "mid": .46, "far": .46}[nm] * z3 + .25 * z1; s = s * np.exp(g.normal(-.10, .62, n) * z * (.6 if nm == "near" else 1.))
        if nm == "near": s = np.where(g.random(n) < .35 * z3, s * 1.5, s); s = np.minimum(s, np.where(D["near_d"] < .22, .0085, .034))
        elif nm == "mid": s = np.minimum(s, .030)
        else: s = np.minimum(s, .0075 * D["far_d"])
        if nm != "far":
            i = np.nonzero(p[:, 0] < 4.5)[0]; pi, vi, si = p[i], v[i], s[i]; bad = np.zeros(len(i), bool)
            for f in np.concatenate([np.arange(1, 15.1, .5), np.arange(16, 112, 1.)]):          # nothing big before the mask, the arrowhead (f1-15) and the archer (to f111)
                c = S.cam_at(float(f)); C, r, u, w = (np.array(q[:]) for q in (c.loc, c.right, c.up, c.fwd)); d = pi + vi * S.tw(float(f)) - C; q = d @ w; k = c.lens / 36 / np.maximum(q, .02); sx, sy = (d @ r) * k, (d @ u) * k
                lim = np.where((sx > .04) & (sy > .045), .021, .008) if f <= 15 else np.where((sx < (.14 if f < 75 else -.04)) & (q < 1.3), .007, 9.); bad |= (q > .02) & (np.abs(sx) < .55) & (np.abs(sy) < .32) & (si * k > lim)
            keep[i[bad]] = False
        D[nm + "_s"] = s.astype(np.float32); D[nm + "_z"] = z.astype(np.float32); D[nm + "_keep"] = keep
    return D
def cold(S, lib):
    """snow in the dark forest is grey-blue; the torch light of B's lamps made it look like embers"""
    if not S.needs(1, 150): return
    for m in {m for c in lib.values() if c for o in c.objects for m in o.data.materials if m}:
        n = NT(m.node_tree); k = S.clock(m.node_tree, lambda f: float(ss(114., 148., f))).outputs[0]; t = n.mix(k, n.mix(S.clock(m.node_tree, lambda f: 1. - float(ss(64., 94., f))).outputs[0], (.52, .72, 1.), (1.12, 1.27, 1.42)), (1., 1., 1.))          # brighter while only the night sky lights them
        for b in [q for q in m.node_tree.nodes if q.type in ('BSDF_DIFFUSE', 'BSDF_TRANSLUCENT', 'BSDF_GLOSSY', 'BSDF_ANISOTROPIC')]:
            i = b.inputs["Color"]; src = i.links[0].from_socket if i.is_linked else tuple(i.default_value[:3]); n.set(i, n.mix(1., src, t, 'MULTIPLY'))
def _soft(mat):
    """clumps for everything 5 to 30 pixels wide: some eighty small shards in two to four loose heaps, so the rim is ragged and thin like real snow, not cut like paper"""
    c = bpy.data.collections.new("WF_soft")
    for i in range(8):
        g = np.random.default_rng(640 + i); m = int(g.integers(2, 5)); C = g.normal(0, 1, (m, 3)) * (.17, .13, .10); w = g.dirichlet(np.ones(m) * 3.); k = 84; l = g.choice(m, k, p=w); r = .035 + .13 * np.sqrt(w[l]); d = g.normal(0, 1, (k, 3)); d *= (np.minimum(1., 1.7 / np.linalg.norm(d, axis=1)))[:, None]; P = C[l] + d * r[:, None]; e = np.linalg.norm(d, axis=1)
        Q = np.linalg.qr(g.normal(size=(k, 3, 3)))[0]; z = np.clip(np.exp(g.normal(np.log(.21), .40, k)) * (1.25 - .45 * e), .05, .36); K = np.array([(-1, -.5, 0), (.6, -1, 0), (1, .7, 0), (-.4, 1, 0)]) * .5 * g.uniform(.45, 1.25, (k, 4, 1)); V = (P[:, None] + np.einsum('kvi,kij->kvj', K * z[:, None, None], Q)).reshape(-1, 3); V -= V.mean(0); V /= np.ptp(V, 0).max()
        me = bpy.data.meshes.new(f"WF_soft{i}"); me.from_pydata(V.tolist(), [], [(4 * j, 4 * j + 1, 4 * j + 2, 4 * j + 3) for j in range(k)]); me.materials.append(mat); c.objects.link(bpy.data.objects.new(f"WF_soft{i}", me))
    return c
BIG = .0022          # diameter / nearest distance from which a flake needs a shape of its own
def build(S):
    D = tune(S, flakes(S)); amt = float(S.opt.get("snow", 1)); C = bpy.data.collections.new("WORLD_SNOW"); S.scene.collection.children.link(C); lib = {}
    for k in ("near", "mid", "low"): lib[k] = S.asset("publish/WORLD_FLAKES.blend", "WF_" + k)
    cold(S, lib)
    f0, f1 = (S.f0, S.f1); fr = np.array(S.frames); g = np.random.default_rng(9)
    def vis(nm):                    # skip what no rendered frame can see (never changes what is seen)
        if S.needs(771, 846): v = D[nm + "_v"] if nm == "near" else D[nm + "_gv"][D[nm + "_g"]]; free = spare(S, D[nm + "_p"], v, D[nm + "_s"], .03 if nm == "near" else 0.)
        else: free = True
        a, b = D[nm + "_a"] - 9, D[nm + "_b"] + 9; k = (a <= f1) & (b >= f0) if S.sec else np.array([(a <= f) & (b >= f) for f in fr]).any(0)
        if S.sec:                           # a flake that comes close only AFTER this section is already in the picture now, further away: without it the air thins out towards every cut (f625: 28 % left at 2-4 m) and jumps back
            c = _cams(S); u = (c[0] >= f0 - STEP) & (c[0] <= f1 + STEP); k |= _seen(tuple(q[u] for q in c), D[nm + "_p"], (D["near_v"] if nm == "near" else D[nm + "_gv"][D[nm + "_g"]]).astype(np.float32), LIM[nm])[2] > 0
        return k & free & D[nm + "_keep"] & (np.random.default_rng(4).random(len(a)) < amt)
    # near: each flake on its own way
    n = len(D["near_p"]); kd = np.where(D["near_d"] < .30, g.integers(0, 8, n), g.integers(0, 6, n)); kd = np.where(D["near_s"] < .0035, g.integers(0, 3, n), kd); E = g.uniform(0, 6.28, (n, 3)); ph = g.uniform(0, 6.28, n); om = g.uniform(2.5, 7, n); W = wake(S, D["near_p"] + D["near_v"] * S.tw(385), g); k = vis("near")
    if k.any(): _obj("WORLD_snow_near", _cloud_mesh("WORLD_snow_near", D["near_p"][k], v=D["near_v"][k], s=D["near_s"][k], k=kd[k], e=E[k], ph=ph[k], om=om[k], w=W[k]), _scatter("WORLD_snow_near", lib["near"], lambda t: (S.clock(t, "tw").outputs[0], S.clock(t, lambda f: S.path.tip(f)[0]).outputs[0])), C)
    # mid, far: streams that drift as one
    cnt = [int(k.sum())]
    n = len(D["mid_p"]); BM = np.random.default_rng(13).beta(1.1, 1.3, n); BM = BM + (np.random.default_rng(14).beta(1.3, .62, n) - BM) * D["mid_z"]; E = g.uniform(0, 6.28, (n, 3)); kd = np.where(D["mid_s"] > .009, g.integers(4, 6, n), g.integers(2, 5, n)); k = vis("mid"); kind = np.where(D["mid_d"] < 1.15, 0, np.where(D["mid_s"] > BIG * D["mid_d"], 2, 1)); soft = _soft(lib["low"].objects[0].data.materials[0]); cnt.append(int(k.sum())); tr = [_scatter("WORLD_snow_mid", lib["mid"], real=True), _scatter("WORLD_snow_low", lib["low"], real=True), _scatter("WORLD_snow_soft", soft, real=True)]
    for i, v in enumerate(D["mid_gv"]):
        for c in (0, 1, 2):
            q = k & (D["mid_g"] == i) & (kind == c)
            if q.any(): o = _obj(f"WORLD_snow_mid{i}{'abc'[c]}", _cloud_mesh("WORLD_snow_mid", D["mid_p"][q], s=D["mid_s"][q], k=np.nonzero(q)[0] % 8 if c == 2 else kd[q], e=E[q], br=BM[q]), tr[c], C); o["nolod"] = True; S.bake(o, "location", lambda f, v=v: tuple(v * S.tw(f)))
    n = len(D["far_p"]); BR = np.random.default_rng(12).beta(1.5, .85, n); BR = BR + (np.random.default_rng(15).beta(1.7, .50, n) - BR) * D["far_z"]; k = vis("far"); cnt.append(int(k.sum())); mat = lib["low"].objects[0].data.materials[0]; oc = np.array([(1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1)], np.float32) * .5; of = np.array([(0, 2, 4), (2, 1, 4), (1, 3, 4), (3, 0, 4), (2, 0, 5), (1, 2, 5), (3, 1, 5), (0, 3, 5)], np.int32); J = g.uniform(.30, 1.25, (n, 6, 1)).astype(np.float32); RQ = np.linalg.qr(np.random.default_rng(31).normal(size=(n, 3, 3)))[0].astype(np.float32)
    big = D["far_s"] > BIG * D["far_d"]; cnt.append(int((k & big).sum() + (vis("mid") & (kind == 2)).sum())); EF = np.random.default_rng(16).uniform(0, 6.28, (n, 3))
    for i, v in enumerate(D["far_gv"]):
        q = np.nonzero(k & big & (D["far_g"] == i))[0]
        if len(q): o = _obj(f"WORLD_snow_far{i}c", _cloud_mesh("WORLD_snow_far", D["far_p"][q], s=D["far_s"][q] * 1.1, k=q % 8, e=EF[q], br=BR[q]), tr[2], C); o["nolod"] = True; S.bake(o, "location", lambda f, v=v: tuple(v * S.tw(f)))
        q = np.nonzero(k & ~big & (D["far_g"] == i))[0]
        if not len(q): continue
        V = (D["far_p"][q][:, None] + np.einsum('nij,njk->nik', oc[None] * J[q] * D["far_s"][q][:, None, None], RQ[q])).reshape(-1, 3); F = (of[None] + 6 * np.arange(len(q), dtype=np.int32)[:, None, None]).reshape(-1, 3); me = bpy.data.meshes.new("WORLD_snow_far"); me.vertices.add(len(V)); me.vertices.foreach_set("co", V.astype(np.float32).ravel()); me.loops.add(F.size); me.loops.foreach_set("vertex_index", F.ravel()); me.polygons.add(len(F)); me.polygons.foreach_set("loop_start", np.arange(0, F.size, 3, dtype=np.int32)); me.update(calc_edges=True); me.materials.append(mat); t = me.attributes.new("br", 'FLOAT', 'POINT'); t.data.foreach_set("value", np.repeat(BR[q], 6).astype(np.float32))          # few bright ones, many faint: depth, not a star field
        o = _obj(f"WORLD_snow_far{i}", me, None, C); o["nolod"] = True; S.bake(o, "location", lambda f, v=v: tuple(v * S.tw(f)))
    storm(S, C)
    if S.needs(440, 816) and not S.opt.get("nodrift"): import drift; drift.build(S, C)
    if S.needs(745, 846) and not S.opt.get("noback"): import backdrop; backdrop.build(S, C)
    for o in C.objects: o.visible_shadow = False
    print(f"SNOW near {cnt[0]}, mid {cnt[1]}, far {cnt[2]} flakes, {cnt[3]} of them soft clumps", flush=True)

# ------------------------------------------------------------------ B8: time comes back and the snow hits
STORM = (817, 864)
EYE = np.array((79.888, 0., 1.60))          # A's cornea (core/catch.py)
def _cone(c, X):
    """how far a point stands from the line lens -> eye: < 1 = inside the clear cone. X (n,3)"""
    C, r, u, w = (np.array(q[:]) for q in (c.loc, c.right, c.up, c.fwd)); e = EYE - C; De = e @ w; half = De * 18 / c.lens; d = X - C; z = np.maximum(d @ w, 1e-3); a = min(.042, .80 * half); b = min(.028, .80 * half * .5625 + .002)
    return np.hypot(((d @ r) / z - (e @ r) / De) * De / a, ((d @ u) / z - (e @ u) / De) * De / b), z / De, np.maximum(np.abs((d @ r) / z) * c.lens / 18, np.abs((d @ u) / z) * c.lens / 18 / .5625)
def spare(S, p, v, s, extra):
    """flakes that may stay: from f812 on nothing over 3 mm hangs or flies between the lens and the face, a quarter of the small ones, none at all in the cone to the eye"""
    k = np.ones(len(p), bool); i = np.nonzero(np.hypot(p[:, 0] - 79.9, p[:, 1]) < 6.)[0]; q = np.random.default_rng(812).random(len(p))[i]; small = s[i] <= .003
    for f in np.arange(812, 847.1, .25):
        c = S.cam_at(float(f)); X = p[i] + v[i] * S.tw(float(f)); e, z, m = _cone(c, X); front = (z > -.05) & (z < 1.12) & (np.linalg.norm(X - np.array(c.loc[:]), axis=1) < .60); ex = extra / .03
        k[i] &= ~(front & (m < 1.25 + ex * .3) & ((e < 1.15 + ex * .5) | ~small | (q > .25)))
    return k
def gust(t):
    """wind strength over world seconds after f817: one slap of powder, then it calms down for the look"""
    t = np.asarray(t, float); return .16 + 1.35 * np.exp(-((t - .09) / .15) ** 2)
def storm_table(S):
    """every streak of every frame, a pure function of the film frame: (frame, start, bend, end, width, light)"""
    g = np.random.default_rng(817); T0 = S.tw(817); R = []; cams = {f: S.cam_at(f) for f in range(STORM[0], 848)}
    def flow(n, dive=.10):        # over the picture from left to right and down, a little into it; every flake its own way
        c = cams[830]; r, u, w = (np.array(q[:]) for q in (c.right, c.up, c.fwd)); a = np.radians(g.normal(-17, 13, n)); return (np.cos(a)[:, None] * r + np.sin(a)[:, None] * u + g.normal(.02, dive, n)[:, None] * w), u
    sgn = 1. if np.dot(np.array(cams[830].right[:]), WIND) > 0 else -1.
    #        name   count  depth (1 = the eye)  size            speed      length  light
    for kind, n, d0, d1, s0, s1, sp0, sp1, br, lmax, li in (("powder", 11000, .55, 1.03, .00015, .00060, .30, 1.6, 15., .045, 1.25), ("puff", 300, .35, .85, .0080, .0240, .8, 1.9, .20, .30, .75), ("fine", 190, .50, 1.03, .0003, .0011, .5, 1.4, 6., .10, 1.2), ("edge", 60, .30, .75, .0016, .0029, .30, .9, 1.6, .09, .75), ("back", 2600, 1.55, 9., .0010, .0055, .9, 2.6, 4., .12, .95)):
        t = g.uniform(-.06, 1.42, n); w8 = np.clip(gust(t) / 1.5, 0, 1); keep = g.random(n) < {"powder": w8 ** 1.6 * (t < .42), "puff": w8 ** 1.3 * (t < .34), "fine": .45 + .55 * w8, "edge": 1. * (t > .10), "back": .45 + .55 * w8}[kind]; t = t[keep]; n = len(t); dr = d0 + (d1 - d0) * g.random(n) ** (.7 if kind != "back" else 1.3); D, up = flow(n); rt = np.array(cams[830].right[:]); D += rt * (sgn - 1) * (D @ rt)[:, None]; sp = g.uniform(sp0, sp1, n) * (.75 + .35 * np.minimum(gust(t), 1.)); V = D * sp[:, None]; s = s0 * (s1 / s0) ** g.beta(1.2, 2.2, n); amp = g.normal(0, .004, n); om = g.uniform(9, 26, n); ph = g.uniform(0, 6.28, n); q1, q2 = g.uniform(-.62, .62, n), g.uniform(-.80, .80, n); hue = g.random(n); lum = g.beta(1.3, 1.7, n) * 1.5 + .12
        if kind == "edge": side = g.random(n) < .5; q1 = np.where(side, np.sign(q1) * g.uniform(.41, .50, n), q1); q2 = np.where(side, q2, np.sign(q2) * g.uniform(.54, .66, n))
        for f, c in cams.items():
            C, r, u, w = (np.array(q[:]) for q in (c.loc, c.right, c.up, c.fwd)); De = (EYE - C) @ w; tf = S.tw(f) - T0; sh = c.shutter * .5; ta, tb = S.tw(f - sh) - T0, S.tw(f + sh) - T0; d = dr * De; half = d * 18 / c.lens; k = np.nonzero(np.abs(tf - t) * sp < half * 1.6)[0]
            if not len(k): continue
            A = C + w * d[k][:, None] + r * (2 * q1[k] * half[k])[:, None] + u * (2 * q2[k] * half[k] * .5625)[:, None]; z = .5 * (tb - ta) * np.minimum(1., lmax * 2 * half[k] / np.maximum(sp[k] * (tb - ta), 1e-9)); tm = .5 * (ta + tb)
            def at(x): e = x - t[k]; return A + V[k] * e[:, None] + up * (amp[k] * (np.sin(om[k] * e + ph[k]) - np.sin(ph[k])))[:, None]
            p0, p1, p2 = at(tm - z), at(tm + 0 * z), at(tm + z); L = np.linalg.norm(p2 - p0, axis=1); blur = c.lens * 1e-3 / c.fstop * np.abs(d[k] - c.focus) / c.focus; W = 1.5 * np.sqrt(s[k] ** 2 + blur ** 2 * .8); a = br * np.minimum(1., 3.4 * (s[k] / W) * s[k] / (L + s[k])) * lum[k]
            e = np.min([_cone(c, q)[0] for q in (p0, p1, p2)], 0) - .4 * W * De / d[k] / .035; m = _cone(c, p1)[2]; ok = (m < 1.12) & (e > 1.02) if kind != "back" else m < 1.12
            if kind != "back": a = a * np.clip((e - 1.02) / .30, 0, 1)
            R.append(np.column_stack([np.full(len(k), f), p0, p1, p2, W, np.minimum(a, .50), hue[k], np.full(len(k), li)])[ok & (a > .004)])
    return np.concatenate(R)
def _storm_mat():
    m = bpy.data.materials.new("WORLD_storm"); m.use_nodes = True; m.node_tree.nodes.clear(); n = NT(m.node_tree); a = n.node("ShaderNodeAttribute", attribute_name="uvw").outputs["Vector"]; u, v, r = n.node("ShaderNodeSeparateXYZ", {0: a}).outputs; al = n.node("ShaderNodeAttribute", attribute_name="al").outputs["Fac"]; li = n.node("ShaderNodeAttribute", attribute_name="li").outputs["Fac"]
    e = n.math('ABSOLUTE', n.math('SUBTRACT', n.math('MULTIPLY', v, 2.), 1.)); soft = n.math('POWER', n.map(e, .0, 1., 1., 0.), 1.6); ends = n.math('MULTIPLY', n.map(u, 0., .48), n.map(u, .46, 1., 1., 0.)); tum = n.map(n.noise(n.node("ShaderNodeCombineXYZ", {0: n.math('MULTIPLY', u, 3.2), 1: n.math('MULTIPLY', r, 91.), 2: 0.}).outputs[0], 2.6, 3), .30, .72, .22, 1.2)        # a tumbling flake flickers along its streak
    fac = n.math('MULTIPLY', n.math('MULTIPLY', al, soft), n.math('MULTIPLY', ends, tum), clamp=True); col = n.mix(n.map(r, .80, 1.), (.80, .87, 1.), (1., .84, .66)); em = n.node("ShaderNodeEmission", {"Color": col, "Strength": li}); mx = n.node("ShaderNodeMixShader", {0: fac, 1: n.node("ShaderNodeBsdfTransparent").outputs[0], 2: em.outputs[0]}); n.node("ShaderNodeOutputMaterial", {"Surface": mx.outputs[0]}); m.cycles.emission_sampling = 'NONE'; return m
def storm(S, C):
    if not S.needs(*STORM): return
    R = storm_table(S); fr = sorted({f for f in (range(S.f0, S.f1 + 1) if S.sec else S.frames) if f in set(R[:, 0].astype(int))})
    if not fr: return
    mat = _storm_mat(); N = 7; tot = 0
    for f in fr:         # one small mesh per film frame, blur is drawn in: clean at few samples
        q = R[R[:, 0] == f]; n = len(q); c = np.array(S.cam_at(f).loc[:]); u = np.linspace(0, 1, N)[None, :, None]; p0, p1, p2 = (q[:, i:i + 3][:, None] for i in (1, 4, 7)); X = p0 * (1 - u) * (1 - 2 * u) + 4 * p1 * u * (1 - u) + p2 * u * (2 * u - 1); T = np.gradient(X, axis=1); T /= np.linalg.norm(T, axis=2, keepdims=True) + 1e-9; w = q[:, 10][:, None, None]; X = X + T * w * (u - .5); E = X - c; E /= np.linalg.norm(E, axis=2, keepdims=True); B = np.cross(T, E); B /= np.linalg.norm(B, axis=2, keepdims=True) + 1e-9
        P3 = np.stack([X - B * w * .5, X + B * w * .5], 2).reshape(-1, 3); i = (np.arange(n)[:, None] * 2 * N + 2 * np.arange(N - 1)[None]).ravel(); F = np.stack([i, i + 1, i + 3, i + 2], 1).astype(np.int32); me = bpy.data.meshes.new(f"WORLD_storm_{f}"); me.vertices.add(len(P3)); me.vertices.foreach_set("co", P3.astype(np.float32).ravel()); me.loops.add(F.size); me.loops.foreach_set("vertex_index", F.ravel()); me.polygons.add(len(F)); me.polygons.foreach_set("loop_start", np.arange(0, F.size, 4, dtype=np.int32)); me.update(calc_edges=True)
        a = me.attributes.new("uvw", 'FLOAT_VECTOR', 'POINT'); a.data.foreach_set("vector", np.stack([np.broadcast_to(u, (n, N, 2)), np.broadcast_to(np.array((0., 1.))[None, None], (n, N, 2)), np.broadcast_to(q[:, 12][:, None, None], (n, N, 2))], 3).astype(np.float32).ravel()); a = me.attributes.new("al", 'FLOAT', 'POINT'); a.data.foreach_set("value", np.repeat(q[:, 11], 2 * N).astype(np.float32)); a = me.attributes.new("li", 'FLOAT', 'POINT'); a.data.foreach_set("value", np.repeat(q[:, 13], 2 * N).astype(np.float32)); me.materials.append(mat)
        o = _obj(f"WORLD_storm_{f}", me, None, C); o["nolod"] = True; o.cycles.use_motion_blur = False; o.visible_shadow = o.visible_diffuse = o.visible_glossy = o.visible_transmission = False; tot += n; S.key(o, "hide_render", {f - 1: True, f: False, f + 1: True}, 'CONSTANT')
    print(f"SNOW storm {tot} streaks in {len(fr)} frames", flush=True)
