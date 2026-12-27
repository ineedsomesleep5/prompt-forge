r"""THE GATE: one chess square that opens like a window into the next world. Owner: director.

    import sys; sys.path.append(r"{{FOLDER}}\shared"); import gate
    X = crossing frame = FIRST frame of the new world: 151 pawn, 421 knight, 691 rook, 931 bishop, 1201 queen, 1501 king

OLD WORLD (the one whose square opens)
    root, window, rim = gate.add_gate(X, center, size, normal=(0,0,1), up=(0,1,0), rim="stone")
        center = middle of the square (world position) OR an object (your square slab: the gate sits on its top face and follows it).
        size = edge length in your units. normal = the side we look at. up = the edge that is up in the picture.
        rim = "stone", "gold", "ice", "glass", "ember", your own material, or None (then make your own rim: do, it is more beautiful).
        The window is hidden until X-30 (option open=frame). Your lid (trapdoor, ice tile, molten glass, shard) is YOUR animation: closed until X-30.
        Keyframe `root` as you like (tilt, spin, fall): the picture in the window stays exact, because it is stuck to the SCREEN, not to the square.
    m = gate.plate_material(X)            # the same picture for any other mesh (a hole of any shape, the back of a shard); hide that mesh until X-30 too
    m = gate.plate_material(X, glow=2)    # glow: the new land shines this many times brighter INTO your scene (rim, dust), the picture itself is unchanged
    gate.key_approach(cam, X, center, size, view_dir, up, blend=20)
        keys the camera from X-30 to X: straight through the middle of the square, never stopping. blend = frames before X-30 in which it takes over smoothly
        from the camera keys you already have. For cameras made in code:  pose = gate.approach(f, X, center, size, view_dir, up)  -> (location, quaternion).
        Size on screen: 25 % of the frame width at X-30, 54 % at X-15, the whole picture from X-5, then we fly through.
    Lens 24 mm / sensor 36 / fit AUTO from X-30 to X+15. clip_start must be < size*0.05. Nothing of yours may stand between the lens and the window after X-6
    (except the debris you want): from X-3 on the picture must be 100 % window.

NEW WORLD (the one we dive into)
    Its camera already flies forward in the 30 frames before X. No jump in speed at X. No roll from X-15 to X+5.
    gate.add_debris(cam, X, material, scale=1, n=70, kind="chunk"|"shard"|"drop")
        rim debris that flies past the lens from X-6 to X+8, parented to YOUR camera. It is in your plates, so it crosses the join without a seam.
        scale: 1 = the pieces pass about 0.4 to 1.6 units from the lens. Keep it nearer than everything else you have.
    PLATES: node ".../shared/r.mjs" <new world> --plates --res-pct 50 --spp 16      (30 frames, X-30 .. X-1, into plates\<new world>\p_####.exr + .png)
    Never show your own exit gate in your plates.

CAMERA HELPERS (for everybody; they keep every move smooth)
    pose = gate.path([(frame, location, look_at_point, lens, roll_degrees), ...])     # C1-smooth through all keys; pose(f) -> (location, quaternion, lens)
    gate.bake_camera(cam, pose, first, last)                                         # keys every frame, linear in between
    gate.mix(poseA, poseB, k)                                                        # blend two poses, k 0..1 is eased for you

gate.refresh() is called by run.py after loading: real plates if all 30 exist, else coloured test plates (white arrow = up), and it sets the brightness gain.
Test plates: blender -b --python shared/gate.py -- testplates        Self test: ... -- selftest
"""
import bpy, math, os, sys, random
from mathutils import Vector, Matrix, Quaternion, noise as mnoise

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))) if "__file__" in globals() else r"{{FOLDER}}"
N = 30                                                                       # plates per crossing
CROSS = {151: "pawn", 421: "knight", 691: "rook", 931: "bishop", 1201: "queen", 1501: "king"}
OLD = {151: "board", 421: "pawn", 691: "knight", 931: "rook", 1201: "bishop", 1501: "queen"}
HX, HY = .6, .75     # half width / half height of the picture in tan units (24 mm, 36 mm sensor on the tall side)

# ---------------------------------------------------------------- small node language
class E:
    """expression on node sockets: E + E, E * 2, ... works in shader and geometry trees"""
    def __init__(s, nt, sock): s.nt, s.s = nt, sock
    def _m(s, op, *a, clamp=False):
        n = s.nt.nodes.new("ShaderNodeMath"); n.operation = op; n.use_clamp = clamp
        for i, v in enumerate((s,)+a): put(s.nt, v, n.inputs[i])
        return E(s.nt, n.outputs[0])
    def __add__(s, o): return s._m("ADD", o)
    __radd__ = __add__
    def __sub__(s, o): return s._m("SUBTRACT", o)
    def __rsub__(s, o): return (s*-1)+o
    def __mul__(s, o): return s._m("MULTIPLY", o)
    __rmul__ = __mul__
    def __truediv__(s, o): return s._m("DIVIDE", o)
    def __pow__(s, o): return s._m("POWER", o)
    def __neg__(s): return s*-1
    def sin(s): return s._m("SINE")
    def cos(s): return s._m("COSINE")
    def tan(s): return s._m("TANGENT")
    def asin(s): return s._m("ARCSINE")
    def sqrt(s): return s._m("SQRT")
    def abs(s): return s._m("ABSOLUTE")
    def exp(s): return s._m("EXPONENT")
    def max(s, o): return s._m("MAXIMUM", o)
    def min(s, o): return s._m("MINIMUM", o)
    def clamp(s): return s._m("ADD", 0, clamp=True)
    def gt(s, o): return s._m("GREATER_THAN", o)
    def step(s, a, b, x=0., y=1., kind="SMOOTHSTEP"):
        n = s.nt.nodes.new("ShaderNodeMapRange"); n.interpolation_type = kind; put(s.nt, s, n.inputs[0])
        for i, v in enumerate((a, b, x, y)): put(s.nt, v, n.inputs[i+1])
        return E(s.nt, n.outputs[0])
def put(nt, v, sock):
    if isinstance(v, E): nt.links.new(v.s, sock)
    elif isinstance(v, bpy.types.NodeSocket): nt.links.new(v, sock)
    else: sock.default_value = v
def node(nt, kind, inputs=None, **props):
    n = nt.nodes.new(kind)
    for k, v in props.items(): setattr(n, k, v)
    for k, v in (inputs or {}).items(): put(nt, v, n.inputs[k])
    return n
def out(n, k=0): return E(n.id_data, n.outputs[k])
def xyz(nt, v):
    n = node(nt, "ShaderNodeSeparateXYZ", {0: v}); return [out(n, i) for i in range(3)]
def vec(nt, x, y, z=0.): return out(node(nt, "ShaderNodeCombineXYZ", {0: x, 1: y, 2: z}))
def vm(nt, op, *a, o=0):
    n = nt.nodes.new("ShaderNodeVectorMath"); n.operation = op
    for i, v in enumerate(a):
        if op == "SCALE" and i == 1: put(nt, v, n.inputs["Scale"])
        else: put(nt, v, n.inputs[i])
    return E(nt, n.outputs[o])
def keyed(nt, name, keys, interp="BEZIER"):
    """a Value node with keyframes [(frame, value), ...]"""
    n = nt.nodes.new("ShaderNodeValue"); n.name = n.label = name
    for f, v in keys: n.outputs[0].default_value = v; n.outputs[0].keyframe_insert("default_value", frame=f)
    set_interp(nt, interp, 'nodes["%s"]' % name); return E(nt, n.outputs[0])
def fcurves(idb):
    a = idb.animation_data and idb.animation_data.action
    if not a: return []
    if hasattr(a, "layers") and len(a.layers): return [c for l in a.layers for st in l.strips for b in st.channelbags for c in b.fcurves]
    return list(getattr(a, "fcurves", []))
def set_interp(idb, interp, path=""):
    for c in fcurves(idb):
        if path in c.data_path:
            for k in c.keyframe_points:
                k.interpolation = interp
                if interp == "BEZIER": k.handle_left_type = k.handle_right_type = "AUTO_CLAMPED"
            c.update()

# ---------------------------------------------------------------- camera
def _ease(x): x = min(1, max(0, x)); return x*x*(3-2*x)
def distance(f, X, size, last=.18, power=1.2):
    """lens to square, so that the square has its contract size at frame f"""
    return size*(last+(1/(2*HX*.25)-last)*(max(0, X-f)/30)**power)
def coverage(f, X): return 1/(2*HX*distance(f, X, 1))                         # edge of the square / frame width
def look_quat(d, up=(0, 0, 1), roll=0.):
    """camera rotation that looks along d with `up` up in the picture, roll in degrees"""
    z = -Vector(d).normalized(); x = Vector(up).cross(z)
    if x.length < 1e-5: x = Vector((0, 1, 0)).cross(z) if abs(z.y) < .9 else Vector((1, 0, 0)).cross(z)
    x.normalize(); y = z.cross(x); q = Matrix((x, y, z)).transposed().to_quaternion()
    return q @ Quaternion((0, 0, 1), math.radians(roll))
def approach(f, X, center, size, view_dir, up=(0, 0, 1)):
    d = Vector(view_dir).normalized(); return Vector(center)-d*distance(f, X, size), look_quat(d, up)
def mix(a, b, k):
    k = _ease(k); r = (a[0].lerp(b[0], k), a[1].slerp(b[1] if a[1].dot(b[1]) >= 0 else -b[1], k))
    return r+((a[2]*(1-k)+b[2]*k),) if len(a) > 2 and len(b) > 2 else r
def path(keys):
    """keys: (frame, location, look_at, lens=24, roll=0). Cubic Hermite with finite-difference slopes (no overshoot in time, C1 everywhere)."""
    K = [(float(k[0]), [*k[1], *k[2], k[3] if len(k) > 3 else 24., k[4] if len(k) > 4 else 0.]) for k in sorted(keys, key=lambda k: k[0])]; n = len(K); S = []
    for i in range(n):
        a, b = K[max(0, i-1)], K[min(n-1, i+1)]
        if i in (0, n-1) or n < 3: S.append([(y-x)/max(1e-6, b[0]-a[0]) for x, y in zip(a[1], b[1])])
        else:
            c = K[i]; h0, h1 = c[0]-a[0], b[0]-c[0]; S.append([((m-x)/h0*h1+(y-m)/h1*h0)/(h0+h1) for x, m, y in zip(a[1], c[1], b[1])])
    def pose(f):
        f = float(f)
        if f <= K[0][0]: v = [p+s*(f-K[0][0]) for p, s in zip(K[0][1], S[0])]
        elif f >= K[-1][0]: v = [p+s*(f-K[-1][0]) for p, s in zip(K[-1][1], S[-1])]
        else:
            i = max(k for k in range(n) if K[k][0] <= f); h = K[i+1][0]-K[i][0]; u = (f-K[i][0])/h
            v = [(2*u**3-3*u*u+1)*p+(u**3-2*u*u+u)*h*s+(3*u*u-2*u**3)*q+(u**3-u*u)*h*t for p, q, s, t in zip(K[i][1], K[i+1][1], S[i], S[i+1])]
        loc = Vector(v[:3]); return loc, look_quat(Vector(v[3:6])-loc, (0, 0, 1), v[7]), min(max(v[6], 8), 200)
    return pose
def _channels(idb, path):
    return {c.array_index: c for c in fcurves(idb) if c.data_path == path}
def cam_at(cam, f):
    """location, quaternion from the keys that are already on the camera (no scene evaluation, so it is fast)"""
    ev = lambda p, d: [(_channels(cam, p)[i].evaluate(f) if i in _channels(cam, p) else d[i]) for i in range(len(d))]
    loc = Vector(ev("location", cam.location)); m = cam.rotation_mode
    if m == "QUATERNION": q = Quaternion(ev("rotation_quaternion", cam.rotation_quaternion)).normalized()
    else:
        from mathutils import Euler; q = Euler(ev("rotation_euler", cam.rotation_euler), m).to_quaternion()
    return loc, q
def bake_camera(cam, pose, first, last):
    """keys every frame. pose(f) returns (location, quaternion) or (location, quaternion, lens)"""
    P = [(f, pose(f)) for f in range(int(first), int(last)+1)]; cam.rotation_mode = "QUATERNION"; prev = None; cam.data.sensor_width = 36; cam.data.sensor_fit = "AUTO"
    for f, p in P:
        q = p[1].copy()
        if prev and prev.dot(q) < 0: q.negate()
        prev = q; cam.location = p[0]; cam.rotation_quaternion = q; cam.keyframe_insert("location", frame=f); cam.keyframe_insert("rotation_quaternion", frame=f)
        if len(p) > 2: cam.data.lens = p[2]; cam.data.keyframe_insert("lens", frame=f)
    for idb in (cam, cam.data):
        for c in fcurves(idb):
            for k in c.keyframe_points:
                if first <= k.co.x <= last: k.interpolation = "LINEAR"
def key_approach(cam, X, center, size, view_dir, up=(0, 0, 1), blend=20):
    has = bool(fcurves(cam)); lo = X-30-(blend if has else 0); lens = (_channels(cam.data, "lens") or {0: None})[0]
    first = min([k.co.x for c in fcurves(cam) for k in c.keyframe_points] or [X-30]); old = {f: cam_at(cam, f) for f in range(int(min(first, lo)), X+1)} if has else {}
    L = {f: lens.evaluate(f) if lens else cam.data.lens for f in range(lo, X+1)}
    def pose(f):
        if has and f < lo: return old[f]
        a = approach(f, X, center, size, view_dir, up); k = 1 if not has or f >= X-30 else (f-lo)/max(1, blend); p = a if k >= 1 else mix(old[f], a, k)
        return (*p, 24. if k >= 1 else L[f]+(24-L[f])*_ease(k))
    bake_camera(cam, pose, int(min(first, lo)) if has else lo, X)

# ---------------------------------------------------------------- plates
def plate_path(X):
    w = CROSS[X]; base = os.path.join(ROOT, "plates")
    for d, kind in ((os.path.join(base, w), "real"), (os.path.join(base, "_test", w), "test")):
        if all(os.path.exists(os.path.join(d, "p_%04d.exr" % f)) for f in range(X-N, X)): return os.path.join(d, "p_%04d.exr" % (X-N)), kind
    return os.path.join(base, "_test", w, "p_%04d.exr" % (X-N)), "MISSING"
def _gain(X, kind):
    if kind != "real": return [(X, 1.)]
    try: import look; return [(f, look.plate_gain(OLD[X], CROSS[X], f)) for f in (X-30, X-20, X-10, X-1)]
    except Exception as e: print("GATE gain", e); return [(X, 1.)]
def plate_group(X):
    """node group: input Vector = picture position 0..1, output Color = the next world, brightness already matched"""
    name = "GATE_plate_%d" % X; g = bpy.data.node_groups.get(name)
    if g: return g
    g = bpy.data.node_groups.new(name, "ShaderNodeTree"); g["gate_X"] = X
    g.interface.new_socket("Vector", in_out="INPUT", socket_type="NodeSocketVector"); g.interface.new_socket("Color", in_out="OUTPUT", socket_type="NodeSocketColor")
    i = node(g, "NodeGroupInput"); t = node(g, "ShaderNodeTexImage", interpolation="Closest", extension="MIRROR"); t.name = "plate"
    im = bpy.data.images.new("GATE_img_%d" % X, 4, 4); im.source = "SEQUENCE"; im["gate_X"] = X; t.image = im
    u = t.image_user; u.frame_start = X-N; u.frame_duration = N; u.use_auto_refresh = True; u.use_cyclic = False
    for f, v in ((X-N-1, X-N), (X-N, X-N-1)): u.frame_offset = v; u.keyframe_insert("frame_offset", frame=f)     # hold the first plate before X-30
    set_interp(g, "CONSTANT")
    g.links.new(i.outputs[0], t.inputs[0]); k = node(g, "ShaderNodeValue"); k.name = "gain"; k.outputs[0].default_value = 1
    o = node(g, "NodeGroupOutput"); put(g, vm(g, "SCALE", t.outputs[0], out(k)), o.inputs[0])
    _point(g); return g
def _point(g):
    X = g["gate_X"]; p, kind = plate_path(X); im = g.nodes["plate"].image; im.source = "SEQUENCE"; im.filepath = p
    try: im.colorspace_settings.name = "Linear Rec.709"
    except TypeError as e: print("GATE colourspace", e)
    k = _gain(X, kind); so = g.nodes["gain"].outputs[0]
    for c in [c for c in fcurves(g) if '"gain"' in c.data_path]: [c.keyframe_points.remove(q) for q in reversed(c.keyframe_points)]
    so.default_value = k[-1][1]
    if len({round(v, 5) for _, v in k}) > 1:
        for f, v in k: so.default_value = v; so.keyframe_insert("default_value", frame=f)
    print("GATE plates for %d: %s (%s) gain %s" % (X, p, kind, ["%.3f" % v for _, v in k]), flush=True)
def refresh(world=None):
    """re-point every plate in the open .blend at the best files on disk (call after loading)"""
    n = 0
    for g in bpy.data.node_groups:
        if "gate_X" in g: _point(g); n += 1
    return n
def _mat(name):
    m = bpy.data.materials.new(name)
    if m.node_tree is None: m.use_nodes = True
    m.node_tree.nodes.clear(); return m, m.node_tree
def plate_material(X, glow=1.):
    m, nt = _mat("GATE_flat_%d" % X); m["gate_X"] = X; tc = node(nt, "ShaderNodeTexCoord"); g = nt.nodes.new("ShaderNodeGroup"); g.node_tree = plate_group(X); put(nt, tc.outputs["Window"], g.inputs[0])
    cam = E(nt, node(nt, "ShaderNodeLightPath").outputs["Is Camera Ray"])
    e = node(nt, "ShaderNodeEmission", {0: g.outputs[0], 1: glow+cam*(1-glow)}); o = node(nt, "ShaderNodeOutputMaterial"); nt.links.new(e.outputs[0], o.inputs[0])
    m.cycles.emission_sampling = "NONE"; return m

# ---------------------------------------------------------------- the square
def rim_material(kind="stone"):
    name = "GATE_rim_"+kind; m = bpy.data.materials.get(name)
    if m: return m
    P = {"stone": ((.62, .59, .54), 0, .38, 0), "gold": ((1., .62, .20), 1, .22, 0), "ice": ((.62, .86, 1.), 0, .10, 0), "glass": ((.25, .5, .45), 0, .04, 0), "ember": ((.02, .015, .013), 0, .18, 6.)}[kind]
    m, nt = _mat(name); p = out(node(nt, "ShaderNodeTexCoord"), 3); n1 = out(node(nt, "ShaderNodeTexNoise", {"Vector": p, "Scale": 6., "Detail": 8.}), 0); n2 = out(node(nt, "ShaderNodeTexNoise", {"Vector": p, "Scale": 40., "Detail": 4.}), 0)
    c = vm(nt, "SCALE", tuple(P[0]), .55+n1*.9); b = node(nt, "ShaderNodeBump", {"Height": n1+n2*.25, "Strength": .35, "Distance": .02})
    s = node(nt, "ShaderNodeBsdfPrincipled", {"Base Color": c, "Metallic": P[1], "Roughness": (P[2]+(n2-.5)*.25).max(.02), "Normal": b.outputs[0]})
    if P[3]: put(nt, (1., .22, .03, 1.), s.inputs["Emission Color"]); put(nt, n1.step(.56, .64)*P[3], s.inputs["Emission Strength"])
    o = node(nt, "ShaderNodeOutputMaterial"); nt.links.new(s.outputs[0], o.inputs[0]); return m
def _rim_mesh(name, s, w, d):
    """square frame with a bevelled moulding: (offset outward from the hole, height)"""
    P = [(0, -d), (0, -.12*w), (.10*w, 0.02*w), (.16*w, .10*w), (.30*w, .14*w), (.38*w, .30*w), (.86*w, .30*w), (.97*w, .22*w), (w, .08*w), (w, -d)]; vs, fs = [], []
    for o, z in P:
        h = s/2+o; vs += [(-h, -h, z), (h, -h, z), (h, h, z), (-h, h, z)]
    for i in range(len(P)-1):
        for j in range(4): a, b = i*4+j, i*4+(j+1) % 4; fs.append((a, b, b+4, a+4))
    me = bpy.data.meshes.new(name); me.from_pydata(vs, [], fs); me.update(); return me
def add_gate(X, center=(0, 0, 0), size=1., normal=(0, 0, 1), up=(0, 1, 0), rim="stone", rim_width=.07, rim_depth=.10, open=None, glow=1., cam=None, collection=None):
    """-> (root empty, window, rim or None). See the top of the file."""
    col = collection or bpy.context.scene.collection; root = bpy.data.objects.new("GATE_root_%d" % X, None); col.objects.link(root); root.empty_display_size = size*.5
    if isinstance(center, bpy.types.Object):
        ob = center; b = [Vector(c) for c in ob.bound_box]; hi = [max(c[i] for c in b) for i in range(3)]; lo = [min(c[i] for c in b) for i in range(3)]; size = min((hi[0]-lo[0])*abs(ob.scale.x), (hi[1]-lo[1])*abs(ob.scale.y))
        root.parent = ob; root.location = ((hi[0]+lo[0])/2, (hi[1]+lo[1])/2, hi[2]+.002*size/abs(ob.scale.z)); root.scale = [1/v for v in ob.scale]
    else:
        z = Vector(normal).normalized(); x = Vector(up).cross(z)
        if x.length < 1e-5: x = Vector((1, 0, 0)).cross(z)
        x.normalize(); root.rotation_mode = "QUATERNION"; root.rotation_quaternion = Matrix((x, z.cross(x), z)).transposed().to_quaternion(); root.location = center
    h = size/2; me = bpy.data.meshes.new("GATE_window_%d" % X); me.from_pydata([(-h, -h, 0), (h, -h, 0), (h, h, 0), (-h, h, 0)], [], [(0, 1, 2, 3)]); me.materials.append(plate_material(X, glow))
    win = bpy.data.objects.new("GATE_window_%d" % X, me); col.objects.link(win); win.parent = root; win.visible_shadow = False; win["gate_X"] = X; o0 = open or X-30
    for f, v in ((o0-1, True), (o0, False)): win.hide_render = win.hide_viewport = v; win.keyframe_insert("hide_render", frame=f); win.keyframe_insert("hide_viewport", frame=f)
    r = None
    if rim is not None:
        r = bpy.data.objects.new("GATE_rim_%d" % X, _rim_mesh("GATE_rim_%d" % X, size, rim_width*size, rim_depth*size)); col.objects.link(r); r.parent = root; r.data.materials.append(rim if isinstance(rim, bpy.types.Material) else rim_material(rim))
    if cam and cam.data.clip_start > size*.05: print("GATE WARNING: clip_start %.4f is too big for a square of %.3f" % (cam.data.clip_start, size))
    return root, win, r

# ---------------------------------------------------------------- debris past the lens (NEW world, in the plates too)
def _piece(kind, rnd):
    import bmesh
    b = bmesh.new()
    if kind == "drop": bmesh.ops.create_icosphere(b, subdivisions=3, radius=1)
    elif kind == "shard":                                                        # thin sharp triangle-ish plate
        n = rnd.choice((3, 4, 4, 5)); a = sorted(rnd.uniform(0, 2*math.pi) for _ in range(n)); p = [(math.cos(t)*rnd.uniform(.5, 1.5), math.sin(t)*rnd.uniform(.4, 1)) for t in a]
        for z in (-.07, .07):
            for q in p: b.verts.new((q[0]*(1-z), q[1]*(1-z), z))
        bmesh.ops.convex_hull(b, input=list(b.verts))
    else:                                                                       # broken stone: hull of random points, two levels of size
        for _ in range(16): v = Vector([rnd.gauss(0, 1) for _ in range(3)]).normalized()*rnd.uniform(.75, 1.05); b.verts.new((v.x*1.2, v.y*.85, v.z*.75))
        bmesh.ops.convex_hull(b, input=list(b.verts))
    bmesh.ops.delete(b, geom=[v for v in b.verts if not v.link_faces], context="VERTS"); b.verts.index_update(); vs = [v.co.copy() for v in b.verts]; fs = [tuple(v.index for v in f.verts) for f in b.faces]; b.free(); return vs, fs
def add_debris(cam, X, material, scale=1., n=70, kind="chunk", size=(.012, .07), seed=1, speed=.22, first=-6, last=8, collection=None):
    rnd = random.Random(seed*977+X); vs, fs, C, V, A, S, T = [], [], [], [], [], [], []
    for k in range(n):
        pv, pf = _piece(kind, rnd); r = size[0]*(size[1]/size[0])**(rnd.random()**2.2); tp = rnd.uniform(first+1, last-.5); an = rnd.uniform(0, 2*math.pi); w = rnd.uniform(.42, 1.5)+r; sp = speed*rnd.uniform(.75, 1.35)
        c = (math.cos(an)*w, math.sin(an)*w*1.15, 0); dr = rnd.uniform(.004, .02); v = (math.cos(an)*dr, math.sin(an)*dr, sp); ax = Vector([rnd.gauss(0, 1) for _ in range(3)]).normalized(); om = rnd.uniform(.05, .32); n0 = len(vs)
        for p in pv: vs.append(tuple(p*r)); C.append(c); V.append(v); A.append(tuple(ax)); S.append(om); T.append(tp)
        fs += [tuple(i+n0 for i in q) for q in pf]
    me = bpy.data.meshes.new("GATE_debris_%d" % X); me.from_pydata(vs, [], fs); me.materials.append(material); me.update()
    if kind == "drop": me.shade_smooth()
    for q, D in (("c", C), ("v", V), ("ax", A)): me.attributes.new(q, "FLOAT_VECTOR", "POINT").data.foreach_set("vector", [x for t in D for x in t])
    for q, D in (("om", S), ("tp", T)): me.attributes.new(q, "FLOAT", "POINT").data.foreach_set("value", D)
    o = bpy.data.objects.new("GATE_debris_%d" % X, me); (collection or bpy.context.scene.collection).objects.link(o); g = bpy.data.node_groups.new("GATE_debris_%d" % X, "GeometryNodeTree"); g.is_modifier = True
    for io in ("INPUT", "OUTPUT"): g.interface.new_socket("Geometry", in_out=io, socket_type="NodeSocketGeometry")
    gi, go = node(g, "NodeGroupInput"), node(g, "NodeGroupOutput"); at = lambda q, t: out(node(g, "GeometryNodeInputNamedAttribute", {"Name": q}, data_type=t))
    age = out(node(g, "GeometryNodeInputSceneTime"), "Frame")-X-at("tp", "FLOAT"); grow = (age+16).step(0, 7); p = out(node(g, "GeometryNodeInputPosition"))
    rot = node(g, "ShaderNodeVectorRotate", {"Vector": p, "Axis": at("ax", "FLOAT_VECTOR"), "Angle": age*at("om", "FLOAT")}, rotation_type="AXIS_ANGLE")
    pos = vm(g, "ADD", vm(g, "SCALE", rot.outputs[0], grow), vm(g, "ADD", at("c", "FLOAT_VECTOR"), vm(g, "SCALE", at("v", "FLOAT_VECTOR"), age)))
    st = node(g, "GeometryNodeSetPosition"); g.links.new(gi.outputs[0], st.inputs[0]); put(g, pos, st.inputs["Position"]); g.links.new(st.outputs[0], go.inputs[0])
    o.modifiers.new("fly", "NODES").node_group = g; o.parent = cam; o.scale = (scale,)*3; o.visible_shadow = False
    for f, h in ((X-21, True), (X-20, False), (X+last+3, False), (X+last+4, True)): o.hide_render = o.hide_viewport = h; o.keyframe_insert("hide_render", frame=f); o.keyframe_insert("hide_viewport", frame=f)
    if cam.data.clip_start > scale*.1: print("GATE WARNING: clip_start %.4f, the debris passes at %.3f" % (cam.data.clip_start, scale*.4))
    return o

# ---------------------------------------------------------------- test plates and self test
PAL = {"pawn": ((1., .62, .12), (.06, .04, .12)), "knight": ((.95, .55, .6), (.25, .5, .9)), "rook": ((1., .55, .15), (.1, .7, .7)), "bishop": ((.1, .7, .3), (.45, .06, .5)), "queen": ((1, .7, .15), (.01, .02, .10)), "king": ((.9, .25, .05), (.02, .02, .04))}
def test_plates():
    import numpy as np
    W, H = 432, 540; yy, xx = np.mgrid[0:H, 0:W]; x = ((xx+.5)/W-.5)*1.2; y = ((yy+.5)/H-.5)*1.5
    for X, w in CROSS.items():
        d = os.path.join(ROOT, "plates", "_test", w); os.makedirs(d, exist_ok=True); a, b = (np.array(c) for c in PAL[w])
        for f in range(X-N, X):
            z = .30/np.maximum(.02, .12-y)+(f-X)*.12; k = ((np.floor(z*2)+np.floor(x/np.maximum(.02, .12-y)*1.2)) % 2)[..., None]                          # a checkerboard floor we fly over, sky above
            img = np.where((y < .1)[..., None], a*k+b*(1-k), a*.5+b*.5+.35*np.clip(y, 0, 1)[..., None])
            up = (np.abs(x) < (.62-y)*.35) & (y > .34) & (y < .62); img[up] = (2, 2, 2)                                                                    # white arrow = up
            px = np.ones((H, W, 4), np.float32); px[..., :3] = img; im = bpy.data.images.new("t", W, H, float_buffer=True); im.colorspace_settings.name = "Linear Rec.709"; im.pixels.foreach_set(px.ravel()); im.file_format = "OPEN_EXR"; im.filepath_raw = os.path.join(d, "p_%04d.exr" % f); im.save(); bpy.data.images.remove(im)
        print("TEST PLATES", w, flush=True)
def selftest():
    """old world with a tilting trapdoor gate + debris; renders the approach and compares X-1 with the plate"""
    import numpy as np, look
    for o in list(bpy.data.objects): bpy.data.objects.remove(o)
    s = bpy.context.scene; X = 421; cd = bpy.data.cameras.new("c"); cam = bpy.data.objects.new("c", cd); s.collection.objects.link(cam); s.camera = cam; cd.clip_start = .01; cd.lens = 35
    f0 = bpy.data.meshes.new("floor"); f0.from_pydata([(-40, -40, -.3), (40, -40, -.3), (40, 40, -.3), (-40, 40, -.3)], [], [(0, 1, 2, 3)]); fl = bpy.data.objects.new("floor", f0); s.collection.objects.link(fl); f0.materials.append(rim_material("ice"))
    l = bpy.data.objects.new("sun", bpy.data.lights.new("sun", "SUN")); l.data.energy = 4; l.rotation_euler = (.7, .3, 0); s.collection.objects.link(l); s.world = s.world or bpy.data.worlds.new("w")
    root, win, rim = add_gate(X, (0, 0, .5), 2., (0, -.3, 1), (0, 1, 0), "gold", cam=cam)
    p = path([(X-80, (9, -12, 7), (0, 0, 1), 35, 6), (X-55, (4, -8, 6), (0, 0, .5), 30, 0), (X-30, (1, -4, 5), (0, 0, .5), 24, 0), (X, (0, -1, 2), (0, 0, .5))]); bake_camera(cam, p, X-80, X)
    key_approach(cam, X, (0, 0, .5), 2., (0, .3, -1), (0, 1, 0), blend=20)
    add_debris(cam, 421, rim_material("ice"), 1.); look.gpu(s); look.apply(s, "pawn", 32, False); d = os.path.join(ROOT, "director", "work", "gate"); os.makedirs(d, exist_ok=True); s.render.resolution_percentage = 40
    prev = None
    for f in range(X-80, X):
        a = cam_at(cam, f); step = (a[0]-prev[0]).length if prev else 0; ang = math.degrees(a[1].rotation_difference(prev[1]).angle) if prev else 0; prev = a
        if f % 5 == 0 or f > X-4: print("CAM %d step %.3f turn %.2f cover %.2f" % (f-X, step, min(ang, 360-ang), coverage(f, X)))
    deb = bpy.data.objects["GATE_debris_421"]
    for f in (X-50, X-31, X-30, X-20, X-15, X-8, X-5, X-3, X-1):
        s.frame_set(f); s.render.filepath = os.path.join(d, "g_%04d.png" % f); bpy.ops.render.render(write_still=True)
    deb.hide_render = True; deb.animation_data_clear(); s.frame_set(X-1); look.exr(s); s.render.filepath = os.path.join(d, "x.exr"); bpy.ops.render.render(write_still=True)
    A = bpy.data.images.load(os.path.join(d, "x.exr")); B = bpy.data.images.load(plate_path(X)[0].replace("p_%04d" % (X-N), "p_%04d" % (X-1))); B.colorspace_settings.name = A.colorspace_settings.name = "Linear Rec.709"; q = lambda i: np.array(i.pixels[:]).reshape(i.size[1], i.size[0], 4)[..., :3]
    a, b = q(A), q(B); print("SELFTEST sizes", a.shape, b.shape, "median difference", np.median(np.abs(a-b)) if a.shape == b.shape else "n/a", "mean", np.abs(a-b).mean() if a.shape == b.shape else "n/a", flush=True)

if __name__ == "__main__" and ("testplates" in sys.argv or "selftest" in sys.argv):
    if sys.platform == "win32":
        import ctypes; k = ctypes.windll.kernel32; k.SetPriorityClass(k.GetCurrentProcess(), 0x4000)
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); sys.modules["gate"] = sys.modules["__main__"]
    if "testplates" in sys.argv: test_plates()
    if "selftest" in sys.argv: selftest()
