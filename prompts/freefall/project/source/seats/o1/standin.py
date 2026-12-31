"""Rough stand-ins (seat O1) so the whole film can always be judged. Replaced by the real seats as they arrive."""
import sys, math
from pathlib import Path
import bpy
import numpy as np
HERE = Path(__file__).resolve().parent; ROOT = HERE.parents[1]
sys.path[:0] = [str(ROOT / "common"), str(HERE)]
import freefall_common as fc


def mat(name, rgb=(.5, .5, .5), rough=.5, metal=0.0, glow=None, glass=False):
    m = bpy.data.materials.get("o1_" + name)
    if m: return m
    m = bpy.data.materials.new("o1_" + name); m.use_nodes = True; t = m.node_tree; t.nodes.clear(); o = t.nodes.new("ShaderNodeOutputMaterial")
    if glow is not None:
        b = t.nodes.new("ShaderNodeEmission"); b.inputs[0].default_value = (*rgb, 1); b.inputs[1].default_value = glow
    else:
        b = t.nodes.new("ShaderNodeBsdfPrincipled"); b.inputs["Base Color"].default_value = (*rgb, 1); b.inputs["Roughness"].default_value = rough; b.inputs["Metallic"].default_value = metal
        if glass: b.inputs["Transmission Weight"].default_value = 1.0; b.inputs["IOR"].default_value = 1.55
    t.links.new(b.outputs[0], o.inputs[0]); return m


def mesh(name, v, f, coll, m, smooth=False):
    me = bpy.data.meshes.new("o1_" + name); me.from_pydata([tuple(map(float, x)) for x in v], [], [tuple(map(int, x)) for x in f]); me.materials.append(m)
    if smooth: me.polygons.foreach_set("use_smooth", np.ones(len(me.polygons), bool))
    o = bpy.data.objects.new("o1_" + name, me); coll.objects.link(o); return o


def lathe(name, prof, coll, m, a0=0, a1=360, n=96, center=(0, 0), smooth=True):
    """profile (r, z) turned round the axis"""
    a = np.radians(np.linspace(a0, a1, n + 1)); p = np.array(prof, float); v = [(center[0] + r * math.cos(t), center[1] + r * math.sin(t), z) for t in a for r, z in p]; k = len(p)
    f = [(i * k + j, (i + 1) * k + j, (i + 1) * k + j + 1, i * k + j + 1) for i in range(n) for j in range(k - 1)]
    return mesh(name, v, f, coll, m, smooth)


def torus(name, R, z, r, coll, m): return lathe(name, [(R + r * math.cos(t), z + r * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 9)], coll, m)


def points(name, pos, scale, inst, coll, quat=None):
    """fast instancer: a mesh of points, attributes for size and turn"""
    me = bpy.data.meshes.new(name); me.vertices.add(len(pos)); me.vertices.foreach_set("co", np.asarray(pos, np.float32).ravel())
    a = me.attributes.new("size", "FLOAT", "POINT"); a.data.foreach_set("value", np.asarray(scale, np.float32))
    q = me.attributes.new("turn", "QUATERNION", "POINT"); q.data.foreach_set("value", np.asarray(quat if quat is not None else np.tile([1, 0, 0, 0], (len(pos), 1)), np.float32).ravel())
    o = bpy.data.objects.new(name, me); coll.objects.link(o)
    g = bpy.data.node_groups.new(name, "GeometryNodeTree"); g.interface.new_socket("Geometry", in_out="INPUT", socket_type="NodeSocketGeometry"); g.interface.new_socket("Geometry", in_out="OUTPUT", socket_type="NodeSocketGeometry")
    N = g.nodes.new; i, u, ip, oi, s, r = N("NodeGroupInput"), N("NodeGroupOutput"), N("GeometryNodeInstanceOnPoints"), N("GeometryNodeObjectInfo"), N("GeometryNodeInputNamedAttribute"), N("GeometryNodeInputNamedAttribute")
    mp = N("GeometryNodeMeshToPoints"); s.data_type = "FLOAT"; s.inputs[0].default_value = "size"; r.data_type = "QUATERNION"; r.inputs[0].default_value = "turn"; oi.inputs[0].default_value = inst; oi.inputs["As Instance"].default_value = True
    L = g.links.new; L(i.outputs[0], mp.inputs[0]); L(mp.outputs[0], ip.inputs["Points"]); L(oi.outputs["Geometry"], ip.inputs["Instance"]); L(s.outputs[0], ip.inputs["Scale"]); L(r.outputs[0], ip.inputs["Rotation"]); L(ip.outputs[0], u.inputs[0])
    o.modifiers.new("gn", "NODES").node_group = g; return o


# ------------------------------------------------------------------ the house
def house(scene, coll):
    gold, red, dark = mat("gold", (.55, .33, .10), .38, .9), mat("velvet", fc.lin("#5A0E10"), .8), mat("dark", fc.lin("#1E120B"), .8)
    boards = mat("boards", (.018, .013, .010), .28); glow = mat("wall_lamp", (1, .52, .20), glow=60); C = (0, 6)
    n = np.arange(-9, 9.01, .22); v, f = [], []
    for k, x in enumerate(n[:-1]):
        y1 = 5 - .03 * x * x; i = len(v); v += [(x + .004, -14, 0), (x + .216, -14, 0), (x + .216, y1, 0), (x + .004, y1, 0)]; f.append((i, i + 1, i + 2, i + 3))
    mesh("boards", v, f, coll, boards); mesh("under", [(-9, -14, -.02), (9, -14, -.02), (9, 5, -.02), (-9, 5, -.02)], [(0, 1, 2, 3)], coll, dark)
    mesh("seats", [(-14, 4, -1.2), (14, 4, -1.2), (14, 20, -1.2), (-14, 20, -1.2)], [(0, 1, 2, 3)], coll, red)
    rows, faces = [], []
    for r in range(12):
        y = 7.5 + r * .95
        for s in range(-10, 11):
            if math.hypot(s * .62, y - 6) > 11.5: continue
            i = len(rows); x = s * .62; rows += [(x - .25, y, -1.2), (x + .25, y, -1.2), (x + .25, y, -.3), (x - .25, y, -.3)]; faces.append((i, i + 1, i + 2, i + 3))
    mesh("chairs", rows, faces, coll, red)
    lamps = []
    for z in (1, 4, 7, 10, 13):
        lathe(f"parapet{z}", [(12.0, z - .35), (11.8, z - .2), (12.05, z + .1), (11.9, z + .6), (11.8, z + .85), (12.1, z + .95), (12.3, z + .9)], coll, gold, -42, 222, 128, C)
        lathe(f"slab{z}", [(12.0, z - .35), (15, z - .35)], coll, dark, -42, 222, 64, C); lathe(f"back{z}", [(14.6, z - .3), (14.6, z + 2.7)], coll, red, -42, 222, 64, C)
        for a in np.arange(-40, 221, 7.5):
            t = math.radians(a); lamps += [(12 * 0 + C[0] + 11.72 * math.cos(t), C[1] + 11.72 * math.sin(t), z + .45), (C[0] + 14.4 * math.cos(t + .06), C[1] + 14.4 * math.sin(t + .06), z + 1.7)]
    lathe("dome", [(15, 15.7), (13.5, 16.5), (13.4, 17), (11, 19.2), (7, 20.6), (3, 21), (.6, 21.05)], coll, mat("dome", (.35, .30, .24), .8), n=96, center=(0, 2)); lathe("rib", [(13.4, 16.6), (13.0, 16.9), (13.3, 17.2)], coll, gold, n=96, center=(0, 2))
    mesh("curtain", [(-14, -10, 0), (14, -10, 0), (14, -10, 15), (-14, -10, 15)], [(0, 1, 2, 3)], coll, red)
    b = ico("wall_lamp_ball", glow, coll, 1); points("o1_lamps", np.array(lamps), np.full(len(lamps), .055), b, coll)
    torus("ghost_stand", .012, .75, .012, coll, dark); g = ico("ghost", mat("ghost_glow", (1, .62, .32), glow=250), coll, 2); g.location = (3.6, -3.2, 1.5); g.scale = (.04,) * 3
    lathe("ghost_pole", [(.2, 0), (.2, .02), (.012, .03), (.012, 1.45)], coll, dark, center=(3.6, -3.2), n=16)
    w = scene.world or bpy.data.worlds.new("o1_world"); scene.world = w; w.use_nodes = True; bg = next((x for x in w.node_tree.nodes if x.type == "BACKGROUND"), None)
    if bg: bg.inputs[0].default_value = (.9, .55, .3, 1); bg.inputs[1].default_value = .012
    lights(scene, coll)


def lights(scene, coll):
    for k, a in enumerate((60, 90, 120)):
        l = bpy.data.lights.new(f"o1_warm{k}", "AREA"); l.energy = 900; l.size = 6; l.color = (1, .55, .25); o = bpy.data.objects.new(l.name, l); coll.objects.link(o); t = math.radians(a); o.location = (9 * math.cos(t), 5 + 9 * math.sin(t), 15); o.rotation_euler = (0, 0, 0)
    l = bpy.data.lights.new("o1_spot", "SPOT"); l.energy = 9000; l.color = (.86, .93, 1); l.spot_size = math.radians(26); l.spot_blend = .3; l.shadow_soft_size = .15; o = bpy.data.objects.new("o1_spot", l); coll.objects.link(o)
    from mathutils import Vector
    o.location = (-6, 16, 15); o.rotation_euler = (Vector((0, 0, 1.4)) - o.location).to_track_quat("-Z", "Y").to_euler()
    for f, e in ((1, 9000), (447, 9000), (520, 90000)): l.energy = e; l.keyframe_insert("energy", frame=f)


def ico(name, m, coll, sub=2, flat=False):
    import bmesh
    me = bpy.data.meshes.new("o1_" + name); b = bmesh.new(); bmesh.ops.create_icosphere(b, subdivisions=sub, radius=1); b.to_mesh(me); b.free(); me.materials.append(m)
    if not flat: me.polygons.foreach_set("use_smooth", np.ones(len(me.polygons), bool))
    o = bpy.data.objects.new("o1_" + name, me); coll.objects.link(o)
    if name != "ghost": o.location = (0, 0, -30)
    return o


# ------------------------------------------------------------------ the chandelier
def rows():
    """rough rows: position in the chandelier frame, size, kind (0 crystal, 1 lamp, 2 bead)"""
    r = np.random.default_rng(5); P, S, K = [], [], []
    def add(p, s, k): P.append(p); S.append(s); K.append(k)
    for R, z, n, h in ((2.1, 1.35, 24, .40), (1.5, 2.2, 16, .22), (.95, 3.0, 12, .16), (.5, 3.8, 8, .12)):
        for a in np.arange(n) * 2 * math.pi / n + math.pi / n: add((R * math.cos(a), R * math.sin(a), z + .16), .03, 1)
        m = int(R * 2 * math.pi / .075)
        for a in np.arange(m) * 2 * math.pi / m:
            if R == .95 and -90.1 + 1 < math.degrees(a) - 360 < -90 + 9.5: continue
            for d in np.arange(.06, h + .01, .055): add((R * math.cos(a), R * math.sin(a), z - d), .021 if d > h - .06 else .014, 0)
    for a in np.arange(64) * 2 * math.pi / 64 + .049:
        for u in np.linspace(0, 1, 60):
            R = .22 + 1.88 * u ** 1.5; z = 4.3 - 2.95 * u
            if abs((math.degrees(a) - 270 + 180) % 360 - 180) < 8 and 2.6 < z < 3.1: continue
            add((R * math.cos(a), R * math.sin(a), z), .013, 2)
    for a in np.arange(56) * 2 * math.pi / 56:
        for u in np.linspace(0, 1, 26): R = .15 + 1.05 * u ** .6; add((R * math.cos(a), R * math.sin(a), .25 + .85 * u ** 1.6), .017, 0)
    return np.array(P), np.array(S), np.array(K)


def motion(P, r, t):
    """a very rough fall, float and burst: world positions at physical time t"""
    tb = max(min(t, fc.T_HIT), 0); amp = .05 * min(max(t, 0) / .5, 1)
    q = P + amp * np.sin(P[:, [1, 2, 0]] * 7 + 3.0 * tb + r[:, :3] * 2)
    q = q + [0, 0, fc.HUNG_Z - fc.drop(tb)]
    tau = t - fc.T_HIT
    if tau > 0:
        d = P[:, :2] / np.maximum(np.hypot(P[:, 0], P[:, 1]), .05)[:, None]; start = P[:, 2] / 40.0; s = np.maximum(tau - start, 0)
        v = np.c_[d * (3 + 9 * r[:, 3:4] ** 2), (1 + 5 * r[:, 4] * np.clip(1.6 - P[:, 2] * .3, .2, 1.5))] + (r[:, :3] - .5) * 3
        z0 = P[:, 2] - 15.3 * np.minimum(tau, start)
        q = np.c_[P[:, :2] + v[:, :2] * (1 - np.exp(-1.2 * s))[:, None] / 1.2, np.maximum(z0, .02) + v[:, 2] * s - 4.9 * s * s]
        q[:, 2] = np.where(q[:, 2] < .02, .02, q[:, 2])
    return q


def chandelier(scene, coll, rowsonly=False):
    brass = mat("brass", (.45, .27, .09), .3, 1.0); cry = mat("crystal", (.95, .97, 1), .03, 0, glass=True); lamp = mat("flame", (1, .52, .20), glow=90)
    e = bpy.data.objects.new("o1_metal", None); coll.objects.link(e)
    for R, z, r in ((2.1, 1.35, .035), (1.5, 2.2, .028), (.95, 3.0, .022), (.5, 3.8, .018)):
        torus(f"ring{R}", R, z, r, coll, brass).parent = e
        for k in range(6):
            a = math.radians(30 + 60 * k); o = lathe(f"arm{R}{k}", [(.012, 0), (.012, 1)], coll, brass, n=8); o.parent = e; o.location = (0, 0, z + .25); from mathutils import Vector
            d = Vector((R * math.cos(a), R * math.sin(a), -.25)); o.rotation_euler = d.to_track_quat("Z", "Y").to_euler(); o.scale = (1, 1, d.length)
    lathe("stem", [(0, .25), (.045, .27), (.045, 1.2), (.07, 1.3), (.045, 1.4), (.045, 2.3), (.08, 2.45), (.045, 2.6), (.045, 3.1), (.07, 3.25), (.045, 3.4), (.045, 4.0), (.10, 4.1), (.045, 4.2), (.045, 4.5), (.03, 4.52)], coll, brass, n=32).parent = e
    torus("shackle", .05, 4.6, .012, coll, mat("steel", (.35, .33, .30), .4, 1)).parent = e
    lathe("cable", [(.012, 4.62), (.012, 4.85)], coll, mat("steel"), n=12).parent = e; b = ico("ball", cry, coll, 3, True); b.parent = e; b.location = (0, 0, .11); b.scale = (.11,) * 3
    P, S, K = rows(); R = np.random.default_rng(7).random((len(P), 5)); obs = []
    for k, (nm, m, sub) in enumerate((("crystal_i", cry, 1), ("flame_i", lamp, 1), ("bead_i", cry, 1))):
        i = K == k; obs.append((points("o1_" + nm + "s", P[i], S[i], ico(nm, m, coll, sub, True), coll), P[i], R[i]))
    up = lathe("cable_up", [(.012, 0), (.012, 9)], coll, mat("steel"), n=12); hero = ico("hero", cry, coll, 2, True); hero.scale = (.017, .010, .031)
    import camera as cam
    def upd(sc, dg=None):
        f = sc.frame_current_final; t = float(fc.phys(f)); e.location = (0, 0, float(fc.fall_z(f))); e.rotation_euler = (0, 0, 0)
        tau = max(t - fc.T_HIT, 0); e.rotation_euler = (min(tau * .5, 1.35), 0, 0)
        for o, p, r in obs: o.data.vertices.foreach_set("co", motion(p, r, t).astype(np.float32).ravel()); o.data.update()
        up.location = (0, 0, 16.85 + 14 * max(t, 0)); hero.location = cam.HERO + [0, 0, float(fc.fall_z(f))] if f < 560 else cam.END_HERO + np.array([0.5, 1.2, .0]) * (max(685 - f, 0) / 45) ** 2
        hero.rotation_euler = (0, 0, 0) if f < 560 else (math.radians(90), 0, .4 + max(685 - f, 0) * .1)
    upd(scene); bpy.app.handlers.frame_change_pre.append(upd)


# ------------------------------------------------------------------ O3's real table with O2's motion if it runs, else my rough one
def real_rows(scene, coll, shiny=False):
    import json, importlib.util
    d = {k: v for k, v in np.load(ROOT / "layout/pieces.npz").items()}; kinds = json.loads((ROOT / "layout/kinds.json").read_text()); kinds = kinds if isinstance(kinds, list) else kinds["kinds"]
    with bpy.data.libraries.load(str(ROOT / "seats/o3/parts.blend")) as (src, dst): dst.objects = [k["object"] for k in kinds if k["object"] in src.objects]
    get = None
    try:
        sys.path.insert(0, str(ROOT / "seats/a2")); import materials; get = materials.get
    except Exception as e: print("[standin] no A2 materials:", e)
    mine = dict(brass=lambda: mat("brass", (.45, .27, .09), .3, 1.0), lamp_glow=lambda: mat("flame", (1, .52, .20), glow=300), sleeve=lambda: mat("sleeve", (.7, .62, .45), .6), steel=lambda: mat("steel", (.35, .33, .30), .4, 1))
    def m(n):
        if get:
            try: return get(n)
            except Exception as e: print("[standin] material", n, repr(e))
        return mine.get(n, lambda: mat("crystal", (.95, .97, 1), .03, 0, glass=True))()
    state = None
    try:
        sp = importlib.util.spec_from_file_location("o2_motion", ROOT / "seats/o2/motion.py"); mo = importlib.util.module_from_spec(sp); sys.path.insert(0, str(ROOT / "seats/o2")); sp.loader.exec_module(mo)
        for t in (-.3, .5, 1.5, fc.T_HIT + .2): assert len(mo.state(t)[0]) == len(d["pos"])
        state = mo.state; print("[standin] rows move with O2's cache")
    except Exception as e: print("[standin] rows move with my rough motion:", repr(e)[:200])
    metal = np.array([k["material"] in ("brass", "steel") for k in kinds])[d["kind"]]; R = np.random.default_rng(7).random((len(metal), 5)); hero = int(d["hero"]); obs = []
    for k in kinds:
        i = np.flatnonzero(d["kind"] == k["id"]); o = bpy.data.objects.get(k["object"])
        if o is None or not len(i): continue
        coll.objects.link(o); o.location = (0, 0, -40); [setattr(s, "link", "OBJECT") for s in o.material_slots]
        for s, n in zip(o.material_slots, k["slots"]): s.material = m(n)
        obs.append((points("o1_row_" + k["name"], d["pos"][i], d["scale"][i], o, coll, d["quat"][i]), i))
    import camera as cam
    B = np.array([[1, 0, 0], [0, 1, 0], [0, 0, 1.0]])
    def rough(t):
        q = motion(d["pos"].astype(float), R, t); z = np.array([0, 0, fc.HUNG_Z - fc.drop(max(min(t, fc.T_HIT), 0))]); a = min(max(t - fc.T_HIT, 0) * .5, 1.35)
        c, s = math.cos(a), math.sin(a); q[metal] = d["pos"][metal] @ np.array([[1, 0, 0], [0, c, s], [0, -s, c]]) + z; return q, d["quat"], d["scale"]
    def upd(sc, dg=None):
        f = sc.frame_current_final; t = float(fc.phys(f)); p, q, s = (state(t)[:3] if state else rough(t))
        if not state and f > 560: p = p.copy(); q = q.copy(); p[hero] = cam.END_HERO + np.array([0.5, 1.2, .0]) * (max(685 - f, 0) / 45) ** 2; q[hero] = (.7071, .7071, 0, 0)
        for o, i in obs:
            me = o.data; me.vertices.foreach_set("co", np.asarray(p[i], np.float32).ravel()); me.attributes["turn"].data.foreach_set("value", np.asarray(q[i], np.float32).ravel()); me.attributes["size"].data.foreach_set("value", np.asarray(s[i], np.float32)); me.update()
    upd(scene); bpy.app.handlers.frame_change_pre.append(upd); return True
