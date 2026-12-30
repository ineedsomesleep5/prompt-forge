"""POSE: every armour part once in a lighter version (rivets, braid and stitches realised, faces reduced), so that a soldier is dressed in seconds.   lite.py -- PART SIDE q   -> publish/F_lite_<PART>_<SIDE>_<q>.blend     q: n = soldier, h = the two men of the crossing"""
import sys; sys.path.insert(0, 'core'); sys.path.insert(0, 'work/POSE')
from common import *; import numpy as np, time
import samurai as SM, compact as CP
part, w, q = args(); t0 = time.time(); s = reset(); s.render.use_simplify = False
c = append_collection("publish/" + part + ".blend", f"{part}_{w}"); EDGE = dict(n=.0082, h=.0040)[q]
ng = bpy.data.node_groups.new("POSE_real", 'GeometryNodeTree'); ng.interface.new_socket("Geometry", in_out='INPUT', socket_type='NodeSocketGeometry'); ng.interface.new_socket("Geometry", in_out='OUTPUT', socket_type='NodeSocketGeometry')
i, r, o_ = ng.nodes.new("NodeGroupInput"), ng.nodes.new("GeometryNodeRealizeInstances"), ng.nodes.new("NodeGroupOutput"); ng.links.new(i.outputs[0], r.inputs[0]); ng.links.new(r.outputs[0], o_.inputs[0])
todo = [o for o in c.all_objects if o.type == 'MESH' and '_hi.' not in o.name and not o.name.endswith('_hi') and not o.name.startswith("BODY_") and not o.data.shape_keys]
for o in [o for o in c.all_objects if o.type == 'MESH' and any(k in o.name for k in ('_mail', '_links', '_stitch.', '_hi.'))]: todo = [x for x in todo if x != o]; bpy.data.objects.remove(o)
if part == "HANDS": todo = [o for o in todo if o.modifiers]
for o in todo:
    if o.data.users > 1: o.data = o.data.copy()
    for m in o.modifiers:
        if m.type in ('ARMATURE', 'HOOK'): m.show_viewport = m.show_render = False
        elif m.type == 'SUBSURF': m.levels = m.render_levels = min(m.render_levels, 2)
        else: m.show_viewport = True
    if any(m.type == 'NODES' for m in o.modifiers): o.modifiers.new("real", 'NODES').node_group = ng
def labels(me):
    n = len(me.vertices); e = np.empty(len(me.edges) * 2, np.int64); me.edges.foreach_get('vertices', e); e = e.reshape(-1, 2); lab = np.arange(n)
    for _ in range(300):
        m = np.minimum(lab[e[:, 0]], lab[e[:, 1]]); l2 = lab.copy(); np.minimum.at(l2, e[:, 0], m); np.minimum.at(l2, e[:, 1], m); l2 = l2[l2]
        if (l2 == lab).all(): break
        lab = l2
    return np.bincount(lab, minlength=n)[lab]
def without(me, mask):
    import bmesh
    m2 = me.copy(); bm = bmesh.new(); bm.from_mesh(m2); bm.verts.ensure_lookup_table(); bmesh.ops.delete(bm, geom=[bm.verts[i] for i in np.nonzero(mask)[0]], context='VERTS'); bm.to_mesh(m2); bm.free(); return m2
SMALL = 110; KS = .22 if q == "n" else .55; DROP = ("LEGS_mail", "LEGS_thread", "SLEEVES_mail") if q == "n" else ("LEGS_thread",)
bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); tot = [0, 0]; rows = []
new = {o: bpy.data.meshes.new_from_object(o.evaluated_get(dg), preserve_all_data_layers=True, depsgraph=dg) for o in todo}
for o in todo:
    me = new[o]; n = len(me.polygons)
    for m in list(o.modifiers):
        if m.type not in ('ARMATURE', 'HOOK'): o.modifiers.remove(m)
        else: m.show_viewport = m.show_render = True
    mats = [sl.material for sl in o.material_slots]; nm = o.data.name; o.data = me; me.name = nm
    if len(me.materials) == 0:
        for m in mats: me.materials.append(m)
    if not n: continue
    t = CP.tri(me); hide = [(m, m.show_viewport) for m in o.modifiers]; sc = abs(o.matrix_world.determinant()) ** (2 / 3); e = EDGE * ((.36 if q == 'n' else .42) if part == "MASK" else .7 if part == "KABUTO" else 1.)
    for m, _ in hide: m.show_viewport = False
    names = [(m.name if m else "") for m in me.materials]; gone = [i for i, x in enumerate(names) if x.startswith(DROP)]; k = labels(me); fuzz = 66 if "waraji" in o.name else 0; mi = np.empty(n, np.int32); me.polygons.foreach_get("material_index", mi)
    dead = k <= fuzz
    if gone:
        for p in np.nonzero(np.isin(mi, gone))[0]: dead[list(me.polygons[int(p)].vertices)] = True
    small = (k <= SMALL) & ~dead
    bigm = without(me, small | dead); smam = without(me, ~small) if small.any() else None
    o.data = bigm; nb = len(bigm.polygons)
    if nb:
        ar = np.empty(nb, np.float32); bigm.polygons.foreach_get("area", ar); T = CP.tri(bigm); want = int(min(T, max(float(ar.sum()) * sc / (.5 * e * e), T * (.12 if q == "n" else .3), 1200))); CP.decimate(o, want)
    b = CP.tri(o.data)
    if smam:
        tmp = bpy.data.objects.new("tmp_small", smam); c.objects.link(tmp)
        for g in o.vertex_groups: tmp.vertex_groups.new(name=g.name)
        CP.decimate(tmp, int(CP.tri(smam) * KS)); b += CP.tri(tmp.data)
        if nb:
            import bmesh
            bm = bmesh.new(); bm.from_mesh(o.data); bm.from_mesh(tmp.data); bm.to_mesh(o.data); bm.free()
        else: o.data = tmp.data
        bpy.data.objects.remove(tmp)
    o.data.name = nm
    for m, v in hide: m.show_viewport = v
    tot[0] += t; tot[1] += min(b, t); rows.append((b, t, o.name))
bpy.data.orphans_purge(do_recursive=True); publish(f"F_lite_{part}_{w}_{q}")
print("LITE", part, w, q, "%dk -> %dk faces, %d objects, %.0fs" % (tot[0] / 1000, tot[1] / 1000, len(todo), time.time() - t0), [(x[2], x[1] // 1000, x[0] // 1000) for x in sorted(rows, reverse=True)[:5]])
