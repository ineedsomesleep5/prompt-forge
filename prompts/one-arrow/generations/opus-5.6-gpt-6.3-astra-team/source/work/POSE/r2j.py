p = "work/POSE/wear.py"; s = open(p, encoding="utf8").read(); L = s.split("\n"); a = next(i for i, l in enumerate(L) if l.startswith("def fill(")); b = next(i for i in range(a + 1, len(L)) if L[i].startswith("def "))
new = '''def fill(c, rig):
    """dark under-coat between body and cuirass: nobody looks through an armhole into an empty shell. Measured from the axis of the chest outwards: it ends 10 mm behind the plates, 12 mm over the body where there are none"""
    import bmesh
    with bpy.data.libraries.load(SM.P("publish", "BODY.blend"), link=False) as (s, d): d.objects = ["BODY_mesh"]
    b = d.objects[0]; gi = {g.index for g in b.vertex_groups if g.name in ("chest", "spine", "clav.L", "clav.R")}; ga = {g.index for g in b.vertex_groups if g.name.startswith(("upperarm", "forearm"))}; names = [g.name for g in b.vertex_groups]; me = b.data.copy(); W = b.matrix_world.copy(); o = bpy.data.objects.new("POSE_fill", me)
    ok = {v.index for v in me.vertices if sum(g.weight for g in v.groups if g.group in gi) > .55 * max(1e-6, sum(g.weight for g in v.groups)) and sum(g.weight for g in v.groups if g.group in ga) < .25 and 1.13 < (W @ v.co).z < 1.44}
    for n in names: o.vertex_groups.new(name=n)
    bpy.data.objects.remove(b); bm = bmesh.new(); bm.from_mesh(me); bm.transform(W); bm.verts.ensure_lookup_table(); bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.index not in ok], context='VERTS'); bm.verts.index_update(); bm.to_mesh(me); me.update(); c.objects.link(o); o.parent = rig; o.parent_type = 'OBJECT'; o.matrix_parent_inverse = Matrix.Identity(4); m = o.modifiers.new("RIG", 'ARMATURE'); m.object = rig
    vl = bpy.context.view_layer; vl.update(); dg = bpy.context.evaluated_depsgraph_get(); pl = [q for q in c.all_objects if q.type == 'MESH' and not q.hide_render and q.name.startswith("CUI_") and q.name.endswith(("_do", "_straps"))]; T = SM._bvh(pl, dg); em = o.evaluated_get(dg).data; X = o.matrix_world; n = len(me.vertices)
    pb = rig.pose.bones["chest"]; C = rig.matrix_world @ pb.matrix @ pb.bone.matrix_local.inverted(); Ci = C.inverted(); R3 = C.to_3x3(); Q = [Ci @ (X @ v.co) for v in em.vertices]; cy = float(np.mean([q.y for q in Q])); wall = np.full(n, np.nan); rad = np.zeros(n); D = []
    for i, q in enumerate(Q):   # Q: the posed point, seen from the unposed chest
        ax = Vector((max(-.07, min(.07, q.x * .5)), cy, q.z)); d = q - ax; rad[i] = d.length; d.normalize(); D.append(d); h = T.ray_cast(C @ ax, (R3 @ d).normalized(), .32) if T else (None,)
        if h[0] is not None: wall[i] = h[3]
    want = np.where(np.isnan(wall), rad + .012, np.minimum(rad + .030, wall - .012)); off = want - rad; E = np.empty(len(me.edges) * 2, np.int32); me.edges.foreach_get("vertices", E); E = E.reshape(-1, 2)
    for _ in range(8):
        s_ = np.zeros(n); k_ = np.zeros(n); np.add.at(s_, E[:, 0], off[E[:, 1]]); np.add.at(s_, E[:, 1], off[E[:, 0]]); np.add.at(k_, E.ravel(), 1); off = np.minimum(np.where(np.isnan(wall), 9, want - rad), .5 * off + .5 * s_ / np.maximum(k_, 1))
    from mathutils import noise as nz
    bm.verts.ensure_lookup_table(); low = [i for i in range(n) if np.isnan(wall[i]) and bm.verts[i].co.z < 1.19]
    for i, v in enumerate(bm.verts): v.co += D[i] * float(off[i] - .003 * abs(nz.noise(Vector((v.co.x * 14, v.co.y * 14, v.co.z * 46)))))
    bmesh.ops.delete(bm, geom=[bm.verts[i] for i in low], context='VERTS'); bm.to_mesh(me); bm.free(); me.materials.clear(); me.materials.append(SM.mat("POSE_hoodcloth", (.016, .014, .013), .92)); me.shade_smooth(); o["part"] = "HOOD"
    vl.update(); dg = bpy.context.evaluated_depsgraph_get(); em = o.evaluated_get(dg).data; out = 0
    for v in em.vertices:
        q = Ci @ (X @ v.co); ax = Vector((max(-.07, min(.07, q.x * .5)), cy, q.z)); d = q - ax; r = d.length; h = T.ray_cast(C @ ax, (R3 @ d).normalized(), .32) if T else (None,); out += h[0] is not None and h[3] < r - .001
    print("FILL", n, "verts, plates", [q.name for q in pl], "behind plate", int((~np.isnan(wall)).sum()), "body outside plate", int((rad > wall).sum()), "still outside", out, "offset mm", (np.percentile(off, [5, 50, 95]) * 1000).round(1)); return o'''
L[a:b] = new.split("\n"); open(p, "w", encoding="utf8").write("\n".join(L))
