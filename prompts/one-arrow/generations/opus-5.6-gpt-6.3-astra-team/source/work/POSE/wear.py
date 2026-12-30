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
    G = np.maximum(G, smooth(G, 7)); G = smooth(G, 3) + .0060; TT = np.tile(T, (R, 1)); w = 1 - np.linspace(0, 1, R)[:, None]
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
    if F > 1:       # small sharp creases: across the mouth, and gathered beside the nose
        k3 = np.sin(dz * 330 + 26 * X0 ** 2 / .01 * .12 + 2.4 * noise(TT * 2, Z * .8, seed + 21, 5)); k4 = np.sin(ang * 23 + 3.0 * noise(TT * 2, Z, seed + 22, 5) + sd); G = G + (.0019 * q(k3) + .0024 * q(k4) * np.clip((far - .02) / .04, 0, 1)) * np.clip((.13 - far) / .05, .2, 1)
    e = np.arange(R3)[::-1][:, None] / (R3 / 44); G = G + .0016 * np.exp(-((e - 1.6) / 1.1) ** 2); G[-1] -= .0022       # rolled upper edge
    X = np.stack([G * np.sin(TT), ay - G * np.cos(TT), Z + noise(TT, Z, seed + 2, 4) * .0016], -1); o = [grid("POSE_wrap", X, c, cloth_mat, (.56, .20), .0018)]; TT = np.tile(np.linspace(0, 2 * math.pi, C, endpoint=False), (R, 1))
    Cb, Rb = 120 * F, 14 * F; tb = np.linspace(0, 2 * math.pi, Cb, endpoint=False); tb = (tb + math.pi) % (2 * math.pi) - math.pi; hr = np.array([r[(abs((th - x + math.pi) % (2 * math.pi) - math.pi) < .12) & (v[:, 2] > 1.655) & (v[:, 2] < 1.695)].max(initial=.07) for x in tb])      # headband under the helmet
    for _ in range(10 * F): hr = (np.roll(hr, 1) + np.roll(hr, -1) + 2 * hr) / 4
    h = np.linspace(0, 1, Rb)[:, None]; TB = np.tile(tb, (Rb, 1)); rb = hr[None] + .0055 + .0022 * np.maximum(0, np.sin(h * 15 + 1.5 * noise(TB, h * .05, seed + 9, 4))) ** 1.4 - .003 * (np.abs(h - .5) * 2) ** 6; zb = 1.6575 + .036 * h + .0025 * noise(TB, h * .02, seed + 10, 3)
    o.append(grid("POSE_headband", np.stack([rb * np.sin(TB), ay - rb * np.cos(TB), zb], -1), c, cloth_mat, (.56, .036), .0014))
    R2 = 34 * F; C = C * F; T = np.linspace(0, 2 * math.pi, C, endpoint=False); a = np.linspace(-2.0, 2.2, R2)[:, None]; TT = np.tile(T, (R2, 1)); u_ = a * 1.0      # two loose turns lying low on the collar, close to the neck: outside 19-20 cm across, so the neck shows between them and the jaw
    fold = .0035 * noise(TT, a * .3, seed + 3, 3) + .0030 * np.abs(noise(TT, a * .8, seed + 4, 6)) + .0042 * np.maximum(0, np.sin(a * 6.5 + 1.3 * noise(TT, a * .2, seed + 8, 3) + 1.1 * np.sin(TT * 2 + seed))) ** 1.5 - .0050 * np.exp(-((a - .15 - .25 * np.sin(TT + seed)) / .20) ** 2)
    big = .076 + .004 * np.abs(np.sin(TT)); ra, rz = .0150 + fold, .0235 + fold
    Z2 = 1.476 - .016 * np.cos(TT) + .005 * np.sin(2 * TT + seed); q_ = big + ra * np.cos(a); X = np.stack([q_ * np.sin(TT), -.028 - q_ * np.cos(TT), Z2 + rz * np.sin(a)], -1); o.append(grid("POSE_scarf", X, c, cloth_mat, (.62, .16), .0018, "neck"))
    pts = [(-.103, -.060, 1.668), (-.099, -.072, 1.61), (-.078, -.112, 1.553), (-.045, -.153, 1.518), (0, -.166, 1.507), (.045, -.153, 1.518), (.078, -.112, 1.553), (.099, -.072, 1.61), (.103, -.060, 1.668)]
    A_ = np.array(pts); e_ = np.concatenate([2 * A_[:1] - A_[1:2], A_, 2 * A_[-1:] - A_[-2:-1]]); u_ = np.linspace(0, len(A_) - 1.0001, 72); i_ = u_.astype(int); f_ = (u_ - i_)[:, None]; a_, b_, d_, g_ = e_[i_], e_[i_ + 1], e_[i_ + 2], e_[i_ + 3]      # smooth cord, twisted, pressed a little into the cloth
    q_ = .5 * (2 * b_ + (d_ - a_) * f_ + (2 * a_ - 5 * b_ + 4 * d_ - g_) * f_ ** 2 + (3 * b_ - a_ - 3 * d_ + g_) * f_ ** 3); q_[:, 1] += .0012 * np.sin(u_ * 5.1); pts = [tuple(x) for x in q_]
    o.append(SM.tube("POSE_wrapcord", pts, [.0026 + .0004 * math.sin(k * 1.9) for k in range(len(pts))], c, cord_mat, "head", 10))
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
        u = r.random(); tier = 0 if u < tiers[0][3] else 1 if u < .70 else 2; rad, z, L, _ = tiers[tier]; a = r.triangular(-1, 1, 0) * 2.25; a = r.uniform(-2.2, 2.2); ci = round(a * 8.5 + .35 * tier); clump = ci / 8.5; wet = random.Random(ci * 31 + tier * 7 + seed); wj = Vector((wet.gauss(0, .17), wet.gauss(0, .17), wet.uniform(-.10, .06))); wl = wet.uniform(.72, 1.12); stick = r.uniform(.25, .80); a = a * (1 - stick) + clump * stick
        L *= wl * r.uniform(.62, 1.10) * (1 - .35 * max(0, abs(a) - 1.5)); p = Vector((math.sin(a) * rad, -.02 + math.cos(a) * rad * .78, z + r.uniform(-.008, .008))); out = Vector((math.sin(a) * .5, math.cos(a) * .12, -.9)) if lie else Vector((math.sin(a), math.cos(a), .25)); p = Q @ p; d = (Q.to_3x3() @ out).normalized(); N = 9; st = L / N; pts = [p]; off = .010 + .016 * r.random() + .006 * tier; stray = r.random() < .07; jit = (Vector((r.gauss(0, .45), r.gauss(0, .45), r.uniform(0, .5))) if stray else wj + Vector((r.gauss(0, .075), r.gauss(0, .075), 0))); brk = r.randrange(3, N) if r.random() < .16 else 99; kink = Vector((r.gauss(0, .8), r.gauss(0, .8), r.uniform(-.9, .2)))
        for i in range(N):
            d = (d + (g + wind * (i / N) + jit) * .55 + (kink if i == brk else Vector())).normalized(); q = pts[-1] + d * st; hit = T.find_nearest(q, .12)
            if hit[0] is not None:
                h, nn, _, dist = hit; s = q - h
                if s.dot(nn) < 0 and dist < .10: q = h + nn * off
                elif dist < off: q = h + (s.normalized() if dist > 1e-5 else nn) * off
                if q.z < .02: q.z = .02
            dq = q - pts[-1]; d = dq.normalized() if dq.length > 1e-5 else d; pts.append(pts[-1] + d * st)
        w0 = r.uniform(.0020, .0044); k0 = len(V); side = (Q.to_3x3() @ Vector((math.cos(a), -math.sin(a), 0))).normalized(); tw = r.uniform(-1, 1); t = min(1., max(0., .55 * wet.random() + .55 * r.random() - .05 + (.25 if stray else 0)))
        for i, q in enumerate(pts):
            e = (pts[min(N, i + 1)] - pts[max(0, i - 1)]).normalized(); sd = Matrix.Rotation(tw * i * .25, 3, e) @ side; w = w0 * (1 - .75 * (i / N) ** 2); up = e.cross(sd).normalized() * w * .45
            V += [Qi @ (q - sd * w), Qi @ (q + up), Qi @ (q + sd * w)]; tone += [t, t, t]
        F += [(k0 + i * 3 + j, k0 + i * 3 + j + 1, k0 + i * 3 + j + 4, k0 + i * 3 + j + 3) for i in range(N) for j in (0, 1)]
    m = SM.mat("POSE_straw", (.12, .085, .042), .46); nt = m.node_tree; b = next(x for x in nt.nodes if x.type == 'BSDF_PRINCIPLED')
    if not nt.nodes.get("tone"):
        at = nt.nodes.new("ShaderNodeAttribute"); at.name = "tone"; at.attribute_name = "tone"; cr = nt.nodes.new("ShaderNodeValToRGB"); cr.color_ramp.elements[0].color = (.018, .013, .008, 1); cr.color_ramp.elements[1].color = (.17, .120, .058, 1); x = cr.color_ramp.elements.new(.5); x.color = (.062, .043, .021, 1); nt.links.new(at.outputs["Fac"], cr.inputs[0]); nt.links.new(cr.outputs[0], b.inputs["Base Color"])
        b.inputs["Transmission Weight"].default_value = 0
    o = SM.mesh("POSE_mino", [tuple(v) for v in V], F, c, m, "chest", True); at = o.data.attributes.new("tone", 'FLOAT', 'POINT'); at.data.foreach_set("value", tone); SM.attach(o, rig)
    ring = [Vector((math.sin(a) * .137, -.02 + math.cos(a) * .137 * .8, 1.503)) for a in np.linspace(-2.35, 2.35, 40)]; o2 = SM.tube("POSE_minocord", [tuple(p) for p in ring], [.0085 + .002 * math.sin(i * 2.1) for i in range(40)], c, m, "chest", 10); a2 = o2.data.attributes.new("tone", 'FLOAT', 'POINT'); a2.data.foreach_set("value", [.45] * len(o2.data.vertices)); SM.attach(o2, rig); print("MINO", n, "strands"); return o

def hood(c, rig):
    """dark arming cap and neck: back of the head, nape and throat, so no helmet is hollow when the lens comes from behind"""
    with bpy.data.libraries.load(SM.P("publish", "BODY.blend"), link=False) as (s, d): d.objects = ["BODY_mesh"]
    import bmesh; b = d.objects[0]; me = b.data.copy(); o = bpy.data.objects.new("POSE_hood", me); W = b.matrix_world.copy()
    for g in b.vertex_groups: o.vertex_groups.new(name=g.name)
    bpy.data.objects.remove(b); bm = bmesh.new(); bm.from_mesh(me); bm.transform(W); bm.normal_update(); bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.z < 1.462 or v.co.z > 1.80 or (v.co.z > 1.525 and v.co.y < -.050) or abs(v.co.x) > (.115 if v.co.z > 1.55 else .078)], context='VERTS')
    for v in bm.verts: v.co -= v.normal * .0045
    bm.to_mesh(me); bm.free(); me.materials.clear(); me.materials.append(SM.mat("POSE_hoodcloth", (.016, .014, .013), .92)); me.shade_smooth(); c.objects.link(o); o["part"] = "HOOD"; o.parent = rig; o.parent_type = 'OBJECT'; o.matrix_parent_inverse = Matrix.Identity(4)
    m = o.modifiers.new("RIG", 'ARMATURE'); m.object = rig; print("HOOD", len(me.polygons)); return o
def fill(c, rig):
    """dark under-coat between body and cuirass: nobody looks through an armhole into an empty shell. Measured from the axis of the chest outwards: it ends 10 mm behind the plates, 12 mm over the body where there are none"""
    import bmesh
    with bpy.data.libraries.load(SM.P("publish", "BODY.blend"), link=False) as (s, d): d.objects = ["BODY_mesh"]
    b = d.objects[0]; gi = {g.index for g in b.vertex_groups if g.name in ("chest", "spine", "clav.L", "clav.R")}; ga = {g.index for g in b.vertex_groups if g.name.startswith(("upperarm", "forearm"))}; names = [g.name for g in b.vertex_groups]; me = b.data.copy(); W = b.matrix_world.copy(); o = bpy.data.objects.new("POSE_fill", me)
    ok = {v.index for v in me.vertices if sum(g.weight for g in v.groups if g.group in gi) > .55 * max(1e-6, sum(g.weight for g in v.groups)) and sum(g.weight for g in v.groups if g.group in ga) < .25 and 1.24 < (W @ v.co).z < 1.44}
    for n in names: o.vertex_groups.new(name=n)
    bpy.data.objects.remove(b); bm = bmesh.new(); bm.from_mesh(me); bm.transform(W); bm.verts.ensure_lookup_table(); bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.index not in ok], context='VERTS'); bm.verts.index_update(); bm.to_mesh(me); me.update(); c.objects.link(o); o.parent = rig; o.parent_type = 'OBJECT'; o.matrix_parent_inverse = Matrix.Identity(4); m = o.modifiers.new("RIG", 'ARMATURE'); m.object = rig
    vl = bpy.context.view_layer; vl.update(); dg = bpy.context.evaluated_depsgraph_get(); pl = [q for q in c.all_objects if q.type == 'MESH' and not q.hide_render and q.name.startswith("CUI_") and q.name.endswith(("_do", "_straps"))]; T = SM._bvh(pl, dg); em = o.evaluated_get(dg).data; X = o.matrix_world; n = len(me.vertices)
    pb = rig.pose.bones["chest"]; C = rig.matrix_world @ pb.matrix @ pb.bone.matrix_local.inverted(); Ci = C.inverted(); R3 = C.to_3x3(); Q = [Ci @ (X @ v.co) for v in em.vertices]; cy = float(np.mean([q.y for q in Q])); wall = np.full(n, np.nan); rad = np.zeros(n); D = []
    for i, q in enumerate(Q):   # Q: the posed point, seen from the unposed chest
        ax = Vector((max(-.07, min(.07, q.x * .5)), cy, q.z)); d = q - ax; rad[i] = d.length; d.normalize(); D.append(d); h = T.ray_cast(C @ ax, (R3 @ d).normalized(), .32) if T else (None,)
        if h[0] is not None: wall[i] = h[3]
    want = np.where(np.isnan(wall), rad + .012, np.minimum(rad + .065, wall - .016)); off = want - rad; E = np.empty(len(me.edges) * 2, np.int32); me.edges.foreach_get("vertices", E); E = E.reshape(-1, 2)
    for _ in range(8):
        s_ = np.zeros(n); k_ = np.zeros(n); np.add.at(s_, E[:, 0], off[E[:, 1]]); np.add.at(s_, E[:, 1], off[E[:, 0]]); np.add.at(k_, E.ravel(), 1); off = np.minimum(np.where(np.isnan(wall), 9, want - rad), .5 * off + .5 * s_ / np.maximum(k_, 1))
    from mathutils import noise as nz
    bm.verts.ensure_lookup_table(); low = [i for i in range(n) if rad[i] > wall[i] + .004]
    for i, v in enumerate(bm.verts): v.co += D[i] * float(off[i] - .003 * abs(nz.noise(Vector((v.co.x * 14, v.co.y * 14, v.co.z * 46)))))
    bmesh.ops.delete(bm, geom=[bm.verts[i] for i in low], context='VERTS'); bm.to_mesh(me); bm.free(); me.materials.clear(); me.materials.append(SM.mat("POSE_hoodcloth", (.016, .014, .013), .92)); me.shade_smooth(); o["part"] = "HOOD"
    vl.update(); dg = bpy.context.evaluated_depsgraph_get(); em = o.evaluated_get(dg).data; out = 0; bad = set()
    for v in em.vertices:
        q = Ci @ (X @ v.co); ax = Vector((max(-.07, min(.07, q.x * .5)), cy, q.z)); d = q - ax; r = d.length; h = T.ray_cast(C @ ax, (R3 @ d).normalized(), .32) if T else (None,); x = h[0] is not None and h[3] < r + .006; out += x; bad.update([v.index] if x else [])
    if bad:
        bm = bmesh.new(); bm.from_mesh(me); bm.verts.ensure_lookup_table(); bad |= {e.other_vert(bm.verts[i]).index for i in list(bad) for e in bm.verts[i].link_edges}; bmesh.ops.delete(bm, geom=[bm.verts[i] for i in bad], context='VERTS'); bm.to_mesh(me); bm.free()
    print("FILL", n, "cut", len(bad), "verts, plates", [q.name for q in pl], "behind plate", int((~np.isnan(wall)).sum()), "body outside plate", int((rad > wall).sum()), "still outside", out, "offset mm", (np.percentile(off, [5, 50, 95]) * 1000).round(1)); return o
def soot(c, f=(.26, .22, .20)):
    """wrapped men: what is left of the face goes dark and matt, the visor's shadow does the rest"""
    for o in c.objects:
        if o.type != 'MESH' or "_skin" not in o.name: continue
        for sl in o.material_slots:
            m = sl.material
            if not m or not m.node_tree or m.name.endswith("_soot"): continue
            m = bpy.data.materials.get(sl.material.name + "_soot") or sl.material.copy(); 
            if not m.name.endswith("_soot"):
                m.name = sl.material.name + "_soot"; nt = m.node_tree
                for b in [n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED']:
                    q = b.inputs["Base Color"]; b.inputs["Specular IOR Level"].default_value *= .35; b.inputs["Coat Weight"].default_value = 0; [nt.links.remove(l) for l in list(b.inputs["Coat Weight"].links)]
                    if q.is_linked: x = nt.nodes.new("ShaderNodeVectorMath"); x.operation = 'MULTIPLY'; x.inputs[1].default_value = f; nt.links.new(q.links[0].from_socket, x.inputs[0]); nt.links.new(x.outputs[0], q)
                    else: v = q.default_value; q.default_value = (v[0] * f[0], v[1] * f[1], v[2] * f[2], 1)
            sl.link = 'OBJECT'; sl.material = m; print("SOOT", o.name, m.name)

def scarf_end(c, rig, mat, seed, pts, w=.046, n=60, m=14):
    """loose end of the neck cloth, torn off its knot and whipping: ribbon along pts (rest space of the head), rolled edges, twist, frayed tip"""
    P = np.array(pts, float); t = np.linspace(0, len(P) - 1, n); i = np.clip(t.astype(int), 0, len(P) - 2); f = (t - i)[:, None]; g = lambda k: P[np.clip(k, 0, len(P) - 1)]
    a, b, d, e = g(i - 1), g(i), g(i + 1), g(i + 2); C = .5 * ((2 * b) + (d - a) * f + (2 * a - 5 * b + 4 * d - e) * f ** 2 + (3 * b - a - 3 * d + e) * f ** 3); r = np.random.default_rng(seed); T = np.gradient(C, axis=0); T /= np.linalg.norm(T, axis=1)[:, None]
    u = np.linspace(0, 1, n); side = np.cross(T, [0, .25, 1]); side /= np.linalg.norm(side, axis=1)[:, None]; up = np.cross(side, T); tw = .5 + 1.5 * u + .5 * np.sin(5 * u + seed); S = side * np.cos(tw)[:, None] + up * np.sin(tw)[:, None]; Nn = np.cross(S, T)
    C = C + Nn * (.016 * u * np.sin(11 * u + seed))[:, None]; v = np.linspace(-1, 1, m); tip = 1 - .12 * r.random(m) * (np.arange(m) % 2); vs, uv, fs = [], [], []
    for i_ in range(n):
        ww = w * (.55 + .45 * min(1, u[i_] * 5)) * (1 - .18 * u[i_])
        for j in range(m):
            k = i_ if i_ < n - 5 else n - 5 + (i_ - n + 5) * tip[j]; k0 = int(k); fr = k - k0; c0 = C[k0] * (1 - fr) + C[min(n - 1, k0 + 1)] * fr; fold = .0075 * math.sin(v[j] * 5.5 + 2.4 * u[i_] + seed) * (1.1 - .5 * u[i_]) + .0025 * math.sin(v[j] * 13 + 5 * u[i_]); vs.append(tuple(c0 + S[i_] * v[j] * ww * .5 + Nn[i_] * fold)); uv.append((v[j] * .5 * w, u[i_] * .34))
    fs = [(i_ * m + j, i_ * m + j + 1, (i_ + 1) * m + j + 1, (i_ + 1) * m + j) for i_ in range(n - 1) for j in range(m - 1)]; o = SM.mesh("POSE_scarfend", vs, fs, c, mat, "head", True); L = o.data.uv_layers.new(name="UVMap"); L.data.foreach_set("uv", [x for q in o.data.loops for x in uv[q.vertex_index]]); q = o.modifiers.new("s", 'SOLIDIFY'); q.thickness = .0014; SM.attach(o, rig); return o
