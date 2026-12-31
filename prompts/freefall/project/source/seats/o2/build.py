"""O2: puts every piece into the scene. One point cloud mesh for the whole table, one for the broken pieces; each has one geometry-nodes instancer that picks the part by number.
A handler writes position, rotation and size before every frame AND every shutter subframe, all from the cache, so any frame stands alone and the blur is true."""
import sys
from pathlib import Path
import numpy as np
H = Path(__file__).resolve().parent; ROOT = H.parents[1]
sys.path[:0] = [p for p in (str(H), str(ROOT / "common")) if p not in sys.path]
import freefall_common as fc
import motion
_obs = {}; CULL = True


def _tree(name, coll):
    import bpy
    g = bpy.data.node_groups.new(name, "GeometryNodeTree"); g.interface.new_socket("Geometry", in_out="INPUT", socket_type="NodeSocketGeometry"); g.interface.new_socket("Geometry", in_out="OUTPUT", socket_type="NodeSocketGeometry")
    n = g.nodes; l = g.links; gi, go = n.new("NodeGroupInput"), n.new("NodeGroupOutput"); m2p = n.new("GeometryNodeMeshToPoints"); ci = n.new("GeometryNodeCollectionInfo"); ci.inputs["Collection"].default_value = coll
    ci.inputs["Separate Children"].default_value = True; ci.inputs["Reset Children"].default_value = True; iop = n.new("GeometryNodeInstanceOnPoints"); iop.inputs["Pick Instance"].default_value = True

    def at(nm, ty): a = n.new("GeometryNodeInputNamedAttribute"); a.data_type = ty; a.inputs["Name"].default_value = nm; return a.outputs["Attribute"]
    l.new(gi.outputs[0], m2p.inputs["Mesh"]); l.new(m2p.outputs[0], iop.inputs["Points"]); l.new(ci.outputs[0], iop.inputs["Instance"]); l.new(at("part", "INT"), iop.inputs["Instance Index"]); l.new(at("rot", "QUATERNION"), iop.inputs["Rotation"]); l.new(at("size", "FLOAT"), iop.inputs["Scale"]); l.new(at("show", "BOOLEAN"), iop.inputs["Selection"]); l.new(iop.outputs[0], go.inputs[0]); return g


def _cloud(name, n, coll, part, home, extra=()):
    import bpy
    me = bpy.data.meshes.new(name); me.vertices.add(n); ob = bpy.data.objects.new(name, me); home.objects.link(ob)
    me.attributes.new("part", "INT", "POINT").data.foreach_set("value", part.astype(np.int32)); me.attributes.new("rot", "QUATERNION", "POINT"); me.attributes.new("size", "FLOAT", "POINT"); me.attributes.new("show", "BOOLEAN", "POINT")
    for e, v in extra: me.attributes.new(e, "FLOAT", "POINT").data.foreach_set("value", np.asarray(v, np.float32))
    m = ob.modifiers.new("instances", "NODES"); m.node_group = _tree(name, coll); return ob


def _library(name, path, names):    # a hidden collection whose children are in the order of `names`
    import bpy
    c = bpy.data.collections.new(name)
    for f in path if isinstance(path, (list, tuple)) else [path]:
        with bpy.data.libraries.load(str(f), link=False) as (a, b): b.objects = [x for x in names if x in a.objects]
    for i, x in enumerate(names):
        ob = bpy.data.objects.get(x)
        if ob is None: ob = bpy.data.objects.new(x, bpy.data.meshes.new(x)); print("[o2] missing part", x)
        ob.name = "%04d_%s" % (i, x); ob.location = (0, 0, 0); ob.rotation_euler = (0, 0, 0); ob.scale = (1, 1, 1)
        for o in list(ob.users_collection): o.objects.unlink(ob)
        c.objects.link(ob)
    return c


def _wood(m):                        # fresh splinters of the old boards: pale inside, black outside
    if m.get("done"): return
    m["done"] = 1; m.use_nodes = True; b = next(x for x in m.node_tree.nodes if x.type == "BSDF_PRINCIPLED"); b.inputs["Base Color"].default_value = (.20, .105, .045, 1); b.inputs["Roughness"].default_value = .75


def _materials():                    # A2's real materials for every slot
    import bpy
    p = str(ROOT / "seats/a2")
    if p not in sys.path: sys.path.append(p)
    try: import materials as am
    except Exception as e: print("[o2] no materials from A2 yet:", e); return
    done = {}
    for c in ("O2_PARTS", "O2_SHARD_PARTS"):
        for ob in (bpy.data.collections[c].objects if c in bpy.data.collections else ()):
            for sl in ob.material_slots:
                n = sl.material.name.split(".")[0] if sl.material else "crystal"
                if n == "Material": n = "brass"
                if n == "O2_wood": _wood(sl.material); continue
                if n not in done:
                    try: done[n] = am.get(n)
                    except Exception as e: done[n] = None; print("[o2] A2 has no material", n, e)
                if done[n]: sl.link = "DATA"; sl.material = done[n]


_cull = {}


def _cam():
    if "cam" not in _cull: z = np.load(ROOT / "seats/o1/camera.npz"); _cull["cam"] = {k: z[k] for k in ("frame", "pos", "rot", "lens")}
    z = _cull["cam"]; return z, lambda f: int(np.argmin(abs(z["frame"] - f)))


def _seen(p, rad, f, wide=1.6, high=2.2):
    """in the picture or near enough to it to matter for shadows and mirror images; and the size in pixels at 1920"""
    z, ix = _cam(); i = ix(f); c = (p - z["pos"][i]) @ z["rot"][i]; d = -c[:, 2]; h = 18. / float(z["lens"][i]); e = np.maximum(d, 1e-3) * h
    return ((d > -rad - .02) & (abs(c[:, 0]) < wide * e + rad + .15) & (abs(c[:, 1]) < high * .5625 * e + rad + .15)) | (np.linalg.norm(c, axis=1) < .6), 960 * 2 * np.minimum(rad, 1) / e * (d > .02)


def _never():                        # pieces that are never as big as a pixel and a half anywhere in the film: left out for good, so nothing can blink
    if "never" not in _cull:
        S = motion.shard_info(); hr = np.sort(motion.T["half"], 1)[:, 1]; hs = np.sort(S["half"], 1)[:, 1]; mr, ms = np.zeros(len(hr)), np.zeros(len(hs))
        for f in list(range(449, 640, 6)) + list(range(640, 721, 10)):
            t = float(fc.phys(f)); p, q, s = motion.state(t); on, px = _seen(p, hr, f, 1.05, 1.05); mr = np.maximum(mr, px * on * (s > 0)); p, q, s, _ = motion.shards(t); on, px = _seen(p, hs, f, 1.05, 1.05); ms = np.maximum(ms, px * on * (s > 0))
        _cull["never"] = {"rows": (mr < 1.5) & (motion.T["strand"] >= 0), "shards": ms < 1.5}
    return _cull["never"]


def write(frame, visible_at=None):
    """visible_at: the frame whose middle decides which pieces exist, so nothing grows or shrinks inside one shutter"""
    fm = round(frame) if visible_at is None else visible_at; t = float(fc.phys(frame)); vt = float(fc.phys(round(frame) if visible_at is None else visible_at))
    for key, fn in (("rows", motion.state), ("shards", motion.shards)):
        ob = _obs.get(key)
        if ob is None: continue
        r = fn(t, vt); me = ob.data; p, q, s = r[:3]; me.vertices.foreach_set("co", p.astype(np.float32).ravel()); me.attributes["rot"].data.foreach_set("value", q.astype(np.float32).ravel()); me.attributes["size"].data.foreach_set("value", s.astype(np.float32))
        show = s > 0                                   # what is hidden, far outside the picture or too small to see is not even handed to the renderer. Decided once per frame, the same for the whole shutter
        if CULL:
            hf = motion.T["half"] if key == "rows" else motion.shard_info()["half"]; pm = fn(float(fc.phys(fm)), vt)[0]; al = (motion.T["strand"] < 0) | (motion.T["lamp"] >= 0) if key == "rows" else False; show = show & (al | _seen(pm, hf.max(1), fm)[0]) if not 331 <= fm <= 480 else show        # brass and lamps always stay (light, mirror images); 331 to 480 all of it stays (its shadow lies on the boards)
            if fm >= 449 and motion.has_burst(): show = show & ~_never()[key][:len(show)]
        me.attributes["show"].data.foreach_set("value", show)
        if key == "rows": lv = motion.lamp_level(t); lam = motion.T["lamp"]; me.attributes["lamp_level"].data.foreach_set("value", np.where(lam >= 0, lv[np.maximum(lam, 0)], 0).astype(np.float32))
        me.update()


def _handler(scene, *a): write(scene.frame_current_final)


def build(scene, collection):
    import bpy
    T = motion.T; objs = [d["object"] for d in T["kinds"]]; parts = _library("O2_PARTS", ROOT / "seats/o3/parts.blend", objs); N = T["N"]; rng = np.random.default_rng(1)
    _obs["rows"] = _cloud("O2_rows", N, parts, T["kind"], collection, [("lamp_level", np.zeros(N)), ("seed", rng.random(N))])
    S = motion.shard_info()
    if S is not None: names = S["names"]; sh = _library("O2_SHARD_PARTS", [H / "shards.blend", ROOT / "seats/o3/shards.blend"], names); _obs["shards"] = _cloud("O2_shards", len(S["kind"]), sh, S["kind"], collection, [("lamp_level", np.zeros(len(S["kind"]))), ("seed", rng.random(len(S["kind"])))])
    _materials()
    for h in list(bpy.app.handlers.frame_change_pre):
        if getattr(h, "__name__", "") == "_handler" and getattr(h, "__module__", "") == __name__: bpy.app.handlers.frame_change_pre.remove(h)
    bpy.app.handlers.frame_change_pre.append(_handler); write(scene.frame_current_final); print("[o2]", N, "pieces,", 0 if S is None else len(S["kind"]), "shards"); return _obs
