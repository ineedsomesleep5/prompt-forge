"""O3: the steel cable that frays and snaps, its rust, and the cloth-covered power cable. build(scene, collection).
The chandelier's own pieces are placed by O2 from layout/pieces.npz + parts.blend. Everything here is closed form per (sub)frame."""
import sys, math, json
from pathlib import Path
import numpy as np
H = Path(__file__).resolve().parent; ROOT = H.parents[1]
sys.path[:0] = [p for p in (str(H), str(ROOT / "common")) if p not in sys.path]
import freefall_common as fc
import cable
_o = {}
DOME = 20.7                              # height of the hole in the dome


def _set(me, v): me.vertices.foreach_set("co", np.ascontiguousarray(v, np.float32).ravel()); me.update()


def _mesh(name, v, polys, smooth=True):
    import bpy
    me = bpy.data.meshes.new(name); n = sum(len(p) for p in polys); me.vertices.add(len(v)); me.vertices.foreach_set("co", np.ascontiguousarray(v, np.float32).ravel())
    li = np.concatenate([np.asarray(p).ravel() for p in polys]); tot = np.concatenate([np.full(len(p), np.asarray(p).shape[1]) for p in polys])
    me.loops.add(len(li)); me.loops.foreach_set("vertex_index", li.astype(np.int32)); me.polygons.add(len(tot))
    me.polygons.foreach_set("loop_start", np.r_[0, np.cumsum(tot)[:-1]].astype(np.int32)); me.polygons.foreach_set("use_smooth", np.full(len(tot), smooth)); me.update(calc_edges=True); me.validate()
    return me


def _obj(name, me, coll, mat):
    import bpy
    ob = bpy.data.objects.new(name, me); me.materials.append(mat); coll.objects.link(ob); return ob


# ------------------------------------------------------------------ materials
def _nodes(name):
    import bpy
    m = bpy.data.materials.new(name); m.use_nodes = True; t = m.node_tree; b = next(n for n in t.nodes if n.type == "BSDF_PRINCIPLED"); return m, t, b


def mat_cable():
    """Old rope: black grease in the valleys, worn grey steel on the crowns, rust in patches, bare bright steel where 'strain' is high."""
    m, t, b = _nodes("O3_cable"); N, L = t.nodes.new, t.links.new
    at = N("ShaderNodeAttribute"); at.attribute_name = "strain"; co = N("ShaderNodeAttribute"); co.attribute_name = "rest"

    def rng(src, a, c, d, e): x = N("ShaderNodeMapRange"); L(src, x.inputs[0]); x.inputs[1].default_value, x.inputs[2].default_value, x.inputs[3].default_value, x.inputs[4].default_value = a, c, d, e; return x.outputs[0]

    def mix(f, a, c):
        x = N("ShaderNodeMix"); x.data_type = "RGBA"; L(f, x.inputs[0])
        for i, v in ((6, a), (7, c)):
            if isinstance(v, tuple): x.inputs[i].default_value = (*v, 1)
            else: L(v, x.inputs[i])
        return x.outputs[2]

    def math(op, a, c): x = N("ShaderNodeMath"); x.operation = op; [L(v, x.inputs[i]) if not isinstance(v, (int, float)) else setattr(x.inputs[i], "default_value", v) for i, v in enumerate((a, c))]; return x.outputs[0]

    def noise(sc, d): x = N("ShaderNodeTexNoise"); x.inputs["Scale"].default_value = sc; x.inputs["Detail"].default_value = d; x.inputs["Roughness"].default_value = .65; L(co.outputs["Vector"], x.inputs["Vector"]); return x.outputs[0]
    n1, n2 = noise(95, 5), noise(2600, 3); xy = N("ShaderNodeVectorMath"); xy.operation = "MULTIPLY"; L(co.outputs["Vector"], xy.inputs[0]); xy.inputs[1].default_value = (1, 1, 0); ln = N("ShaderNodeVectorMath"); ln.operation = "LENGTH"; L(xy.outputs[0], ln.inputs[0])
    out = rng(ln.outputs["Value"], .0092, .0123, 0, 1); rust = rng(math("ADD", n1, math("MULTIPLY", n2, .22)), .56, .70, 0, 1)
    steel = mix(out, (.030, .026, .023), (.34, .325, .31)); rc = mix(rng(n2, .35, .65, 0, 1), (.055, .018, .006), (.23, .078, .022)); c = mix(at.outputs["Fac"], mix(rust, steel, rc), (.74, .75, .78)); L(c, b.inputs["Base Color"])
    bare = math("MAXIMUM", math("MULTIPLY", out, math("SUBTRACT", 1.0, rust)), at.outputs["Fac"]); L(rng(bare, 0, 1, .25, 1), b.inputs["Metallic"]); L(math("ADD", rng(bare, 0, 1, .50, .20), math("MULTIPLY", n2, .10)), b.inputs["Roughness"])
    bu = N("ShaderNodeBump"); bu.inputs["Strength"].default_value = .4; bu.inputs["Distance"].default_value = .00008; L(n2, bu.inputs["Height"]); L(bu.outputs[0], b.inputs["Normal"])
    b.inputs["Coat Weight"].default_value = .35; b.inputs["Coat Roughness"].default_value = .22; return m


def mat_rust():
    m, t, b = _nodes("O3_rust"); N, L = t.nodes.new, t.links.new
    g = N("ShaderNodeNewGeometry"); r = N("ShaderNodeValToRGB"); L(g.outputs["Random Per Island"], r.inputs[0]); e = r.color_ramp.elements
    e[0].color = (.10, .030, .008, 1); e[1].color = (.62, .24, .055, 1); b.inputs["Roughness"].default_value = .8; L(r.outputs[0], b.inputs["Base Color"])
    b.inputs["Subsurface Weight"].default_value = 0; return m


def mat_cloth():
    """Braided cotton sleeve, brown with an old gold thread, worn pale on the crowns. 'weave' = (cos, sin of the angle, metres along)."""
    m, t, b = _nodes("O3_cloth"); N, L = t.nodes.new, t.links.new; at = N("ShaderNodeAttribute"); at.attribute_name = "weave"; sp = N("ShaderNodeSeparateXYZ"); L(at.outputs["Vector"], sp.inputs[0])

    def math(op, a, c=0.0): x = N("ShaderNodeMath"); x.operation = op; [L(v, x.inputs[i]) if not isinstance(v, (int, float)) else setattr(x.inputs[i], "default_value", v) for i, v in enumerate((a, c))]; return x.outputs[0]
    an = math("MULTIPLY", math("ARCTAN2", sp.outputs[1], sp.outputs[0]), 8.0); z = math("MULTIPLY", sp.outputs[2], 1500.0); a, c = math("SINE", math("ADD", an, z)), math("SINE", math("SUBTRACT", an, z))
    h = math("MULTIPLY", math("ADD", math("MULTIPLY", a, c), 1.0), .5); g = math("GREATER_THAN", math("SINE", math("ADD", math("MULTIPLY", an, .25), math("MULTIPLY", z, .25))), .72)
    no = N("ShaderNodeTexNoise"); no.inputs["Scale"].default_value = 40; no.inputs["Detail"].default_value = 5; L(at.outputs["Vector"], no.inputs["Vector"])
    x1 = N("ShaderNodeMix"); x1.data_type = "RGBA"; L(g, x1.inputs[0]); x1.inputs[6].default_value = (.060, .026, .011, 1); x1.inputs[7].default_value = (.30, .17, .055, 1)
    x2 = N("ShaderNodeMix"); x2.data_type = "RGBA"; x2.blend_type = "MULTIPLY"; x2.inputs[0].default_value = 1; L(x1.outputs[2], x2.inputs[6]); r = N("ShaderNodeValToRGB"); L(math("MULTIPLY", h, math("ADD", no.outputs[0], .55)), r.inputs[0]); r.color_ramp.elements[0].color = (.22, .20, .18, 1); r.color_ramp.elements[1].color = (1.5, 1.4, 1.3, 1); L(r.outputs[0], x2.inputs[7])
    L(x2.outputs[2], b.inputs["Base Color"]); b.inputs["Roughness"].default_value = .82; b.inputs["Sheen Weight"].default_value = .4; b.inputs["Sheen Roughness"].default_value = .4
    bu = N("ShaderNodeBump"); bu.inputs["Strength"].default_value = .9; bu.inputs["Distance"].default_value = .0005; L(h, bu.inputs["Height"]); L(bu.outputs[0], b.inputs["Normal"]); return m


# ------------------------------------------------------------------ power cable: braided tube along O2's centre line
PC_R, PC_K = .0062, 20


def braid_tube(X, r=PC_R, k=PC_K, ends=(.35, .35)):
    T = np.gradient(X, axis=0); T /= np.maximum(np.linalg.norm(T, axis=1), 1e-9)[:, None]; u = np.cross(T[0], [.2, .9, .1]); u /= np.linalg.norm(u); U = np.empty_like(X)
    for i, t in enumerate(T): u = u - t * (u @ t); u = u / max(np.linalg.norm(u), 1e-9); U[i] = u
    W = np.cross(T, U); a = 2 * np.pi * np.arange(k) / k; rr = np.full(len(X), r); rr[0] *= ends[0]; rr[-1] *= ends[1]
    return (X[:, None] + rr[:, None, None] * (np.cos(a)[None, :, None] * U[:, None] + np.sin(a)[None, :, None] * W[:, None])).reshape(-1, 3)


def tube_faces(n, k, off=0):
    i = np.arange(n * k).reshape(n, k) + off; a, b = i[:-1], i[1:]; return np.stack([a, np.roll(a, -1, 1), np.roll(b, -1, 1), b], -1).reshape(-1, 4)


def rest_power(n=420):
    """Slack loop beside the steel cable, used until O2 gives motion.power_cable."""
    s = np.linspace(0, 1, n); z = 12 + 4.36 + (DOME - 16.36) * s; w = np.sin(np.pi * np.clip(s * 1.02, 0, 1)) ** .8
    return np.stack([.075 + .20 * w * np.sin(9 * s + .6), .11 + .28 * w * np.cos(7 * s), z], 1)


def power_points(t):
    try:
        import motion
        r = motion.power_cable(t)
    except Exception: r = None
    if r is None: r = rest_power()
    return [np.asarray(x, float) for x in r] if isinstance(r, (tuple, list)) else [np.asarray(r, float)]


# ------------------------------------------------------------------ per frame
def shackle_pose(t):
    """Where the shackle row is, relative to where it hung: (rotation 3x3, move of its rest point, rest point)."""
    c = _o["rest"]
    if t <= 0: return np.eye(3), c + [0, 0, fc.HUNG_Z], c
    try:
        import motion
        p, q, _ = motion.state(t)[:3]; i = _o["row"]; w, x, y, z = q[i]
        return np.array([[1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)], [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)], [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]]), p[i], c
    except Exception as ex:
        if not _o.get("warned"): print("[o3] no motion for the shackle yet, free fall used:", ex); _o["warned"] = 1
        return np.eye(3), c + [0, 0, fc.HUNG_Z - float(fc.drop(t))], c


def write(frame):
    t = float(fc.phys(frame)); on = frame < 200
    if on:
        V, S, sides = cable.mesh(t); lo = sides == 0; Rm, p, c = shackle_pose(t); V = V.copy()
        V[lo] = (V[lo] - c) @ Rm.T + p; V[~lo] += [0, 0, fc.HUNG_Z]
        up = min(4.0 * t + 1600 * t * t, 3.0) if t > 0 else 0.0
        V[~lo, ..., 2] -= max(4.0 * t + 1600 * t * t - 3.0, 0) if t > 0 else 0
        me = _o["cable"].data; _set(me, V); me.attributes["strain"].data.foreach_set("value", np.repeat(np.clip(S, 0, 1).ravel(), cable.SIDES).astype(np.float32))
        _set(_o["rust"].data, _o["R"].verts(t) + [0, 0, fc.HUNG_Z]); _o["top"].location = (0, 0, up)
    P = power_points(t); me = _o["power"].data; n = _o["pn"]
    if len(P) == 1:                                              # one length: both halves meet in the middle
        X = _res(P[0], 2 * n - 1); A, B = X[:n], X[n - 1:]; e = (1., 1.)
    else: A, B = _res(P[0], n), _res(P[1], n); e = (.35, .35)
    _set(me, np.concatenate([braid_tube(A, ends=(1., e[0])), braid_tube(B, ends=(e[1], 1.))]))


def _res(X, n):
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(X, axis=0), axis=1))]; q = np.linspace(0, s[-1], n); return np.stack([np.interp(q, s, X[:, i]) for i in range(3)], 1)


def _handler(scene, *a): write(scene.frame_current_final)


def build(scene, collection):
    import bpy
    T = np.load(ROOT / "layout/pieces.npz"); K = json.load(open(ROOT / "layout/kinds.json")); sid = next((k["id"] for k in K if k["name"] == "shackle"), None)
    _o["row"] = int(np.flatnonzero(T["kind"] == sid)[0]) if sid is not None else 0; _o["rest"] = T["pos"][_o["row"]].astype(float) if sid is not None else np.array([0, 0, 4.6])
    q, caps, m = cable.topology(); V, S, _ = cable.mesh(-1.0)
    me = _mesh("O3_cable", V.reshape(-1, 3), [q, caps]); me.attributes.new("strain", "FLOAT", "POINT"); a = me.attributes.new("rest", "FLOAT_VECTOR", "POINT"); a.data.foreach_set("vector", V.astype(np.float32).ravel()); _o["cable"] = _obj("O3_cable", me, collection, mat_cable())
    # plain rope from the modelled part to the dome
    import geo
    n = 900; z = np.linspace(cable.ZT - .002, DOME + .4 - fc.HUNG_Z, n); k = 48; an = 2 * np.pi * np.arange(k) / k; vs = np.empty((n, k, 3))
    for i, h in enumerate(z):
        d = (an - 2 * np.pi * h / cable.LAY + np.pi / 6) % (np.pi / 3) - np.pi / 6; r = cable.RC * np.cos(d) + np.sqrt(np.maximum(cable.RS ** 2 - (cable.RC * np.sin(d)) ** 2, 0)); vs[i] = np.stack([r * np.cos(an), r * np.sin(an), np.full(k, h + fc.HUNG_Z)], 1)
    me = _mesh("O3_cable_top", vs.reshape(-1, 3), [tube_faces(n, k)]); me.attributes.new("strain", "FLOAT", "POINT"); a = me.attributes.new("rest", "FLOAT_VECTOR", "POINT"); a.data.foreach_set("vector", vs.astype(np.float32).ravel()); me.materials.append(_o["cable"].data.materials[0])
    _o["top"] = bpy.data.objects.new("O3_cable_top", me); collection.objects.link(_o["top"])
    R = _o["R"] = cable.Rust(); tri = (R.tri[None] + 6 * np.arange(R.n)[:, None, None]).reshape(-1, 3); _o["rust"] = _obj("O3_rust", _mesh("O3_rust", R.verts(-9.) + [0, 0, 12], [tri], False), collection, mat_rust())
    _o["pn"] = 900; v = np.zeros((2 * 900 * PC_K, 3)); v[:, 2] = np.linspace(12, 20, len(v)); v[:, 0] = np.tile(np.linspace(0, .01, PC_K), 1800)
    _o["power"] = _obj("O3_power_cable", _mesh("O3_power_cable", v, [tube_faces(900, PC_K), tube_faces(900, PC_K, 900 * PC_K)]), collection, mat_cloth())
    an = 2 * np.pi * np.arange(PC_K) / PC_K; w = np.concatenate([np.stack([np.tile(np.cos(an), 900), np.tile(np.sin(an), 900), np.repeat(np.arange(900) * .0072 + o * 6.5, PC_K)], 1) for o in (0, 1)])
    a = _o["power"].data.attributes.new("weave", "FLOAT_VECTOR", "POINT"); a.data.foreach_set("vector", w.astype(np.float32).ravel())
    for n_ in ("O3_cable", "O3_rust", "O3_power_cable"): bpy.data.objects[n_].cycles.use_motion_blur = True
    hs = bpy.app.handlers.frame_change_pre
    for h in [h for h in hs if getattr(h, "__name__", "") == "_handler" and getattr(h, "__module__", "") == __name__]: hs.remove(h)
    hs.append(_handler); write(scene.frame_current_final); print("[o3] cable, rust and power cable ready"); return _o
