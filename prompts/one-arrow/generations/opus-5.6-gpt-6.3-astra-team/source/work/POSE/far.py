"""POSE: far versions. far.py -- part K NAME..  (one light, still mesh per man -> tmp/POSE_far_K.blend)      far.py -- merge  (-> publish/F_FAR.blend, collection F_FAR, objects FAR_<name> in dressing space)"""
import sys, time; sys.path.insert(0, 'core'); sys.path.insert(0, 'work/POSE'); from common import *; import numpy as np, compact as CP
a = args(); t0 = time.time(); s = reset(); FACES = 45000
import json, fighters as FT, samurai as SM, battle as BT
def near_frame(n):
    m = FT.men()[n]; q = (m['M'] @ SM.place_matrix(BT.P[m['pose']])).translation; q = Vector((q.x, q.y, 1.)); return next((r['n'] for r in json.load(open(P('core', 'cams', 'FILM.json')))['f'] if (Vector(r['loc']) - q).length < FT.NEAR), 385)
def strip(n): return n.rsplit('.', 1)[0] if n[-4:-3] == '.' and n[-3:].isdigit() else n
def dedupe():
    def sig(nt): return (len(nt.nodes), len(nt.links), hash(tuple(sorted(str([round(x, 4) for x in (v if hasattr(v, '__len__') and not isinstance(v, str) else [v] if isinstance(v, (int, float)) else [])]) + n.bl_idname for n in nt.nodes for q in n.inputs for v in [getattr(q, 'default_value', 0)]))))
    rep = {}; seen = {}
    for g in sorted(bpy.data.node_groups, key=lambda g: g.name): rep[g.name] = seen.setdefault((strip(g.name), sig(g)), g)
    for nt in [m.node_tree for m in bpy.data.materials if m.node_tree] + list(bpy.data.node_groups):
        for n in nt.nodes:
            if n.type == 'GROUP' and n.node_tree: n.node_tree = rep[n.node_tree.name]
    rep = {}; seen = {}
    for m in sorted(bpy.data.materials, key=lambda m: m.name): rep[m.name] = seen.setdefault((strip(m.name), sig(m.node_tree) if m.node_tree else 0), m)
    for me in bpy.data.meshes:
        for i, m in enumerate(me.materials):
            if m: me.materials[i] = rep[m.name]
    for o in bpy.data.objects:
        if o.type == 'MESH':
            for sl in o.material_slots:
                if sl.link == 'OBJECT' and sl.material: sl.material = rep[sl.material.name]
    bpy.data.orphans_purge(do_recursive=True)
if a[0] == "part":
    top = bpy.data.collections.new("F_FAR"); s.collection.children.link(top)
    for n in a[2:]:
        c = append_collection(f"publish/F_{n}.blend", f"F_{n}"); s.collection.children.unlink(c); top.children.link(c); c.name = "FAR_" + n; tot = 0; BT_ = sum(CP.tri(o.data) for o in c.objects if o.type == 'MESH' and '_body' in o.name and '_snow' not in o.name)
        for o in list(c.objects):
            if o.type != 'MESH': o.name = "FAR_" + o.name; continue
            if o.hide_render or "_fray" in o.name: bpy.data.objects.remove(o); continue
            K = o.data.shape_keys
            if K:                                  # cloth: shape of the moment, from here on only its bones move it
                k0 = min(range(len(K.key_blocks)), key=lambda i: abs(list(o.data["keys_ms"])[i] - 1000 * FT.clock(near_frame(n) - 12, n))) if "keys_ms" in o.data else 0; co = np.empty(len(o.data.vertices) * 3, np.float32); K.key_blocks[k0].data.foreach_get("co", co); o.shape_key_clear(); o.data.vertices.foreach_set("co", co); o.data.update()
            hid = [m for m in o.modifiers]; [setattr(m, "show_viewport", False) for m in hid]; bpy.context.view_layer.update(); t = CP.tri(o.data); CP.decimate(o, max(600, int(FACES * t / BT_)) if "_body" in o.name and not "_snow" in o.name else max(600, int(t * .10))); [setattr(m, "show_viewport", True) for m in hid]
            o["nolod"] = 1; o.name = "FAR_" + o.name; o.data.name = o.name; tot += CP.tri(o.data)
        print("FAR", n, tot // 1000, "k", len(c.objects), "objects %.0fs" % (time.time() - t0)); bpy.data.orphans_purge(do_recursive=True)
    bpy.ops.wm.save_as_mainfile(filepath=P("tmp", f"POSE_far_{a[1]}.blend"), relative_remap=True)
else:
    m = bpy.data.collections.new("F_FAR"); s.collection.children.link(m)
    for k in range(4):
        f = P("tmp", f"POSE_far_{k}.blend")
        with bpy.data.libraries.load(f, link=False) as (x, y): y.collections = [q for q in x.collections if q.startswith("FAR_")]
        for q in y.collections: m.children.link(q)
    print('LOADED %.0fs' % (time.time() - t0), flush=True); dedupe(); print('DEDUPED %.0fs' % (time.time() - t0), flush=True); publish("F_FAR"); print("FARALL", len(m.children), "men", sum(len(o.data.polygons) for o in m.all_objects if o.type == 'MESH') // 1000, "k faces", len(bpy.data.materials), "materials %.0fs" % (time.time() - t0))
