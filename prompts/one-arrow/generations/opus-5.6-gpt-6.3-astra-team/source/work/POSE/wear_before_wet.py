"""POSE: things that make soldiers different: cloth wrapped round face and neck, straw rain cape (mino), headband knot."""
import bpy, math, random, numpy as np
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree
import samurai as SM
def smooth(a, n, wrap=True):
    for _ in range(n):
        p = np.pad(a, ((1, 1), (0, 0)), mode='edge'); a = (np.roll(a, 1, 1) + np.roll(a, -1, 1) + p[:-2] + p[2:] + 2 * a) / 6
    return a
def noise(th, z, seed, f):
    r = np.random.default_rng(seed); s = 0
    for k in range(7): a, b, c = r.integers(1, 1 + f), r.uniform(-1, 1) * f * 9, r.uniform(0, 6.3); s = s + np.sin(a * th + b * z + c) * r.uniform(.4, 1)
    return s / 3.
def grid(name, X, c, m, uv, thick, bone="head"):
    """rows x columns points, closed in the column direction"""
    R, C, _ = X.shape; vs = [tuple(p) for p in X.reshape(-1, 3)]; fs = [(i * C + j, i * C + (j + 1) % C, (i + 1) * C + (j + 1) % C, (i + 1) * C + j) for i in range(R - 1) for j in range(C)]
    o = SM.mesh(name, vs, fs, c, m, bone, True); u = o.data.uv_layers.new(name="UVMap"); lu = []
    for f in o.data.polygons:
        js = [o.data.loops[l].vertex_index % C for l in f.loop_indices]; hi = max(js) > C - 2 and min(js) == 0
        for l in f.loop_indices: v = o.data.loops[l].vertex_index; j = v % C; j = C if hi and j == 0 else j; lu += [j / C * uv[0], (v // C) / R * uv[1]]
    u.data.foreach_set("uv", lu); s = o.modifiers.new("s", 'SOLIDIFY'); s.thickness = thick; s.offset = 1; return o
def face_wrap(c, rig, cloth_mat, cord_mat, seed, fine=1):
    """fukumen: a strip of cloth pulled tight over nose, mouth and jaw, its end wound round the neck. Eyes stay free under the visor."""
    f = SM.P("publish", "BODY.blend")
    with bpy.data.libraries.load(f, link=False) as (s, d): d.objects = ["BODY_mesh"]
    b = d.objects[0]; v = np.empty(len(b.data.vertices) * 3, np.float32); b.data.vertices.foreach_get("co", v); v = v.reshape(-1, 3); W = np.array(b.matrix_world); v = v @ W[:3, :3].T + W[:3, 3]; bpy.data.objects.remove(b)
    v = v[(v[:, 2] > 1.44) & (v[:, 2] < 1.705) & (abs(v[:, 0]) < .105)]; ay = -.052; th = np.arctan2(v[:, 0], -(v[:, 1] - ay)); r = np.hypot(v[:, 0], v[:, 1] - ay); C, R = 120, 44; F = fine
    T = np.linspace(0, 2 * math.pi, C, endpoint=False); T = (T + math.pi) % (2 * math.pi) - math.pi; front = np.clip((np.cos(T) - .25) / .5, 0, 1); top = 1.668 - .056 * front ** .6; G = np.zeros((R, C)); Z = np.zeros((R, C))
    for i in range(R):
        z = 1.468 + (top - 1.468) * i / (R - 1); Z[i] = z
        for j in range(C): k = (abs((th - T[j] + math.pi) % (2 * math.pi) - math.pi) < .11) & (abs(v[:, 2] - z[j]) < .010); G[i, j] = r[k].max() if k.any() else .06
    for _ in range(3): G = np.maximum(G, .985 * np.maximum(np.roll(G, 1, 1), np.roll(G, -1, 1)))      # taut: it bridges hollows
    G = np.maximum(G, smooth(G, 14)); G = smooth(G, 5) + .0075; TT = np.tile(T, (R, 1)); w = 1 - np.linspace(0, 1, R)[:, None]
    if F > 1:       # finer mesh for the lens: resample, then real folds
        from numpy import interp
        def up(A, per=False):
            B = np.stack([interp(np.linspace(0, R - 1, R * F), np.arange(R), A[:, j]) for j in range(C)], 1); B = np.concatenate([B, B[:, :1]], 1); return np.stack([interp(np.arange(C * F) / F, np.arange(C + 1), B[i]) for i in range(R * F)], 0)
        G, Z = smooth(up(G), 6), up(Z); C2, R3 = C * F, R * F; T2 = np.linspace(0, 2 * math.pi, C2, endpoint=False); T2 = (T2 + math.pi) % (2 * math.pi) - math.pi; TT = np.tile(T2, (R3, 1)); w = 1 - np.linspace(0, 1, R3)[:, None]
    else: R3 = R
    X0, dz = TT * .092, Z - 1.598; ang = np.arctan2(dz, np.abs(X0) + 1e-6); far = np.hypot(X0, dz); sd = np.where(TT > 0, 1.7, 0) + seed      # folds run from the tip of the nose to jaw and ear
    k1 = np.sin(ang * 13 + 2.2 * noise(TT, Z * .5, seed + 5, 3) + sd); k2 = np.sin(ang * 7 + 1.4 + 1.6 * noise(TT, Z * .4, seed + 6, 3) - sd); q = lambda k: np.maximum(0, k) ** 1.6
    amp = np.clip((far - .018) / .05, 0, 1) * np.clip((.16 - far) / .06, .25, 1); G = G + amp * (.0050 * q(k1) + .0062 * q(k2)); cross = np.sin((dz * 210 + np.abs(X0) * 95) + 2.5 * noise(TT, Z * .6, seed + 7, 4)); G = G + .0034 * q(cross) * np.clip((w - .35) / .4, 0, 1)
    G = G + noise(TT, Z * 2.2, seed + 1, 9) * .0008
    e = np.arange(R3)[::-1][:, None] / (R3 / 44); G = G + .0016 * np.exp(-((e - 1.6) / 1.1) ** 2); G[-1] -= .0022       # rolled upper edge
    X = np.stack([G * np.sin(TT), ay - G * np.cos(TT), Z + noise(TT, Z, seed + 2, 4) * .0016], -1); o = [grid("POSE_wrap", X, c, cloth_mat, (.56, .20), .0018)]; TT = np.tile(np.linspace(0, 2 * math.pi, C, endpoint=False), (R, 1))
    Cb, Rb = 120 * F, 14 * F; tb = np.linspace(0, 2 * math.pi, Cb, endpoint=False); tb = (tb + math.pi) % (2 * math.pi) - math.pi; hr = np.array([r[(abs((th - x + math.pi) % (2 * math.pi) - math.pi) < .12) & (v[:, 2] > 1.655) & (v[:, 2] < 1.695)].max(initial=.07) for x in tb])      # headband under the helmet
    for _ in range(10 * F): hr = (np.roll(hr, 1) + np.roll(hr, -1) + 2 * hr) / 4
    h = np.linspace(0, 1, Rb)[:, None]; TB = np.tile(tb, (Rb, 1)); rb = hr[None] + .0055 + .0022 * np.maximum(0, np.sin(h * 15 + 1.5 * noise(TB, h * .05, seed + 9, 4))) ** 1.4 - .003 * (np.abs(h - .5) * 2) ** 6; zb = 1.6575 + .036 * h + .0025 * noise(TB, h * .02, seed + 10, 3)
    o.append(grid("POSE_headband", np.stack([rb * np.sin(TB), ay - rb * np.cos(TB), zb], -1), c, cloth_mat, (.56, .036), .0014))
    R2 = 30 * F; C = C * F; T = np.linspace(0, 2 * math.pi, C, endpoint=False); a = np.linspace(-1.9, 2.1, R2)[:, None]; TT = np.tile(T, (R2, 1)); rr = .031 + .006 * noise(TT, a * .3, seed + 3, 3) + .0042 * np.abs(noise(TT * 1, a * .8, seed + 4, 6)) + .0034 * np.maximum(0, np.sin(a * 6.5 + 1.3 * noise(TT, a * .2, seed + 8, 3) + 1.1 * np.sin(TT * 2 + seed))) ** 1.5; big = .083 + .010 * np.cos(TT)
    Z2 = 1.487 + .010 * np.sin(TT + seed) - .012 * np.cos(TT); X = np.stack([(big + rr * np.cos(a)) * np.sin(TT) * .98, ay + .016 - (big + rr * np.cos(a)) * np.cos(TT), Z2 + rr * np.sin(a)], -1); o.append(grid("POSE_scarf", X, c, cloth_mat, (.62, .16), .0018))
    pts = [(-.103, -.060, 1.668), (-.099, -.072, 1.61), (-.078, -.112, 1.553), (-.045, -.153, 1.518), (0, -.166, 1.507), (.045, -.153, 1.518), (.078, -.112, 1.553), (.099, -.072, 1.61), (.103, -.060, 1.668)]
    o.append(SM.tube("POSE_wrapcord", pts, [.0032] * len(pts), c, cord_mat, "head", 8))
    for q in o: SM.attach(q, rig)
    return o
def mino(c, rig, D, P0, seed, wind=Vector((-.10, .38, 0)), n=4200):
    """straw rain cape: three tiers of long strands hung from a cord round the neck, falling over shoulders and back; every strand slides off the armour it meets"""
    r = random.Random(seed); vl = bpy.context.view_layer; vl.update(); dg = bpy.context.evaluated_depsgraph_get(); vs, fs = [], []
    for o in c.all_objects:
        if o.type != 'MESH' or o.hide_render or not any(k in o.name for k in ("_do", "_sode", "kusazuri", "straps", "_cloth", "robe", "trousers", "lame", "suneate", "haidate", "SAYA")) or "lacing" in o.name: continue
        e = o.evaluated_get(dg); me = e.to_mesh(); W = o.matrix_world; k = len(vs); vs += [W @ v.co for v in me.vertices]; fs += [tuple(k + i for i in p.vertices) for p in me.polygons]; e.to_mesh_clear()
    T = BVHTree.FromPolygons(vs, fs); Q = P0 @ D["chest"]; Qi = Q.inverted(); g = Vector((0, 0, -1)); lie = (Q.to_3x3() @ g).normalized().z > -.5; wind = wind * (.15 if lie else 1); V, F, U, tone = [], [], [], []; axis = Q @ Vector((0, -.02, 1.45)); tiers = [(.135, 1.500, .30, .34), (.165, 1.472, .40, .36), (.175, 1.440, .50, .30)]
    for k in range(n):
        u = r.random(); tier = 0 if u < tiers[0][3] else 1 if u < .70 else 2; rad, z, L, _ = tiers[tier]; a = r.triangular(-1, 1, 0) * 2.25; a = r.uniform(-2.2, 2.2); clump = round(a * 9) / 9; a = a * .55 + clump * .45
        L *= r.uniform(.72, 1.12) * (1 - .35 * max(0, abs(a) - 1.5)); p = Vector((math.sin(a) * rad, -.02 + math.cos(a) * rad * .78, z + r.uniform(-.008, .008))); out = Vector((math.sin(a) * .5, math.cos(a) * .12, -.9)) if lie else Vector((math.sin(a), math.cos(a), .25)); p = Q @ p; d = (Q.to_3x3() @ out).normalized(); N = 9; st = L / N; pts = [p]; off = .010 + .016 * r.random() + .006 * tier; jit = Vector((r.gauss(0, .11), r.gauss(0, .11), 0))
        for i in range(N):
            d = (d + (g + wind * (i / N) + jit) * .55).normalized(); q = pts[-1] + d * st; hit = T.find_nearest(q, .12)
            if hit[0] is not None:
                h, nn, _, dist = hit; s = q - h
                if s.dot(nn) < 0 and dist < .10: q = h + nn * off
                elif dist < off: q = h + (s.normalized() if dist > 1e-5 else nn) * off
                if q.z < .02: q.z = .02
            dq = q - pts[-1]; d = dq.normalized() if dq.length > 1e-5 else d; pts.append(pts[-1] + d * st)
        w0 = r.uniform(.0020, .0044); k0 = len(V); side = (Q.to_3x3() @ Vector((math.cos(a), -math.sin(a), 0))).normalized(); tw = r.uniform(-1, 1); t = r.random()
        for i, q in enumerate(pts):
            e = (pts[min(N, i + 1)] - pts[max(0, i - 1)]).normalized(); sd = Matrix.Rotation(tw * i * .25, 3, e) @ side; w = w0 * (1 - .75 * (i / N) ** 2); up = e.cross(sd).normalized() * w * .45
            V += [Qi @ (q - sd * w), Qi @ (q + up), Qi @ (q + sd * w)]; tone += [t, t, t]
        F += [(k0 + i * 3 + j, k0 + i * 3 + j + 1, k0 + i * 3 + j + 4, k0 + i * 3 + j + 3) for i in range(N) for j in (0, 1)]
    m = SM.mat("POSE_straw", (.20, .145, .070), .78); nt = m.node_tree; b = next(x for x in nt.nodes if x.type == 'BSDF_PRINCIPLED')
    if not nt.nodes.get("tone"):
        at = nt.nodes.new("ShaderNodeAttribute"); at.name = "tone"; at.attribute_name = "tone"; cr = nt.nodes.new("ShaderNodeValToRGB"); cr.color_ramp.elements[0].color = (.045, .032, .018, 1); cr.color_ramp.elements[1].color = (.26, .19, .095, 1); x = cr.color_ramp.elements.new(.5); x.color = (.125, .088, .042, 1); nt.links.new(at.outputs["Fac"], cr.inputs[0]); nt.links.new(cr.outputs[0], b.inputs["Base Color"])
        b.inputs["Transmission Weight"].default_value = 0
    o = SM.mesh("POSE_mino", [tuple(v) for v in V], F, c, m, "chest", True); at = o.data.attributes.new("tone", 'FLOAT', 'POINT'); at.data.foreach_set("value", tone); SM.attach(o, rig)
    ring = [Vector((math.sin(a) * .137, -.02 + math.cos(a) * .137 * .8, 1.503)) for a in np.linspace(-2.35, 2.35, 40)]; o2 = SM.tube("POSE_minocord", [tuple(p) for p in ring], [.0085 + .002 * math.sin(i * 2.1) for i in range(40)], c, m, "chest", 10); a2 = o2.data.attributes.new("tone", 'FLOAT', 'POINT'); a2.data.foreach_set("value", [.45] * len(o2.data.vertices)); SM.attach(o2, rig); print("MINO", n, "strands"); return o
