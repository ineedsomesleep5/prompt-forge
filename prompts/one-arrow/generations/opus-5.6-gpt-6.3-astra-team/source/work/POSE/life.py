"""POSE: things that lag behind the body. Own time tau (seconds, 0 = tuned pose); every man starts from rest at -.16 and has full speed from -.10 on."""
import bpy, math, numpy as np
from mathutils import Matrix, Vector, Quaternion
import samurai as SM, battle as BT
T0, T1 = -.16, .10
def own_s(tau): return -.13 if tau <= T0 else -.13 + (tau - T0) ** 2 / .12 if tau < -.10 else min(tau, T1)
def track(p, step):
    """[(tau, solved bones)] of the whole blow"""
    n = int(round((T1 - T0) / step)); return [(T0 + i * step, SM.solve(BT.moved(p, own_s(T0 + i * step)))) for i in range(n + 1)]
def arr(m): return np.array([list(r) for r in m], float)
def pieces(c):
    return [o for o in c.objects if o.type == 'MESH' and not o.hide_render and o.get("pivot") is not None and o.parent_type == 'BONE' and o.parent_bone not in ("", "sword", "saya") and (o.get("part") in ("CUIRASS", "SLEEVES") or any(x in o.name.lower() for x in ("tassel", "cord", "agemaki")))]
def swing_bones(c, rig, D, p):
    """every hanging plate, skirt panel and tassel gets a bone at its pivot. Returns {bone: [(tau, quaternion in bone space)]}"""
    P = pieces(c); grp = {}; info = {}
    for o in P:         # pieces that share a pivot (plate + its lacing + rivets) move as one
        pv = np.array(list(o["pivot"]), float); k = (o.parent_bone, tuple(np.round(pv / .006).astype(int))); M = arr(o.matrix_basis); n = len(o.data.vertices); a = np.empty(n * 3, np.float32); o.data.vertices.foreach_get("co", a); a = a.reshape(-1, 3) @ M[:3, :3].T + M[:3, 3]; grp.setdefault(k, []).append((o, pv, a.mean(0), n, a))
    if not grp: return {}
    bpy.ops.object.select_all(action='DESELECT'); rig.hide_set(False); rig.select_set(True); bpy.context.view_layer.objects.active = rig; bpy.ops.object.mode_set(mode='EDIT'); eb = rig.data.edit_bones
    for i, (k, L) in enumerate(sorted(grp.items(), key=lambda q: str(q[0]))):
        pv = np.mean([q[1] for q in L], 0); w = np.array([q[3] for q in L], float); com = (np.array([q[2] for q in L]) * w[:, None]).sum(0) / w.sum(); size = max(np.linalg.norm(q[4] - pv, axis=1).max() for q in L); hx = next((q[0]["hang_axis"] for q in L if q[0].get("hang_axis") is not None), None); nm = "sw%02d" % i
        if np.linalg.norm(com - pv) < .012: continue
        e = eb.new(nm); e.head = Vector(pv); e.tail = Vector(pv) + Vector((0, 0, .06)); e.parent = eb[k[0]]; e.use_connect = False
        for q in L: q[0]["swing"] = nm
        info[nm] = (k[0], pv, com - pv, size, None if hx is None else np.array(list(hx), float), L[0][0].name)
    bpy.ops.object.mode_set(mode='OBJECT'); step = .0025; T = track(p, step); R = {}
    for nm, (b, pv, h, size, ax, label) in info.items():
        D[nm] = D[b]; l = np.linalg.norm(h); hh = h / l; B = [arr(d[b]) for _, d in T]; pp = [m[:3, :3] @ pv + m[:3, 3] for m in B]; x = pp[0] + B[0][:3, :3] @ h; v = np.zeros(3); w2, cd = ((15. ** 2, 7.) if ax is not None else (10. ** 2, 3.5)); rest = rig.data.bones[nm].matrix_local.to_3x3(); out = []; big = 0
        for i, m in enumerate(B):
            if i:
                for u in (.5, 1.):
                    pi = pp[i - 1] * (1 - u) + pp[i] * u; vp = (pp[i] - pp[i - 1]) / step; xf = pi + (B[i - 1][:3, :3] * (1 - u) + m[:3, :3] * u) @ h; v = v + (-w2 * (x - xf) - cd * (v - vp)) * step / 2; x0 = x; x = x + v * step / 2; d = x - pi; x = pi + d * (l / max(1e-9, np.linalg.norm(d))); v = (x - x0) / (step / 2)
            d = m[:3, :3].T @ (x - pp[i]) / l
            if ax is not None:
                a_ = ax / np.linalg.norm(ax); f, g = hh - a_ * (hh @ a_), d - a_ * (d @ a_); th = math.atan2(np.cross(f, g) @ a_, f @ g); hi, lo = (math.radians(34), math.radians(3)) if "kusazuri" in label else (math.radians(40), math.radians(5)); th = hi * math.tanh(th / hi) if th > 0 else lo * math.tanh(th / lo); Q = Matrix.Rotation(th, 3, Vector(a_)); big = max(big, abs(th))
            else:
                q = Vector(hh).rotation_difference(Vector(d)); th = .9 * math.tanh(q.angle / .9); Q = Matrix.Rotation(th, 3, q.axis) if q.angle > 1e-5 else Matrix.Identity(3); big = max(big, th)
            out.append((T[i][0], (rest.inverted() @ Q @ rest).to_quaternion()))
        R[nm] = out; print("SWING %s on %s  l %.2f %s max %.0f deg" % (label, b, l, "free" if ax is None else "hinge", math.degrees(big)))
    return R
def key_swing(rig, R, s, f):
    for nm, L in R.items():
        u = (min(max(s, T0), T1) - T0) / (L[1][0] - L[0][0]); i = min(int(u), len(L) - 2); q = L[i][1].slerp(L[i + 1][1], u - i); pb = rig.pose.bones[nm]; pb.rotation_mode = 'QUATERNION'; pb.rotation_quaternion = q; pb.keyframe_insert("rotation_quaternion", frame=f)
def residual(o, p, D0, P0):
    """the simulation has the whole motion in it, the cloth's bones have it too: take the bones out of the shape keys, what stays is the lag"""
    K = o.data.shape_keys.key_blocks; ms = list(o.data["keys_ms"]); n = len(o.data.vertices); W = np.zeros((n, len(o.vertex_groups)), np.float32)
    for v in o.data.vertices:
        for g in v.groups: W[v.index, g.group] = g.weight
    W /= np.maximum(W.sum(1, keepdims=True), 1e-6); names = [g.name for g in o.vertex_groups]; use = [i for i in range(len(names)) if W[:, i].any()]; lag = []
    for k, t in zip(K, ms):
        D = SM.solve(BT.moved(p, t / 1000)); M = np.zeros((n, 4, 4), np.float32)
        for i in use: M += W[:, i, None, None] * arr(P0 @ D[names[i]] @ D0[names[i]].inverted() @ P0.inverted()).astype(np.float32)
        x = np.empty(n * 3, np.float32); k.data.foreach_get("co", x); x = np.c_[x.reshape(-1, 3), np.ones(n, np.float32)]; y = np.linalg.solve(M.astype(float), x[:, :, None])[:, :3, 0].astype(np.float32); k.data.foreach_set("co", y.ravel()); lag.append(y)
    i0 = min(range(len(ms)), key=lambda i: abs(ms[i])); d = np.linalg.norm(lag[0] - lag[i0], axis=1); e = np.linalg.norm(lag[-1] - lag[i0], axis=1); o.data.vertices.foreach_set("co", lag[0].ravel()); o.data.update()
    print("LAG %s mean/95pct cm  before %.1f/%.1f  after %.1f/%.1f" % (o.name, d.mean() * 100, np.percentile(d, 95) * 100, e.mean() * 100, np.percentile(e, 95) * 100))
FLEX = list(range(326, 436))      # film frames, fixed
def flex(o, clock, side):
    """the crossed blades bend and shiver: nodes at the guard and at the contact, the free tip whips"""
    n = len(o.data.vertices); x = np.empty(n * 3, np.float32); o.data.vertices.foreach_get("co", x); x = x.reshape(-1, 3); z = x[:, 2]; c = BT.CROSS["along"]; g = np.where(z < 0, 0, np.where(z < c, -.131 * np.sin(np.pi * np.clip(z / c, 0, 1)), 0)) ; u = np.clip((z - c) / .4, 0, 1.2); g = g + np.where(z >= c, u * (.55 + .45 * u), 0)
    if not o.data.shape_keys: o.shape_key_add(name="Basis", from_mix=False)
    for nm, d in (("flat", (.010, 0, 0)), ("edge", (0, .0035, 0))): k = o.shape_key_add(name=nm, from_mix=False); k.slider_min = -2; k.slider_max = 2; k.data.foreach_set("co", (x + g[:, None] * np.array(d, np.float32)).astype(np.float32).ravel())
    KB = o.data.shape_keys.key_blocks
    for f in FLEX:
        s = clock(f); q = BT._sm(BT.HIT, BT.HIT + .03, s)
        KB["flat"].value = max(-2, min(2, 1.0 * BT.ring(s, 105 if side > 0 else 91, .030) + .18 * BT.ring(s, 260, .012) + .22 * q * side)); KB["edge"].value = max(-2, min(2, .9 * BT.ring(s, 170, .016) - .9 * q))
        for k in ("flat", "edge"): KB[k].keyframe_insert("value", frame=f)
    print("FLEX", o.name, n, "verts, in the blade", int((z > .02).sum()))
