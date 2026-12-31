"""O3 test stills. blender -b --factory-startup --python look.py -- views=reveal,bowl,side,hero res=960x540 s=48 out=t1 house=1"""
import sys, os, math, json, time
from pathlib import Path
HERE = Path(__file__).resolve().parent; ROOT = HERE.parents[1]; sys.path[:0] = [str(ROOT / "common"), str(HERE), str(ROOT / "seats/a2")]
import numpy as np, bpy
from mathutils import Vector
import freefall_common as fc
opt = dict(a.split("=", 1) for a in sys.argv[sys.argv.index("--") + 1:])
S = bpy.context.scene
for o in list(bpy.data.objects): bpy.data.objects.remove(o)
W, H = (int(x) for x in opt.get("res", "960x540").split("x")); fc.setup_render(S, int(opt.get("s", 48)), (W, H), False)
Z0 = 12.0; ST = HERE / "stage"
if opt.get("house", "1") == "1":
    import importlib.util
    sp = importlib.util.spec_from_file_location("a1b", ROOT / "seats/a1/build.py"); m = importlib.util.module_from_spec(sp); sys.path.insert(0, str(ROOT / "seats/a1")); sys.modules["a1b"] = m; sp.loader.exec_module(m)
    c = bpy.data.collections.new("HOUSE"); S.collection.children.link(c); m.build(S, c)
if not S.world: S.world = bpy.data.worlds.new("w")


def instancer(coll, name, ob, pos, quat, scale, attrs=None):
    me = bpy.data.meshes.new("I_" + name); me.vertices.add(len(pos)); me.vertices.foreach_set("co", np.asarray(pos, np.float32).ravel())
    a = me.attributes.new("q", "QUATERNION", "POINT"); a.data.foreach_set("value", np.asarray(quat, np.float32).ravel())
    a = me.attributes.new("s", "FLOAT", "POINT"); a.data.foreach_set("value", np.asarray(scale, np.float32))
    for k, v in (attrs or {}).items(): a = me.attributes.new(k, "FLOAT", "POINT"); a.data.foreach_set("value", np.asarray(v, np.float32))
    o = bpy.data.objects.new("I_" + name, me); coll.objects.link(o)
    g = bpy.data.node_groups.new("I_" + name, "GeometryNodeTree"); g.interface.new_socket("Geometry", in_out="INPUT", socket_type="NodeSocketGeometry"); g.interface.new_socket("Geometry", in_out="OUTPUT", socket_type="NodeSocketGeometry")
    N = g.nodes.new; i, u, mp, ip, oi = N("NodeGroupInput"), N("NodeGroupOutput"), N("GeometryNodeMeshToPoints"), N("GeometryNodeInstanceOnPoints"), N("GeometryNodeObjectInfo")
    oi.inputs[0].default_value = ob; oi.inputs[1].default_value = True
    na = []
    for n, t in (("q", "QUATERNION"), ("s", "FLOAT")):
        x = N("GeometryNodeInputNamedAttribute"); x.data_type = t; x.inputs[0].default_value = n; na.append(next(q for q in x.outputs if q.enabled))
    L = g.links.new; L(i.outputs[0], mp.inputs[0]); L(mp.outputs[0], ip.inputs["Points"]); L(oi.outputs["Geometry"], ip.inputs["Instance"]); L(na[0], ip.inputs["Rotation"]); L(na[1], ip.inputs["Scale"]); L(ip.outputs[0], u.inputs[0])
    o.modifiers.new("I", "NODES").node_group = g
    return o


def load_parts():
    with bpy.data.libraries.load(str(ST / "parts.blend")) as (a, b): b.objects = [n for n in a.objects if n.startswith("O3_")]
    d = {}
    import materials as A2
    for o in b.objects:
        for sl in o.material_slots:
            sl.material = A2.get(sl.material.name.split(".")[0])
        d[o.name.split("O3_", 1)[1]] = o
    return d


T = np.load(ST / "pieces.npz"); KJ = json.load(open(ST / "kinds.json")); parts = load_parts()
C = bpy.data.collections.new("CHANDELIER"); S.collection.children.link(C)
lv = np.where(T["lamp"] >= 0, T["lamp_gain"][np.maximum(T["lamp"], 0)], 1.0); P = T["pos"] + [0, 0, Z0]
for k in KJ:
    m = T["kind"] == k["id"]
    if m.any(): instancer(C, k["name"], parts[k["name"]], P[m], T["quat"][m], T["scale"][m], dict(lamp_level=lv[m]))
g = next(k["id"] for k in KJ if k["name"] == "filament")
if opt.get("lamps", "1") == "1":
    for i in np.flatnonzero(T["kind"] == g):
        l = bpy.data.lights.new("lamp", "POINT"); l.energy = 9 * lv[i]; l.color = (1.0, .56, .21); l.shadow_soft_size = .012; o = bpy.data.objects.new("lamp", l); o.location = P[i]; C.objects.link(o)
HERO = json.load(open(ROOT / "layout/hero.json"))


def film_view(f):
    """O1's camera at a film frame, seen from the chandelier's own frame (the chandelier hangs still here)."""
    from mathutils import Matrix
    z = np.load(ROOT / "seats/o1/camera.npz"); i = int(np.argmin(abs(z["frame"] - f))); c = bpy.data.cameras.new(f"f{f}"); o = bpy.data.objects.new(c.name, c); S.collection.objects.link(o)
    m = np.eye(4); m[:3, :3] = z["rot"][i]; m[:3, 3] = z["pos"][i] + [0, 0, 12.0 - float(fc.fall_z(f))]; o.matrix_world = Matrix(m.tolist()); c.lens = float(z["lens"][i]); c.sensor_width = 36; c.clip_start = .004; c.clip_end = 100
    c.dof.use_dof = True; c.dof.focus_distance = float(z["focus"][i]); c.dof.aperture_fstop = max(float(z["fstop"][i]), float(opt.get("fmin", 0))); c.dof.aperture_blades = 11; return o


def view(n):
    if n[0] == "f" and n[1:].isdigit(): return film_view(int(n[1:]))
    c = bpy.data.cameras.new(n); o = bpy.data.objects.new(n, c); S.collection.objects.link(o); c.clip_start = .004; c.clip_end = 100
    z = lambda x, y, h: Vector((x, y, h + Z0))
    v = dict(reveal=((.05, -.35, -3.0), (0, 0, .5), 18, 0), reveal_side=((1.6, -3.4, -2.4), (0, 0, 1.6), 22, 0), side=((0, -9.0, 1.6), (0, 0, 2.2), 45, 0), bowl=((.25, -.15, .85), (.05, .10, .2), 22, 0),
             bowlup=((.30, -.30, .62), (0.1, .4, 1.6), 22, 0), hero=(HERO["cam_first"], HERO["hang"], 96, 11), upper=((.35, -.35, 3.4), (-.3, .5, 1.6), 20, 0), lamp=((-.2, -2.95, 1.62), (.1, -2.15, 1.42), 40, 5.6),
             chip=((.055, HERO['hang'][1] - .16, HERO['hang'][2] - .012), (HERO['hang'][0] + .010, HERO['hang'][1] - .006, HERO['hang'][2] - .024), 105, 11), cable=((-.005, -.338, 4.87), (0, 0, 4.80), 42, 4), shackle=((.05, -.36, 4.66), (0, 0, 4.64), 35, 8), under=((.5, -1.9, .35), (.35, -1.7, 1.35), 24, 0), ring=((.35, -2.9, 1.25), (0, -2.1, 1.25), 50, 8), top=((.55, -1.1, 5.0), (0, 0, 4.0), 35, 0), dive=((.38, -.28, 4.25), (.32, -.05, 0), 16, 0))[n]
    o.location = z(*v[0]); o.rotation_euler = (z(*v[1]) - z(*v[0])).to_track_quat("-Z", "Y").to_euler(); c.lens = v[2]
    if v[3]: c.dof.use_dof = True; c.dof.aperture_fstop = v[3]; c.dof.focus_distance = (z(*v[1]) - z(*v[0])).length; c.dof.aperture_blades = 11
    return o


out = HERE / "tests"; out.mkdir(exist_ok=True); tag = opt.get("out", "t")
for n in opt.get("views", "reveal").split(","):
    t = time.time(); S.camera = view(n); S.render.filepath = str(out / f"{tag}_{n}.exr"); bpy.ops.render.render(write_still=True)
    fc.save_look_png(out / f"{tag}_{n}.exr", out / f"{tag}_{n}.png", float(opt.get("exp", 1.0))); print("VIEW", n, round(time.time() - t, 1), "s", flush=True)
