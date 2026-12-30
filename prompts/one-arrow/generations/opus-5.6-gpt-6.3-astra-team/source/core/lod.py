"""ONE ARROW level of detail. Owner: ASM. Everything here looks at the camera path of the WHOLE film, so all render sections agree.

IN YOUR BUILD SCRIPT (cpu slot), to publish cheaper versions of a dressed figure or prop:
    import lod
    o = lod.reduce(coll_or_objects, faces=60000, name="SOL1_60k", px=1024)      # one joined mesh with all materials and UVs, about that many faces; textures copied down to px. Left out on purpose: hair curves. LEAVE OUT yourself and publish separately: swords, spears, crests, anything thinner than 1 cm (thin parts tear when reduced)
    o = lod.reduce(coll_or_objects, faces=8000, name="SOL1_8k", px=512, solid=True)      # solid: loose parts under 6 cm are dropped, for figures further than ~25 m
IN build(S), to choose:
    k = lod.level(S, (x, y, z))            -> 0 hero (closest camera pass < 3 m), 1 (< 8 m), 2 (< 22 m), 3 (further)      lod.level(S, array) -> array
    a = S.asset("publish/ARMY.blend", f"SOL1_L{k}"); S.inst(a, (x, y, z), rot)
AUTOMATIC: film.py runs fit() on every single (not instanced) mesh > 40 k faces: vertices closer than one pixel at the closest pass of the film are merged. obj["nolod"] = 1 keeps an object untouched."""
import bpy, os, sys, time, hashlib, math
import numpy as np
from mathutils import Vector
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from shot import weld_map
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
def level(S, pts, r=.6, table=(3., 8., 22.)):
    d, _ = S.lod(pts, r); k = np.searchsorted(np.array(table), d); return int(k) if np.ndim(pts) == 1 else k
def _objs(x):
    if isinstance(x, bpy.types.Collection): return list(x.all_objects)
    return [x] if isinstance(x, bpy.types.Object) else [o for y in x for o in _objs(y)]
def _weld_group():
    ng = bpy.data.node_groups.get("ASM_weld")
    if not ng:
        ng = bpy.data.node_groups.new("ASM_weld", 'GeometryNodeTree'); ng.interface.new_socket("Geometry", in_out='INPUT', socket_type='NodeSocketGeometry'); ng.interface.new_socket("Geometry", in_out='OUTPUT', socket_type='NodeSocketGeometry')
        i, m, o = ng.nodes.new("NodeGroupInput"), ng.nodes.new("GeometryNodeMergeByDistance"), ng.nodes.new("NodeGroupOutput"); m.inputs["Distance"].default_value = 1e-7; ng.links.new(i.outputs[0], m.inputs["Geometry"]); ng.links.new(m.outputs[0], o.inputs[0])
    return ng
def _co(me): a = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get("co", a); return a.reshape(-1, 3)
def _cluster(me, cell, groups=(), exact=False, octant=True):
    """New mesh: vertices in the same cell (size per vertex, powers of two) and facing the same octant are merged. None = nothing to win."""
    n = len(me.vertices); co = _co(me); lv = np.clip(np.floor(np.log2(np.maximum(cell, 1e-6) / 1e-6)), 0, 24); g = 1e-6 * 2 ** lv
    if exact: g = cell.astype(np.float64); lv = np.zeros(n)
    nr = np.empty(n * 3, np.float32); me.vertex_normals.foreach_get("vector", nr); side = (nr.reshape(-1, 3) > 0).astype(np.int64) @ np.array([1, 2, 4]) * int(octant)
    inv, cnt, mean = weld_map(co, g, side + 8 * lv.astype(np.int64))
    if len(cnt) > .8 * n: return None
    pos = mean[inv]; far = np.abs(pos - co).max(1) > g * 1.001; pos[far] = co[far]
    if not exact:           # which faces would really disappear? (sample) merged corners of flakes that stay flakes win nothing
        m = len(me.polygons); st = np.empty(m, np.int32); tt = np.empty(m, np.int32); vi = np.empty(len(me.loops), np.int32); me.polygons.foreach_get("loop_start", st); me.polygons.foreach_get("loop_total", tt); me.loops.foreach_get("vertex_index", vi)
        j = np.linspace(0, m - 1, 20000).astype(int); j = j[tt[j] <= 4]; iv = np.where(far, n + np.arange(n), inv); q = np.sort(iv[vi[st[j][:, None] + np.minimum(np.arange(4), tt[j][:, None] - 1)]], 1)
        if len(j) and ((np.diff(q, axis=1) != 0).sum(1) >= 2).mean() > .72: return None
    c2 = me.copy(); c2.vertices.foreach_set("co", pos.ravel()); tmp = bpy.data.objects.new("ASM_tmp", c2); bpy.context.scene.collection.objects.link(tmp)
    for vg in groups: tmp.vertex_groups.new(name=vg)
    tmp.modifiers.new("w", 'NODES').node_group = _weld_group(); dg = bpy.context.evaluated_depsgraph_get(); new = bpy.data.meshes.new_from_object(tmp.evaluated_get(dg), preserve_all_data_layers=True, depsgraph=dg)
    bpy.data.objects.remove(tmp); bpy.data.meshes.remove(c2); return new
# ---------------------------------------------------------------- automatic, whole film
def fit(S, objs, k=1.0, least=40000):
    """Merge what no frame of the film can show. k = cell size in 1080p pixels."""
    t0 = time.time(); users = {}; a = b = 0; rep = []; dg = bpy.context.evaluated_depsgraph_get()
    for o in objs:
        if o.type == 'MESH' and not o.hide_render and len(o.data.polygons) > least and not o.data.shape_keys: users.setdefault(o.data.name, []).append(o)
    for name, obs in users.items():
        me = bpy.data.meshes[name]; n = len(me.vertices); a += len(me.polygons); t1 = time.time()
        if any(o.get("nolod") for o in obs) or any(m.type in ('NODES', 'MESH_CACHE', 'MESH_SEQUENCE_CACHE', 'SUBSURF', 'DISPLACE', 'CLOTH') for o in obs for m in o.modifiers): b += len(me.polygons); continue
        co = _co(me); cell = np.full(n, 1e9, np.float32)
        pick = np.linspace(0, len(me.polygons) - 1, 400).astype(int); ar = np.array([me.polygons[int(j)].area for j in pick], np.float32); vi = [me.polygons[int(j)].vertices[0] for j in pick]; best = np.full(len(pick), 1e9)      # quick look: is most of it finer than a pixel anywhere?
        for o in obs: M = np.array(o.matrix_world, np.float32); sc = max(1e-9, abs(np.linalg.det(M[:3, :3].astype(float))) ** (1 / 3)); best = np.minimum(best, k / S.lod(co[vi] @ M[:3, :3].T + M[:3, 3], .1)[1] / sc)
        if (best > 1.2 * np.sqrt(ar)).mean() < .35: b += len(me.polygons); continue
        for o in obs:
            M = np.array(o.matrix_world, np.float32); sc = max(1e-9, abs(np.linalg.det(M[:3, :3].astype(float))) ** (1 / 3)); wc = co
            if any(m.type == 'ARMATURE' for m in o.modifiers):
                ev = o.evaluated_get(dg).data
                if len(ev.vertices) == n: wc = _co(ev)
            w = wc @ M[:3, :3].T + M[:3, 3]; lo = w.min(0); h = max(.06, float((w.max(0) - lo).max()) / 80); q = np.floor((w - lo) / h).astype(np.int64) @ np.array([1, 1000, 1000000]); key, inv = np.unique(q, return_inverse=True); ctr = np.stack([key % 1000, key // 1000 % 1000, key // 1000000], 1); _, px = S.lod(((ctr + .5) * h + lo).astype(np.float32), h * .87); cell = np.minimum(cell, (k / px)[inv] / sc)
        t2 = time.time(); new = _cluster(me, cell, [v.name for v in obs[0].vertex_groups])
        if time.time() - t1 > 3: print(f"LOD   slow: {name} {len(me.polygons)//1000}k faces, {len(key)} cells, look {t2-t1:.1f}s merge {time.time()-t2:.1f}s", flush=True)
        if new is None: b += len(me.polygons); continue
        new.name = name + "_fit"; rep.append((len(me.polygons), len(new.polygons), name)); b += len(new.polygons)
        for o in obs: o.data = new
        if not me.users: bpy.data.meshes.remove(me)
    if a: print(f"LOD {a/1e6:.1f} M -> {b/1e6:.1f} M faces in {time.time()-t0:.1f}s; " + ", ".join(f"{x[2]} {x[0]//1000}k>{x[1]//1000}k" for x in sorted(rep, reverse=True)[:6]), flush=True)
def _animated(ng, seen=None):
    seen = seen if seen is not None else set()
    if ng.name in seen: return False
    seen.add(ng.name); return bool(ng.animation_data and (ng.animation_data.action or ng.animation_data.drivers)) or any(n.type in ('SCENE_TIME', 'SIMULATION_INPUT') or (n.type == 'GROUP' and n.node_tree and _animated(n.node_tree, seen)) for n in ng.nodes)
STATIC = {'NODES', 'SUBSURF', 'BEVEL', 'SOLIDIFY', 'MIRROR', 'TRIANGULATE', 'WEIGHTED_NORMAL', 'DECIMATE', 'EDGE_SPLIT', 'WELD', 'ARRAY', 'DISPLACE', 'SMOOTH', 'CORRECTIVE_SMOOTH', 'NORMAL_EDIT'}
def _moves(x): return bool(x and x.animation_data and (x.animation_data.action or x.animation_data.drivers or len(x.animation_data.nla_tracks)))
def _root(o):
    """(highest ancestor, does anything between o and that ancestor move by itself?)"""
    mv = False
    while o.parent: mv = mv or _moves(o) or len(o.constraints) > 0; o = o.parent
    return o, mv
def _still(o):
    """Is the SHAPE of o constant over the film (it may travel as a whole)?"""
    if o.data.shape_keys or _moves(o.data) or (_moves(o) and any("modifiers" in f for f in [d.data_path for d in o.animation_data.drivers] + _paths(o))): return False
    for m in o.modifiers:
        if m.type in ('ARMATURE', 'HOOK', 'SHRINKWRAP', 'LATTICE', 'CURVE'):
            t = getattr(m, "object", None) or getattr(m, "target", None)
            if t is None: continue
            (r, a), (q, b) = _root(o), _root(t)
            if a or b or (r != q and (_moves(r) or _moves(q))) or _moves(t.data) or m.type in ('SHRINKWRAP', 'LATTICE', 'CURVE') and _moves(t): return False
            if t.type == 'ARMATURE' and (_moves(t) and any("pose" in p for p in _paths(t)) or any(len(pb.constraints) for pb in t.pose.bones)): return False
        elif m.type not in STATIC or (m.type == 'NODES' and m.node_group and _animated(m.node_group)): return False
    return True
def _paths(o):
    from shot import fcurves
    return [f.data_path for f in fcurves(o)] if _moves(o) else []
def _shifts(names):
    """really moving instances per object between this frame and the next"""
    import numpy as np; s = bpy.context.scene; f = s.frame_current; R = []
    for g in (f, f + 1):
        s.frame_set(g); d = {}
        for i in bpy.context.evaluated_depsgraph_get().object_instances:
            if i.is_instance and i.parent and i.parent.original.name in names: d.setdefault(i.parent.original.name, []).append([c for r in i.matrix_world[:3] for c in r])
        R.append({k: np.array(v, 'f') for k, v in d.items()})
    s.frame_set(f); a, b = R; return {k: len(a[k]) if k not in b or a[k].shape != b[k].shape else int((np.abs(a[k] - b[k]).max(1) > 1e-6).sum()) for k in a}
def _per_instance(names):
    """True if a material on these objects asks for something that only an instance has (named instance attribute, Object Info): real meshes would lose it (B3 steam at f322: every card lost its own density)"""
    def walk(t, seen): return any(n.type == "OBJECT_INFO" and any(s.is_linked for s in n.outputs) or n.type == "ATTRIBUTE" and n.attribute_type == "INSTANCER" or n.type == "GROUP" and n.node_tree and n.node_tree.name not in seen and walk(n.node_tree, seen | {n.node_tree.name}) for n in t.nodes)
    return any(m and m.node_tree and walk(m.node_tree, set()) for k in names if (q := bpy.data.objects.get(k)) is not None and getattr(q.data, "materials", None) for m in q.data.materials)
def join_instances(objs, least=12, measure=False):
    """Bake what never changes its shape: posed armour (rig not animated) and rivets / braid / stitches scattered by geometry nodes become plain meshes.
    Cycles pays ~0.65 ms per MOVING instance and a full re-sync per re-deformed mesh and frame. Things with a clock or animation inside, and obj['nolod'], stay as they are."""
    t0 = time.time(); bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); cnt = {}; faces = {}
    own = {}
    for i in dg.object_instances:
        if i.is_instance and i.parent: own.setdefault(i.parent.original.name, set()).add(i.object.original.name)
        if i.is_instance and i.parent: k = i.parent.original.name; cnt[k] = cnt.get(k, 0) + 1; faces[k] = faces.get(k, 0) + (len(i.object.data.polygons) if i.object.type == 'MESH' else 0)
    ng = _gn("ASM_realize", lambda g, N, L, i, o: (lambda r: (L(i.outputs[0], r.inputs[0]), L(r.outputs[0], o.inputs[0])))(N("GeometryNodeRealizeInstances"))); bake = []; live = []
    for o in objs:
        if o.type != 'MESH' or o.hide_render or o.get("nolod") or not o.modifiers: continue
        c = cnt.get(o.name, 0); deform = any(m.type in ('ARMATURE', 'HOOK') for m in o.modifiers)
        r, mv = _root(o); travels = mv or _moves(r)               # instances that stand still in the world cost nothing: leave them
        if (deform and (travels or not c) or c >= least and travels) and _still(o) and faces.get(o.name, 0) < 2.5e6:
            if c and _per_instance(own.get(o.name, ())): print(f"JOIN leaves {o.name} ({c} instances): its material reads values of each instance", flush=True); continue
            bake.append((o, c))
        elif c >= least and (travels or measure and not _still(o)): live.append((o, c))
    for o, c in bake:
        if c: o.modifiers.new("ASM_real", 'NODES').node_group = ng
    if live and measure: k = _shifts({o.name for o, _ in live}); live = [(o, k.get(o.name, 0)) for o, _ in live if k.get(o.name, 0) >= least]
    if live: print(f"!! WARN {sum(c for _, c in live)} MOVING instances cost ~{sum(c for _, c in live)*.0004:.0f} s per frame: " + ", ".join(f"{o.name} {c} ({faces.get(o.name,0)/1e6:.1f} M faces)" for o, c in sorted(live, key=lambda x: -x[1])[:8]), flush=True)
    if not bake: return
    dg = bpy.context.evaluated_depsgraph_get(); dg.update(); new = [(o, bpy.data.meshes.new_from_object(o.evaluated_get(dg), preserve_all_data_layers=True, depsgraph=dg)) for o, _ in bake]
    for o, me in new: me.name = o.name + "_joined"; o.modifiers.clear(); o.data = me
    print("JOIN baked: " + ", ".join(f"{o.name} {c}" for o, c in bake), flush=True)
    print(f"JOIN {sum(cnt.values())} instances; baked {len(bake)} still objects (with {sum(c for _, c in bake)} instances, {sum(faces.get(o.name, 0) for o, _ in bake)/1e6:.1f} M faces), {time.time()-t0:.1f}s", flush=True)
# ---------------------------------------------------------------- for build scripts
def small_images(mats, px):
    """The materials use copies of their images no bigger than px (packed)."""
    seen = {}
    def walk(nt):
        for n in nt.nodes:
            if n.type == 'GROUP' and n.node_tree: walk(n.node_tree)
            im = getattr(n, "image", None)
            if n.type != 'TEX_IMAGE' or not im or max(im.size) <= px or max(im.size) == 0: continue
            if im.name not in seen: c = im.copy(); f = px / max(im.size); c.scale(max(1, round(im.size[0] * f)), max(1, round(im.size[1] * f))); c.name = f"{im.name}_{px}"; c.pack(); seen[im.name] = c
            n.image = seen[im.name]
    for m in mats:
        if m and m.node_tree: walk(m.node_tree)
def _gn(name, build):
    ng = bpy.data.node_groups.get(name)
    if ng: return ng
    ng = bpy.data.node_groups.new(name, 'GeometryNodeTree'); ng.interface.new_socket("Geometry", in_out='INPUT', socket_type='NodeSocketGeometry'); ng.interface.new_socket("Geometry", in_out='OUTPUT', socket_type='NodeSocketGeometry')
    build(ng, ng.nodes.new, ng.links.new, ng.nodes.new("NodeGroupInput"), ng.nodes.new("NodeGroupOutput")); return ng
def _bake(ob, ng):
    """Run one node group on a plain mesh object and keep the result."""
    m = ob.modifiers.new("g", 'NODES'); m.node_group = ng; dg = bpy.context.evaluated_depsgraph_get(); new = bpy.data.meshes.new_from_object(ob.evaluated_get(dg), preserve_all_data_layers=True, depsgraph=dg)
    old = ob.data; ob.modifiers.clear(); ob.data = new; bpy.data.meshes.remove(old); return new
def realize(src, name):
    """Everything visible in src (evaluated: armature, cloth, modifiers, all instances) as ONE mesh object in world space. Hair curves are left out."""
    s = bpy.context.scene; c = bpy.data.collections.new("ASM_src"); s.collection.children.link(c)
    for o in _objs(src):
        if not o.hide_render and o.type in ('MESH', 'CURVE', 'SURFACE', 'FONT', 'EMPTY'): c.objects.link(o)
    def b(ng, N, L, i, o):
        ci = N("GeometryNodeCollectionInfo"); ci.transform_space = 'RELATIVE'; ci.inputs["Collection"].default_value = c; r = N("GeometryNodeRealizeInstances"); st = N("GeometryNodeStoreNamedAttribute"); st.data_type = 'INT'; st.domain = 'POINT'; st.inputs["Name"].default_value = "isl"
        isl = N("GeometryNodeInputMeshIsland"); L(ci.outputs[0], r.inputs[0]); L(r.outputs[0], st.inputs["Geometry"]); L(isl.outputs["Island Index"], st.inputs["Value"]); L(st.outputs[0], o.inputs[0])
    ob = bpy.data.objects.new(name, bpy.data.meshes.new(name)); s.collection.objects.link(ob); g = _gn("ASM_realize_" + name, b); _bake(ob, g); bpy.data.node_groups.remove(g); bpy.data.collections.remove(c); return ob
def drop_small(ob, size):
    """Delete loose pieces whose bounding box diagonal is under size metres."""
    me = ob.data; isl = np.empty(len(me.vertices), np.int32); me.attributes["isl"].data.foreach_get("value", isl); co = _co(me); k = isl.max() + 1; lo = np.full((k, 3), 1e9, np.float32); hi = -lo; np.minimum.at(lo, isl, co); np.maximum.at(hi, isl, co)
    kill = me.attributes.new("kill", 'BOOLEAN', 'POINT'); kill.data.foreach_set("value", (np.linalg.norm(hi - lo, axis=1) < size)[isl])
    def b(ng, N, L, i, o):
        d = N("GeometryNodeDeleteGeometry"); a = N("GeometryNodeInputNamedAttribute"); a.data_type = 'BOOLEAN'; a.inputs["Name"].default_value = "kill"; L(i.outputs[0], d.inputs["Geometry"]); L(a.outputs["Attribute"], d.inputs["Selection"]); L(d.outputs[0], o.inputs[0])
    return _bake(ob, _gn("ASM_kill", b))
def hide_inside(ob):
    """Delete faces that no ray from outside reaches (26 directions): body under armour, inner layers."""
    def b(ng, N, L, i, o):
        pos = N("GeometryNodeInputPosition"); last = None
        for k, d in enumerate([Vector(d).normalized() for d in ((x, y, z) for x in (-1, 0, 1) for y in (-1, 0, 1) for z in (-1, 0, 1)) if any(d)]):
            r = N("GeometryNodeRaycast"); off = N("ShaderNodeVectorMath"); off.operation = 'ADD'; off.inputs[1].default_value = d * .003; L(pos.outputs[0], off.inputs[0]); L(i.outputs[0], r.inputs["Target Geometry"]); L(off.outputs[0], r.inputs["Source Position"]); r.inputs["Ray Direction"].default_value = d; r.inputs["Ray Length"].default_value = 3
            h = r.outputs["Is Hit"]
            if last: a = N("FunctionNodeBooleanMath"); a.operation = 'AND'; L(last, a.inputs[0]); L(h, a.inputs[1]); h = a.outputs[0]
            last = h
        x = N("GeometryNodeDeleteGeometry"); x.domain = 'FACE'; L(i.outputs[0], x.inputs["Geometry"]); L(last, x.inputs["Selection"]); L(x.outputs[0], o.inputs[0])
    n = len(ob.data.polygons); _bake(ob, _gn("ASM_inside", b)); print(f"LOD   hidden inside: {n/1e3:.0f}k -> {len(ob.data.polygons)/1e3:.0f}k", flush=True)
def reduce(src, faces, name, px=None, solid=False, collection=None):
    """Join everything visible in src into ONE mesh object at the world origin with about `faces` faces, UVs and materials kept."""
    t0 = time.time(); bpy.context.view_layer.update(); ob = realize(src, name); me = ob.data; n0 = len(me.polygons)
    if not n0: raise RuntimeError(f"lod.reduce({name}): nothing to join")
    small = .06 if solid else .02 if faces <= 100000 else .003; me = drop_small(ob, small); far = faces <= 100000
    for a in ("isl", "kill"):
        if a in me.attributes: me.attributes.remove(me.attributes[a])
    def shrink(goal):                            # merge vertices in cells of one size until about goal faces are left
        for _ in range(4):
            me = ob.data; n = len(me.polygons)
            if n < goal * 1.4: return
            ar = np.empty(n, np.float32); me.polygons.foreach_get("area", ar); c = math.sqrt(2.2 * float(ar.sum()) / goal) * (1.25 ** _); new = _cluster(me, np.full(len(me.vertices), c), exact=True)
            if new: ob.data = new; bpy.data.meshes.remove(me)
    if far: shrink(faces * 12); hide_inside(ob)
    shrink(faces * 1.5); me = ob.data
    me.name = name
    n1 = len(me.polygons); tris = len(me.loops) - 2 * n1
    if tris > faces * 1.15:
        md = ob.modifiers.new("d", 'DECIMATE'); md.ratio = faces / tris; md.use_collapse_triangulate = False; dg = bpy.context.evaluated_depsgraph_get(); new = bpy.data.meshes.new_from_object(ob.evaluated_get(dg), preserve_all_data_layers=True, depsgraph=dg); ob.modifiers.clear(); ob.data = new; bpy.data.meshes.remove(me); me = new; me.name = name
    me.shade_smooth(); me.set_sharp_from_angle(angle=math.radians(48))
    for m in list(me.materials):
        if m and px: me.materials[me.materials.find(m.name)] = bpy.data.materials.get(f"{m.name}_{px}") or _mcopy(m, px)
    if px: small_images(me.materials, px)
    if collection:
        for c in list(ob.users_collection): c.objects.unlink(ob)
        collection.objects.link(ob)
    print(f"LOD reduce {name}: {n0/1e3:.0f}k -> {n1/1e3:.0f}k -> {len(me.polygons)/1e3:.0f}k faces, {len(me.materials)} materials, {time.time()-t0:.1f}s", flush=True); return ob
def _mcopy(m, px): c = m.copy(); c.name = f"{m.name}_{px}"; return c
