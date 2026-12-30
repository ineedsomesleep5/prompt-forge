"""Dresses the mannequins once: cloth simulation, baked to tex/mann_<name>.npz. bl.py build SHOPS seats/SHOPS/mann.py -- NAME [NAME ...]"""
import sys, time; sys.path[:0] = [r"{{FOLDER}}/common", r"{{FOLDER}}/seats/SHOPS"]
import bpy, numpy as np, ct, body, math
TEX = ct.ROOT + "/seats/SHOPS/tex"
def ray(f, C, D, r0=.005, r1=.6):
    """distance along unit directions D from centres C to the outermost surface of f"""
    t = np.linspace(r1, r0, 90); P = C[..., None, :] + D[..., None, :] * t[:, None]; v = f(P) < 0; i = v.argmax(-1); hit = v.any(-1); a = np.where(hit, t[i], .02); return a
def tube(f, z1, z0, nz, nt, ease, flare=0.0, cx=0.0, cy=0.0, rmax=.6, y0=0.0, neck=0.0, vee=.80):
    """garment tube round the body axis: hangs from the widest place above"""
    z = np.linspace(z1, z0, nz); th = np.linspace(0, 2 * np.pi, nt, endpoint=False); Z, H = np.meshgrid(z, th, indexing="ij"); Z = Z - neck * np.clip((-np.sin(H) - vee) / (1 - vee), 0, 1) * np.linspace(1, 0, nz)[:, None] ** 1.5; C = np.stack([np.full_like(Z, cx), np.full_like(Z, cy), Z], -1); D = np.stack([np.cos(H), np.sin(H), 0 * H], -1); r = ray(f, C, D, r1=rmax)
    e = np.interp(z, np.linspace(z0, z1, len(ease)), ease[::-1])[:, None]; r = r + e; u = ((z1 - z) / (z1 - z0))[:, None]; run = np.maximum.accumulate(r, 0); r = r * (1 - np.clip(u * 3, 0, 1)) + run * np.clip(u * 3, 0, 1) if flare > 0 else r; r = r + flare * u ** 1.3 * (z1 - z0)
    return (C + D * r[..., None]).reshape(-1, 3), grid(nz, nt)
def grid(nz, nt):
    i = np.arange(nz - 1)[:, None] * nt; j = np.arange(nt)[None]; k = (j + 1) % nt; return np.stack([i + j, i + nt + j, i + nt + k, i + k], -1).reshape(-1, 4)
def limb(pts, rad, n, nt, long=1.06):
    """sleeve or trouser leg along bone points with radii"""
    pts = np.array(pts, float); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(pts, axis=0), axis=1))]; t = np.linspace(0, s[-1], n); P = np.stack([np.interp(t, s, pts[:, i]) for i in range(3)], 1)
    for _ in range(4): P[1:-1] = (P[:-2] + 2 * P[1:-1] + P[2:]) / 4
    R_ = np.interp(t, np.linspace(0, s[-1], len(rad)), rad); T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1)[:, None]; N = np.zeros_like(P); N[0] = np.cross(T[0], [0, 1, .01]); N[0] /= np.linalg.norm(N[0])
    for i in range(1, n): v = N[i - 1] - T[i] * (N[i - 1] @ T[i]); N[i] = v / np.linalg.norm(v)
    B = np.cross(T, N); th = np.linspace(0, 2 * np.pi, nt, endpoint=False); rng = np.random.default_rng(int(abs(pts).sum() * 1000)); bump = 1 + .05 * np.sin(np.linspace(0, 40, n) + rng.random() * 6)[:, None] * np.cos(th - rng.random() * 6)[None]
    V = P[:, None] + (R_[:, None] * bump)[..., None] * (np.cos(th)[None, :, None] * N[:, None] + np.sin(th)[None, :, None] * B[:, None]); return V.reshape(-1, 3), grid(n, nt)
def sim(pieces, col, frames=42):
    """pieces: [(name, V, F, pin weights, stiffness)] -> settled vertex positions"""
    s = ct.reset(); s.frame_end = frames + 5; bm = bpy.data.meshes.new("b"); bm.from_pydata(col[0].tolist(), [], col[1].tolist()); bo = bpy.data.objects.new("b", bm); s.collection.objects.link(bo); m = bo.modifiers.new("c", "COLLISION"); bo.collision.thickness_outer = .003; bo.collision.cloth_friction = 12; obs = []
    for n, V, F, pin, st in pieces:
        me = bpy.data.meshes.new(n); me.from_pydata(V.tolist(), [], F.tolist()); o = bpy.data.objects.new(n, me); s.collection.objects.link(o); g = o.vertex_groups.new(name="pin")
        for i in np.nonzero(pin > 0)[0]: g.add([int(i)], float(pin[i]), "REPLACE")
        c = o.modifiers.new("cloth", "CLOTH"); q = c.settings; q.quality = 6; q.mass = .25; q.vertex_group_mass = "pin"; q.pin_stiffness = 5; q.tension_stiffness = q.compression_stiffness = st[0]; q.shear_stiffness = st[0] * .4; q.bending_stiffness = st[1]; q.air_damping = 1.5; c.collision_settings.distance_min = .004; c.collision_settings.collision_quality = 3; c.collision_settings.use_self_collision = False; c.point_cache.frame_end = frames + 5; obs.append(o)
    t = time.time()
    for f in range(1, frames + 1):
        s.frame_set(f)
        if time.time() - t > 70: print("time limit at frame", f); break
    dg = bpy.context.evaluated_depsgraph_get(); out = []
    for o, p in zip(obs, pieces):
        me = o.evaluated_get(dg).to_mesh(); V = np.empty(len(me.vertices) * 3); me.vertices.foreach_get("co", V); V = V.reshape(-1, 3); bad = np.abs(V - p[1]).max() > 1.2 or not np.isfinite(V).all(); print("  ", p[0], len(V), "moved %.3f" % np.abs(V - p[1]).max(), "REJECTED" if bad else ""); out.append(p[1] if bad else V)
    return out
CLEAR = dict(cami=.004, dress=.007, blazer=.021, trousers=.007, tee=.006, pinafore=.015, flannel=.021, jeans=.007, skirt=.007, knit=.007, mini=.016)
def outside(f, V, eps, it=5):
    """push cloth that ended up inside the body back out along the distance field"""
    V = V.copy(); h = .002; n0 = 0
    for k in range(it):
        d = f(V); i = np.nonzero(d < eps)[0]; n0 = max(n0, len(i))
        if not len(i): break
        g = np.stack([f(V[i] + e) - f(V[i] - e) for e in np.eye(3) * h], 1); g[:, 2] *= .4; g /= np.linalg.norm(g, axis=1)[:, None] + 1e-9; V[i] += g * np.clip(eps - d[i], 0, .02)[:, None]
    print("   pushed out", n0, "left inside", int((f(V) < 0).sum())); return V
def hug(f, V, zmax, eps):
    """an under-layer lies close to the body below zmax"""
    V = V.copy(); h = .002; i = np.nonzero(V[:, 2] < zmax)[0]
    for k in range(6): d = f(V[i]); g = np.stack([f(V[i] + e) - f(V[i] - e) for e in np.eye(3) * h], 1); g[:, 2] = 0; g /= np.linalg.norm(g, axis=1)[:, None] + 1e-9; w = np.clip((zmax - V[i, 2]) / .03, 0, 1); V[i] += g * (np.clip(eps - d, -.03, .03) * w)[:, None]
    return V
def pinz(V, zt, soft=.03): return np.clip((V[:, 2] - (zt - soft)) / soft, 0, 1)
def rows(n, nt, a=1, b=1): w = np.zeros((n, nt)); w[:a] = 1; w[n - b:] = 1 if b else 0; return w.ravel()
HIP = {"R": {"elb": (.135, .03, -.215), "wri": (-.105, -.075, -.165)}, "L": {"elb": (-.07, .03, -.265), "wri": (-.015, -.05, -.235), "knee": (-.02, -.05, -.415), "ank": (-.03, .03, -.40)}, "bend": .012}
WALK = {"R": {"elb": (.07, .05, -.26), "wri": (.02, -.12, -.20), "knee": (.0, -.07, -.41), "ank": (.01, .05, -.40)}, "L": {"elb": (-.085, .06, -.25), "wri": (-.01, -.03, -.24), "knee": (-.01, .01, -.42), "ank": (-.01, .05, -.395)}, "bend": -.01}
OPEN = {"R": {"elb": (.10, -.02, -.25), "wri": (.09, -.15, -.13), "knee": (.022, -.055, -.415), "ank": (.030, .035, -.405)}, "L": {"elb": (-.075, .045, -.25), "wri": (-.010, -.085, -.225), "knee": (-.002, -.010, -.42)}, "bend": .014}
STAND = {"R": {"elb": (.105, .055, -.245), "wri": (-.055, -.115, -.205), "knee": (.035, -.075, -.425), "ank": (.030, .050, -.420)}, "L": {"elb": (-.080, .035, -.265), "wri": (.005, -.105, -.215), "knee": (-.004, -.012, -.4326)}, "bend": -.014}
def torso_only(f): return f
def make(name):
    t = time.time(); male = name == "D"; pose = dict(A=HIP, B=WALK, C=OPEN, D=STAND, E=HIP, F=OPEN, G=HIP)[name]; arms = ("L",) if name == "E" else ("L", "R")
    f, J, tab = body.body(male, pose, arms); V, Q = body.nets(f, (-.46, -.32, 0), (.46, .24, 1.66), .009); g, _, _ = body.body(male, pose, ()); P = []; lay = {}
    def sleeve(tag, k, r, n=34, nt=26, end="wri", ex=0.0):
        S, E, W = J["sho" + k], J["elb" + k], J["wri" + k]; sd = -1 if k == "L" else 1; a = S + np.array([-sd * .060, 0, .004]); pts = [a, S, E, W + (W - E) * ex] if end == "wri" else [a, S, S + (E - S) * end]; v, q = limb(pts, r, n, nt); P.append((f"{tag}_sleeve{k}", v, q, rows(n, nt, 4, 1 if end == "wri" else 0), (14, .4)))
    if name == "A":      # bias-cut satin slip dress
        v, q = tube(g, 1.345, .47, 64, 110, [.004, .004, .010, .02, .03], .10); P.append(("dress", v, q, pinz(v, 1.33, .02), (9, .05)))
    if name == "B":      # blazer and wide pleated trousers
        v, q = tube(g, 1.505, .80, 52, 96, [.010, .016, .026, .036, .05], .05, neck=.26, vee=.62); P.append(("blazer", v, q, np.maximum(pinz(v, 1.36, .05), 0), (22, 2.0)))
        v, q = tube(g, 1.435, 1.04, 26, 84, [.004, .004, .005], 0, neck=.05, vee=.2); P.append(("cami", v, q, np.ones(len(v)), (20, 1)))
        for k in "LR": sleeve("blazer", k, [.050, .057, .054, .049, .045, .043], ex=-.02)
        legs(P, J, g, 1.0, "trousers")
    if name == "C":      # white T-shirt under a printed pinafore dress
        v, q = tube(g, 1.498, 1.0, 36, 84, [.006, .008, .014, .02], .02, neck=.05, vee=.2); P.append(("tee", v, q, pinz(v, 1.39, .03), (15, .3))); [sleeve("tee", k, [.048, .058, .057], 14, 26, .55) for k in "LR"]
        v, q = tube(g, 1.30, .60, 56, 120, [.018, .020, .024, .03, .05], .24); P.append(("pinafore", v, q, pinz(v, 1.27, .02), (13, .12)))
    if name == "D":      # flannel shirt over a T-shirt, loose jeans
        v, q = tube(g, 1.548, .82, 54, 96, [.008, .014, .030, .04, .05], .06, neck=.05, vee=.6); P.append(("flannel", v, q, pinz(v, 1.43, .04), (14, .4))); [sleeve("flannel", k, [.054, .063, .060, .054, .049, .042]) for k in "LR"]; legs(P, J, g, 1.12, "jeans")
    if name == "F":      # a skirt that slid to the hips
        v, q = tube(g, .99, .52, 40, 110, [.004, .010, .02, .03], .22); P.append(("skirt", v, q, pinz(v, .985, .015), (12, .15)))
    if name == "G":      # ribbed turtleneck, short A-line skirt
        v, q = tube(g, 1.555, .97, 46, 78, [.006, .010, .012, .014, .018], .0); P.append(("knit", v, q, pinz(v, 1.42, .03), (15, .5))); [sleeve("knit", k, [.046, .052, .047, .042, .035]) for k in "LR"]
        v, q = tube(g, 1.07, .60, 34, 96, [.016, .02, .025, .03], .16); P.append(("mini", v, q, pinz(v, 1.055, .015), (24, 1.0)))
    out = sim([p for p in P], (V, Q)) if P else []; d = dict(body_V=V, body_Q=Q, names=np.array([p[0] for p in P])); W, K = body.nets(body.head, (-.10, -.12, -.17), (.10, .12, .125), .0034); C = body.paint(W); d.update(head_V=W, head_Q=K, head_C=C, neck=np.array([0, tab[-2][3], tab[-1][0] + (.085 if not male else .085)]))
    out = [outside(f, v, CLEAR.get(p[0].split("_")[0], .007) if "_sleeve" not in p[0] else .006) for p, v in zip(P, out)]
    if name == "C": out[0] = hug(f, out[0], 1.33, .005)
    for p, v in zip(P, out): d[p[0] + "_V"], d[p[0] + "_Q"] = v, p[2]
    for k, v in J.items(): d["J_" + k] = v
    np.savez_compressed(f"{TEX}/mann_{name}.npz", **d); print("MANNEQUIN", name, "%.1fs" % (time.time() - t), flush=True)
def legs(P, J, g, w, tag):
    v, q = tube(g, 1.075, .84, 16, 84, [.006, .012, .020, .022], .0); P.append((tag + "_hip", v, q, np.ones(len(v)), (20, 1)))
    for k in "LR":
        H, K, A = J["hip" + k], J["knee" + k], J["ank" + k]; pts = [H + np.array([0, 0, .02]), K + (H - K) * .5, K + np.array([0, .012, 0]), A + np.array([0, .012, -.035])]; v, q = limb(pts, [.098 * w, .092 * w, .082 * w, .080 * w, .084 * w, .088 * w], 58, 40); pin = rows(58, 40, 6, 0); P.append((f"{tag}_leg{k}", v, q, pin, (16, .5)))
for n in sys.argv[sys.argv.index("--") + 1:]: make(n)
