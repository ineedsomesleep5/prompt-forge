"""POSE: one dressed man -> few objects: F_<n>_body (all armour, hands, mask; one mesh, one armature modifier), F_<n>_arm (weapon), cloth pieces.  Rest space = bone space, so the rig still moves him."""
import bpy, numpy as np, time
from mathutils import Matrix, Vector
def tri(me): return sum(1 for _ in ()) if False else int(len(me.loops) - 2 * len(me.polygons))
def bake(o, rig, D, P0, dg, coll):
    """evaluated mesh without its armature, in the rest space of its bone; vertex groups = bones"""
    W = o.matrix_world.copy(); b = o.parent_bone if o.parent_type == 'BONE' and o.parent == rig else None; e = o.evaluated_get(dg); me = bpy.data.meshes.new_from_object(e, preserve_all_data_layers=True, depsgraph=dg)
    if not len(me.polygons): bpy.data.meshes.remove(me); return None
    X = (P0 @ D[b]).inverted() @ W if b else P0.inverted() @ W; me.transform(X)
    if X.determinant() < 0: me.flip_normals()
    n = bpy.data.objects.new("b_" + o.name, me); coll.objects.link(n); ms = [s.material for s in o.material_slots]
    if len(ms):
        idx = np.empty(len(me.polygons), np.int32); me.polygons.foreach_get("material_index", idx); me.materials.clear(); [me.materials.append(m) for m in ms]; me.polygons.foreach_set("material_index", np.minimum(idx, len(ms) - 1))
    if b: g = n.vertex_groups.new(name=b); g.add(range(len(me.vertices)), 1., 'REPLACE')
    else:
        for g in o.vertex_groups:
            if g.name not in n.vertex_groups: n.vertex_groups.new(name=g.name)
    return n
def join(obs, name):
    bpy.ops.object.select_all(action='DESELECT')
    for o in obs: o.select_set(True)
    bpy.context.view_layer.objects.active = obs[0]
    if len(obs) > 1: bpy.ops.object.join()
    obs[0].name = name; obs[0].data.name = name; return obs[0]
def decimate(o, faces):
    t = tri(o.data)
    if t <= faces * 1.05: return t, t
    m = o.modifiers.new("dec", 'DECIMATE'); m.ratio = faces / t; m.use_collapse_triangulate = True; dg = bpy.context.evaluated_depsgraph_get(); me = bpy.data.meshes.new_from_object(o.evaluated_get(dg), preserve_all_data_layers=True, depsgraph=dg); o.modifiers.remove(m); old = o.data; me.name = old.name; o.data = me; bpy.data.meshes.remove(old); return t, tri(me)
SKIP = ("_mail", "_links", "_stitch.", "bowl_lining", "_ring", "MASK_A_skin_", "SAYA_INNER", "_RAYSKIN", "_CORE", "_PEG", "_MENUKI")
FAR = ('guard1', 'smash1', 'cut2', 'guard2', 'thrust2', 'parry2', 'grap2', 'run1')      # never closer than 2.2 m to the lens
def compact(c, rig, D, P0, name, budget=420000, mail=False):
    t0 = time.time(); arms = []; body = []; big_ = []; vl = bpy.context.view_layer
    for o in c.objects:
        for m in o.modifiers:
            if m.type == 'ARMATURE' and o.get("part") != "CLOTH": m.show_viewport = False
            if m.type == 'SUBSURF': m.levels = 0; m.render_levels = 0
    vl.update(); dg = bpy.context.evaluated_depsgraph_get()
    src = [o for o in c.objects if o.type == 'MESH' and o.get("part") != "CLOTH" and not o.name.startswith('POSE_under_robe')]
    for o in c.objects:
        if o.name.startswith('POSE_under_robe'): o['nolod'] = 1; o['part'] = 'UNDER'; o.name = f'F_{name}_under'; [setattr(m, 'show_viewport', True) for m in o.modifiers]
    for o in src:
        if o.hide_render or (not mail and any(k in o.name for k in SKIP)): continue
        n = bake(o, rig, D, P0, dg, c)
        lim = 0 if not n else (16000 if 'HANDS' in n.name else 7000 if 'SAYA' in n.name or 'KATANA' in n.name else 40000 if '_sode' in n.name else 10 ** 7) * (1 if budget < 1e6 else 4)
        if n and tri(n.data) > lim * 1.1: big_.append((n.name, tri(n.data) // 1000)); decimate(n, lim)
        if n and name in FAR and tri(n.data) > 1500 and 'waraji' not in n.name: decimate(n, int(tri(n.data) * (.42 if name != 'run1' else .6)))
        if n: (arms if o.parent_type == 'BONE' and o.parent_bone == "sword" else body).append(n)
    for o in src: bpy.data.objects.remove(o)
    t1 = time.time(); big = join(body, f"F_{name}_body"); a = b = tri(big.data); out = [big]
    if arms: out.append(join(arms, f"F_{name}_arm"))
    for o in out:
        o.parent = rig; o.parent_type = 'OBJECT'; o.matrix_parent_inverse = Matrix.Identity(4); o.matrix_basis = Matrix.Identity(4); m = o.modifiers.new("RIG", 'ARMATURE'); m.object = rig; m.use_deform_preserve_volume = True; o["nolod"] = 1; o["part"] = "BODY" if o is big else "ARM"
    for o in c.objects:
        if o.get("part") == "CLOTH":
            o["nolod"] = 1
            for m in list(o.modifiers):
                if m.type == 'SUBSURF': o.modifiers.remove(m)
    T1 = time.time(); print("COMPACT %s body %dk -> %dk, %d materials, %d objects, %.0fs (join from %.0fs)" % (name, a / 1000, b / 1000, len(big.data.materials), len(c.objects), time.time() - t0, t1 - t0), big_[:8]); return out
def frosted(c, rig, D, P0, snow, rime, mud, cell=.006):
    """WORLD's frost on the finished man; the little snow volumes are skinned to the bone they lie on"""
    import frost
    t0 = time.time(); obs = [o for o in c.objects if o.type == 'MESH' and not o.hide_render and o.get('part') != 'ARM']; caps = frost.apply(None, obs, snow=snow, frost=rime, mud=mud, caps=True, cell=cell) or []; vl = bpy.context.view_layer; vl.update(); dg = bpy.context.evaluated_depsgraph_get(); keep = []
    for k in list(caps):
        src = k.parent or next((o for o in obs if k.name.startswith(o.name[:50])), None)
        if src is None or src.get("part") == "CLOTH" or not len(k.data.vertices): bpy.data.objects.remove(k); continue
        e = src.evaluated_get(dg); em = e.to_mesh(); n = len(em.vertices); v = np.empty(n * 3, np.float32); em.vertices.foreach_get("co", v); v = v.reshape(-1, 3); W = np.array(src.matrix_world); v = v @ W[:3, :3].T + W[:3, 3]; e.to_mesh_clear()
        names = {g.index: g.name for g in src.vertex_groups}; VS = src.data.vertices; bone = lambda i: max(((g.weight, names[g.group]) for g in VS[i].groups), default=(0, None))[1]
        if n != len(VS): bpy.data.objects.remove(k); continue
        from mathutils.kdtree import KDTree
        st = max(1, n // 150000); T = KDTree(len(range(0, n, st)))
        for i in range(0, n, st): T.insert(v[i], i)
        T.balance(); KW = k.matrix_world.copy(); by = {}; P = [KW @ q.co for q in k.data.vertices]
        inv = {b: (P0 @ D[b]).inverted() for b in names.values() if b in D}
        for i, p in enumerate(P):
            b = bone(T.find(p)[1])
            if b not in inv: b = "chest"
            by.setdefault(b, []).append(i); k.data.vertices[i].co = (inv.get(b) or (P0 @ D["chest"]).inverted()) @ p
        for b, ix in by.items(): k.vertex_groups.new(name=b).add(ix, 1., 'REPLACE')
        if not k.users_collection or c not in k.users_collection: c.objects.link(k)
        k.parent = rig; k.parent_type = 'OBJECT'; k.matrix_parent_inverse = Matrix.Identity(4); k.matrix_basis = Matrix.Identity(4); m = k.modifiers.new("RIG", 'ARMATURE'); m.object = rig; k["nolod"] = 1; k["part"] = "SNOW"; keep.append(k)
    print("FROSTED %.0fs" % (time.time() - t0), len(keep), "caps", sum(len(k.data.polygons) for k in keep)); return keep
