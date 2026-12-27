r"""KNIGHT piece. Owner: knight.   import sys; sys.path[:0] = [r"{{FOLDER}}\shared", r"{{FOLDER}}\shared\pieces"]; import knight
    me = knight.mesh(side, lod)          the mesh (cached), army slots 0 stone, 1 inlay, 2 inside, 3 carved head (stone + normal map), 4 pupil
    ob = knight.build(side, lod, name)   object linked to the scene. Piece units: height .72, base radius .19, looks along +Y
lod 0 about 215k faces, 1 about 20k, 2 about 1.4k. Base sculpt: Poly Haven "Horse Head" by Tina (CC0)."""
import bpy, os, sys, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.dirname(HERE)) if os.path.dirname(HERE) not in sys.path else None
import army
_D = None
def data():
    global _D
    if _D is None: _D = dict(np.load(os.path.join(HERE, "knight_data.npz")))
    return _D
def head_material(side, lod=0, coords="object"):
    """the army stone with the carved strands of the mane and the skin folds as a normal map"""
    base = army.stone(side, lod, coords)
    if lod >= 2: return base
    name = "KN_head_%s_%d%s" % (side, lod, "_rest" if coords == "rest" else ""); m = bpy.data.materials.get(name)
    if m: return m
    m = base.copy(); m.name = name; t = m.node_tree; im = bpy.data.images.get("knight_nor.jpg") or bpy.data.images.load(os.path.join(HERE, "knight_nor.jpg")); im.colorspace_settings.name = "Non-Color"
    if not im.packed_file: im.pack()
    ti = t.nodes.new("ShaderNodeTexImage"); ti.image = im; uv = t.nodes.new("ShaderNodeUVMap"); uv.uv_map = "UVMap"; nm = t.nodes.new("ShaderNodeNormalMap"); nm.uv_map = "UVMap"; nm.inputs["Strength"].default_value = 1.15
    t.links.new(uv.outputs[0], ti.inputs[0]); t.links.new(ti.outputs[0], nm.inputs["Color"])
    for n in t.nodes:
        if n.type == "BUMP" and not n.inputs["Normal"].is_linked: t.links.new(nm.outputs[0], n.inputs["Normal"])
    m.cycles.emission_sampling = "NONE"; return m
def pupil():
    m = bpy.data.materials.get("KN_pupil")
    if m: return m
    m = bpy.data.materials.new("KN_pupil"); m.use_nodes = True; b = m.node_tree.nodes["Principled BSDF"]; b.inputs["Base Color"].default_value = (.006, .005, .005, 1); b.inputs["Roughness"].default_value = .04; b.inputs["IOR"].default_value = 1.6; m.cycles.emission_sampling = "NONE"; return m
def profile():
    R = army.RADIUS["knight"]; p = army.base(R, .118, .150); army.collar(p, .108, .132); p.line(0., p.end[1]); return p
def mesh(side="w", lod=0):
    name = "KNIGHT_%s_%d" % (side, lod); me = bpy.data.meshes.get(name)
    if me: return me
    D = data(); foot = army.lathe(profile(), side, lod, "kn_foot", seed=5); nv = len(foot.vertices); nl = len(foot.loops); np_ = len(foot.polygons)
    def get(c, a, n, ty): x = np.empty(len(c)*n, ty); c.foreach_get(a, x); return x
    V = np.concatenate([get(foot.vertices, "co", 3, np.float32).reshape(-1, 3), D["v%d" % lod]]); lv = np.concatenate([get(foot.loops, "vertex_index", 1, np.int32), D["l%d" % lod]+nv]); tot = np.concatenate([get(foot.polygons, "loop_total", 1, np.int32), D["t%d" % lod]])
    mh = D["m%d" % lod]; mi = np.concatenate([get(foot.polygons, "material_index", 1, np.int32), np.where(mh == 1, 3 if lod < 2 else 0, 0).astype(np.int32)]); uvs = [np.zeros((nl, 2), np.float32), D["u%d" % lod]]
    if lod < 2: lv = np.concatenate([lv, D["ef"].ravel()+len(V)]); V = np.concatenate([V, D["ev"]]); tot = np.concatenate([tot, np.full(len(D["ef"]), 4, np.int32)]); mi = np.concatenate([mi, np.array([0, 1, 4], np.int32)[D["em"]]]); uvs.append(np.zeros((D["ef"].size, 2), np.float32))
    me = bpy.data.meshes.new(name); me.vertices.add(len(V)); me.vertices.foreach_set("co", V.ravel()); me.loops.add(len(lv)); me.loops.foreach_set("vertex_index", lv); me.polygons.add(len(tot)); me.polygons.foreach_set("loop_start", np.concatenate([[0], np.cumsum(tot)[:-1]]).astype(np.int32))
    for m in army.slots(side, lod): me.materials.append(m)
    if lod < 2: me.materials.append(head_material(side, lod)); me.materials.append(pupil())
    me.polygons.foreach_set("material_index", mi); u = me.uv_layers.new(name="UVMap"); u.data.foreach_set("uv", np.concatenate(uvs).ravel())
    me.update(calc_edges=True); me.shade_smooth(); me.set_sharp_from_angle(angle=.6 if lod else .85)
    # the head stays smooth: only the turned foot keeps sharp edges
    if lod == 0:
        ev = np.empty(len(me.edges)*2, np.int32); me.edges.foreach_get("vertices", ev); at = me.attributes.get("sharp_edge")
        if at: sh = np.empty(len(me.edges), bool); at.data.foreach_get("value", sh); sh &= ev.reshape(-1, 2).max(1) < nv; at.data.foreach_set("value", sh)
    bpy.data.meshes.remove(foot); return me
def build(side="w", lod=0, name=None, col=None):
    o = bpy.data.objects.new(name or "KNIGHT_%s" % side, mesh(side, lod)); (col or bpy.context.scene.collection).objects.link(o); return o
