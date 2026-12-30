"""publish/ARMY.blend v0: mannequins in the real poses, cone hats, straight spears, flat banners. Same names and meta as the real one."""
import sys; sys.path[:0] = ['core', 'work/ARMY']; from common import *; import numpy as np, apose as A
reset(); B_ = np.load(P('work/ARMY/data/body.npz')); Hd = np.load(P('work/ARMY/data/hands.npz')); gn = [str(b) for b in B_['bones']]; W = B_['W']; T = B_['t']; hand = np.isin(W.argmax(1), [gn.index("hand.L"), gn.index("hand.R")]); T = T[~hand[T].any(1)]
S90 = np.array([[0, -1, 0], [1, 0, 0], [0, 0, 1.]]); cs, cp, cf = [coll(n) for n in ("ARMY_SOL", "ARMY_SPEAR", "ARMY_FLAG")]; LV = (.5, .12, .02, .006); meta = dict(levels=4, spear_levels=3, soldiers=[], spears=[], flags=[])
def mt(n, c): m = bpy.data.materials.new(n); m.use_nodes = True; b = next(x for x in m.node_tree.nodes if x.type == 'BSDF_PRINCIPLED'); b.inputs["Base Color"].default_value = (*c, 1); b.inputs["Roughness"].default_value = .7; m.diffuse_color = (*c, 1); return m
G = {"A": mt("ARMY_pxA", (.05, .055, .075)), "B": mt("ARMY_pxB", (.085, .045, .035))}; SN = mt("ARMY_pxsnow", (.6, .63, .68)); WD = mt("ARMY_pxwood", (.07, .045, .03)); FL = [mt("ARMY_pxf0", (.35, .06, .04)), mt("ARMY_pxf1", (.05, .07, .16)), mt("ARMY_pxf2", (.4, .37, .3))]
def mk(nm, c, v, f, mats, mi=None):
    m = bpy.data.meshes.new(nm); m.from_pydata(np.asarray(v).tolist(), [], [list(map(int, x)) for x in f]); [m.materials.append(x) for x in mats]; (m.polygons.foreach_set("material_index", mi) if mi is not None else 0); m.polygons.foreach_set("use_smooth", [True] * len(m.polygons)); o = bpy.data.objects.new(nm, m); c.objects.link(o); return o
RANK = ["BRACE", "LEAN", "TURN", "SHOUT", "STEP", "COLD", "SLANT", "PORT"]; k = 0
for side in "BA":
    for nm in A.APOSES:
        if side == "A" and nm in ("DRAW", "NOCK"): continue
        d = np.load(P(f'work/ARMY/data/pose_{nm}.npz')); M = d['M']; X = np.einsum('vb,bij,vj->vi', W, M[:, :3, :3], B_['v']) + W @ M[:, :3, 3]; V_ = [X]; F = [T]; n = len(X)
        for s in "RL": h = d["H" + s]; V_.append(Hd[s + "v"] @ h[:3, :3].T + h[:3, 3]); F.append(Hd[s + "t"] + n); n += len(V_[-1])
        hd = M[gn.index("head")]; a = np.linspace(0, 2 * np.pi, 25)[:-1]; q = np.r_[[[0, -.03, 1.88]], np.c_[.235 * np.cos(a), -.03 + .235 * np.sin(a), np.full(24, 1.72)]] @ hd[:3, :3].T + hd[:3, 3]; F.append([(n, n + 1 + j, n + 1 + (j + 1) % 24) for j in range(24)]); V_.append(q); V_ = np.concatenate(V_) @ S90.T; nf = sum(len(f) for f in F); F = [x for f in F for x in f]; mi = [0] * (nf - 24) + [1] * 24
        for l, r in enumerate(LV):
            o = mk(f"AS_{k:03d}_{l}", cs, V_, F, [G[side], SN], mi); m = o.modifiers.new("d", 'DECIMATE'); m.ratio = r; e = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); o.modifiers.clear(); o.data = e
        s = dict(pose=nm, side=side, top=float(q[:, 2].max()), hat=[float(x) for x in S90 @ q.mean(0)])
        if "spear" in d: sp = d["spear"]; w = A.APOSES[nm]["spear"]; t = w["R"]; s["spear"] = dict(grip=(S90 @ (sp[:3] + sp[3:6] * t)).tolist(), dir=(S90 @ sp[3:6]).tolist(), b=float(t - (w["butt"] or 0)))
        meta["soldiers"].append(s); k += 1
r = np.random.default_rng(3)
for i in range(8):
    L = [3.3, 3.6, 3.9, 4.2, 4.5, 3.75, 4.05, 3.0][i]; meta["spears"].append(dict(len=L))
    for l in range(3):
        n = (12, 6, 4)[l]; a = np.linspace(0, 2 * np.pi, n + 1)[:-1]; z = [0, L - .16, L - .15, L]; rd = [.016, .013, .011, .001]; V_ = np.array([[rr * math.cos(t), rr * math.sin(t), zz] for rr, zz in zip(rd, z) for t in a]); mk(f"AP_{i:03d}_{l}", cp, V_, [(j * n + q, j * n + (q + 1) % n, j * n + n + (q + 1) % n, j * n + n + q) for j in range(3) for q in range(n)], [WD])
for i in range(6):
    nx, nz_ = 10, 40; z, x = np.meshgrid(np.linspace(1.9, 5.0, nz_), np.linspace(0, .62, nx), indexing='ij'); y = x + .06 * np.sin(z * 3 + i); X = np.stack([.12 * np.sin(x * 7 + z * 2 + i) + .05, y, z - .1 * x], -1).reshape(-1, 3); F = [(a * nx + b, a * nx + b + 1, a * nx + nx + b + 1, a * nx + nx + b) for a in range(nz_ - 1) for b in range(nx - 1)]; n = len(X); a = np.linspace(0, 2 * np.pi, 7)[:-1]
    X = np.r_[X, [[.022 * math.cos(t), .022 * math.sin(t), zz] for zz in (0, 5.2) for t in a]]; F += [(n + j, n + (j + 1) % 6, n + 6 + (j + 1) % 6, n + 6 + j) for j in range(6)]; mk(f"AF_{i:03d}", cf, X, F, [FL[i % 3], WD], [0] * (len(F) - 6) + [1] * 6); meta["flags"].append(dict(side=(0, 1, 2)[i % 3]))
json.dump(meta, open(P("core", "army_meta.json"), "w"), indent=0); publish("ARMY"); print(k, "soldiers", sum(len(o.data.polygons) for o in cs.objects), "faces")
