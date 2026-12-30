"""CLOSING TIME shared decay kit (seat DECAY). Usage page with pictures: common/DECAY.md

    import sys; sys.path.insert(0, r"{{FOLDER}}\\common"); import decay as dk
    dk.dust(obj, amount=.7)                      # dust layer on everything that faces up
    dk.dust(obj, .8, clean=[dk.ring((x, y), .041, .004), dk.smear((x0, y0), (x1, y1), .05)])
    dk.edge_wear(obj, .5, under=(.35, .2, .1))   # chipped edges
    dk.wet_floor(floor_obj_or_material)          # the mall floor: puddles, tide lines, damp dust (baked map)
    dk.puddles(obj, level=.5)                    # the same water on any other floor, no map needed

Every function takes an Object, a Material, a Collection or a list of those. It edits the MATERIAL (all users of it),
so call it once per material and after your own nodes are finished. Calling it again only updates the numbers.
Everything is in world space and needs no UVs. For things that MOVE pass moving=True (object space, no swimming).
Order that works: sun_fade, edge_wear, rust / peel, water_run, dust last. wet_floor contains its own dust."""
import bpy, math, os, random
from mathutils import Vector, Matrix
from mathutils import noise as mnoise
from mathutils.bvhtree import BVHTree

HERE = os.path.dirname(os.path.abspath(__file__))
DUST = (.222, .212, .192)       # dry dust, linear
LINT = (.150, .143, .130)       # darker fluff in it
MUD = (.066, .062, .055)        # the same dust, soaked
VER = "11"                       # bump when a group changes, so old groups in a .blend are not reused


# ------------------------------------------------------------------ tiny node language
class V:
    """A node socket you can do maths with."""
    __slots__ = ("g", "s")
    def __init__(self, g, s): self.g, self.s = g, s
    def __add__(a, b): return a.g.m("ADD", a, b)
    __radd__ = __add__
    def __sub__(a, b): return a.g.m("SUBTRACT", a, b)
    def __rsub__(a, b): return a.g.m("SUBTRACT", b, a)
    def __mul__(a, b): return a.g.m("MULTIPLY", a, b)
    __rmul__ = __mul__
    def __truediv__(a, b): return a.g.m("DIVIDE", a, b)
    def __rtruediv__(a, b): return a.g.m("DIVIDE", b, a)
    def __neg__(a): return a.g.m("MULTIPLY", a, -1.0)
    def __pow__(a, b): return a.g.m("POWER", a, b)


class G:
    def __init__(self, tree): self.t = tree; self.k = 0
    def node(self, typ, **p):
        n = self.t.nodes.new(typ); n.location = (180 * (self.k % 14) - 2600, -220 * (self.k // 14)); self.k += 1
        for a, b in p.items(): setattr(n, a, b)
        return n
    def put(self, sock, v):
        if v is None: return
        if isinstance(v, V): v = v.s
        if isinstance(v, bpy.types.NodeSocket): self.t.links.new(v, sock); return
        if hasattr(sock.default_value, "__len__"):
            if not hasattr(v, "__len__"): v = (v,) * 3
            v = tuple(v); n = len(sock.default_value); v = (v + (1.0,))[:n] if len(v) < n else v[:n]
        sock.default_value = v
    def m(self, op, a, b=None, c=None, clamp=False):
        n = self.node("ShaderNodeMath", operation=op, use_clamp=clamp)
        for i, v in enumerate((a, b, c)): self.put(n.inputs[i], v)
        return V(self, n.outputs[0])
    def vm(self, op, a, b=None, out=0, scale=None):
        n = self.node("ShaderNodeVectorMath", operation=op); self.put(n.inputs[0], a)
        if b is not None: self.put(n.inputs[1], b)
        if scale is not None: self.put(n.inputs["Scale"], scale)
        return V(self, n.outputs[out])
    def dot(self, a, b): return self.vm("DOT_PRODUCT", a, b, out=1)
    def sat(self, a): return self.m("ADD", a, 0.0, clamp=True)
    def mn(self, a, b): return self.m("MINIMUM", a, b)
    def mx(self, a, b): return self.m("MAXIMUM", a, b)
    def abs(self, a): return self.m("ABSOLUTE", a)
    def exp(self, a): return self.m("EXPONENT", a)
    def sst(self, lo, hi, x, a=0.0, b=1.0):
        n = self.node("ShaderNodeMapRange", interpolation_type="SMOOTHSTEP")
        for i, v in zip(("Value", "From Min", "From Max", "To Min", "To Max"), (x, lo, hi, a, b)): self.put(n.inputs[i], v)
        return V(self, n.outputs[0])
    def lerp(self, a, b, f): return a + (b - a) * f if isinstance(b, V) or isinstance(a, V) else V(self, self.val(a).s) + (b - a) * f
    def val(self, x):
        n = self.node("ShaderNodeValue"); n.outputs[0].default_value = x; return V(self, n.outputs[0])
    def mixc(self, a, b, f, blend="MIX"):
        n = self.node("ShaderNodeMix", data_type="RGBA", blend_type=blend); self.put(n.inputs[0], f); self.put(n.inputs[6], a); self.put(n.inputs[7], b)
        return V(self, n.outputs[2])
    def noise(self, vec, scale, detail=2, rough=.5, dist=0, col=False, dims="3D", w=None):
        n = self.node("ShaderNodeTexNoise", noise_dimensions=dims)
        if vec is not None and dims != "1D": self.put(n.inputs["Vector"], vec)
        if w is not None: self.put(n.inputs["W"], w)
        for a, b in (("Scale", scale), ("Detail", detail), ("Roughness", rough), ("Distortion", dist)): self.put(n.inputs[a], b)
        return V(self, n.outputs[1 if col else 0])
    def voro(self, vec, scale, feature="F1", rand=1.0, dims="3D", w=None):
        n = self.node("ShaderNodeTexVoronoi", feature=feature, voronoi_dimensions=dims)
        if dims != "1D": self.put(n.inputs["Vector"], vec)
        if w is not None: self.put(n.inputs["W"], w)
        self.put(n.inputs["Scale"], scale); self.put(n.inputs["Randomness"], rand)
        return (V(self, n.outputs[0]), V(self, n.outputs[1])) if feature != "DISTANCE_TO_EDGE" else V(self, n.outputs[0])
    def sep(self, v):
        n = self.node("ShaderNodeSeparateXYZ"); self.put(n.inputs[0], v); return tuple(V(self, o) for o in n.outputs)
    def com(self, x, y, z):
        n = self.node("ShaderNodeCombineXYZ")
        for i, v in enumerate((x, y, z)): self.put(n.inputs[i], v)
        return V(self, n.outputs[0])
    def geo(self, name): return V(self, self.node("ShaderNodeNewGeometry").outputs[name])
    def bump(self, h, dist=.001, strength=1.0, normal=None):
        n = self.node("ShaderNodeBump"); self.put(n.inputs["Height"], h); self.put(n.inputs["Distance"], dist); self.put(n.inputs["Strength"], strength)
        if normal is not None: self.put(n.inputs["Normal"], normal)
        return V(self, n.outputs[0])
    def diffuse(self, col, rough=1.0, normal=None):
        n = self.node("ShaderNodeBsdfDiffuse"); self.put(n.inputs[0], col); self.put(n.inputs[1], rough)
        if normal is not None: self.put(n.inputs["Normal"], normal)
        return V(self, n.outputs[0])
    def glossy(self, col, rough, normal=None):
        n = self.node("ShaderNodeBsdfAnisotropic") if False else self.node("ShaderNodeBsdfGlossy"); self.put(n.inputs["Color"], col); self.put(n.inputs["Roughness"], rough)
        if normal is not None: self.put(n.inputs["Normal"], normal)
        return V(self, n.outputs[0])
    def fresnel(self, ior, normal=None):
        n = self.node("ShaderNodeFresnel"); self.put(n.inputs[0], ior)
        if normal is not None: self.put(n.inputs[1], normal)
        return V(self, n.outputs[0])
    def mixs(self, f, a, b):
        n = self.node("ShaderNodeMixShader"); self.put(n.inputs[0], f); self.put(n.inputs[1], a); self.put(n.inputs[2], b); return V(self, n.outputs[0])
    def attr(self, name):
        n = self.node("ShaderNodeAttribute", attribute_name=name); return V(self, n.outputs["Fac"] if "Fac" in n.outputs else n.outputs[2])


def _group(name, ins, build):
    """ins: list of (name, 'Float'|'Color'|'Shader'|'Vector', default). build(g, dict)->dict of outputs {name:(type, V)}."""
    full = f"DK{VER}_{name}"
    t = bpy.data.node_groups.get(full)
    if t: return t
    t = bpy.data.node_groups.new(full, "ShaderNodeTree"); g = G(t)
    for n, ty, d in ins:
        s = t.interface.new_socket(n, in_out="INPUT", socket_type="NodeSocket" + ty)
        if d is not None and ty != "Shader": s.default_value = (*d, 1.0)[:4] if ty == "Color" else d
    gi = g.node("NodeGroupInput"); I = {n: V(g, gi.outputs[n]) for n, _, _ in ins}
    outs = build(g, I)
    for n, (ty, _) in outs.items(): t.interface.new_socket(n, in_out="OUTPUT", socket_type="NodeSocket" + ty)
    go = g.node("NodeGroupOutput")
    for n, (_, v) in outs.items(): g.put(go.inputs[n], v)
    return t


# ------------------------------------------------------------------ material plumbing
def mats(x):
    """All materials of an object / material / collection / list, without repeats."""
    out = []
    def add(m):
        if m and m not in out: out.append(m)
    def walk(o):
        if o is None: return
        if isinstance(o, bpy.types.Material): add(o)
        elif isinstance(o, bpy.types.Object):
            if hasattr(o.data, "materials"):
                if not any(s.material for s in o.material_slots) and hasattr(o.data, "materials"):
                    m = bpy.data.materials.new("DK_plain"); _nodes(m)
                    if len(o.data.materials): o.data.materials[0] = m
                    else: o.data.materials.append(m)
                for s in o.material_slots: add(s.material)
        elif isinstance(o, bpy.types.Collection):
            for q in o.all_objects: walk(q)
        else:
            for q in o: walk(q)
    walk(x); return out

def _nodes(m):
    if m.node_tree is None: m.use_nodes = True
    return m.node_tree

def _out(m):
    t = _nodes(m); o = next((n for n in t.nodes if n.type == "OUTPUT_MATERIAL" and n.is_active_output), None) or next((n for n in t.nodes if n.type == "OUTPUT_MATERIAL"), None)
    if o is None: o = t.nodes.new("ShaderNodeOutputMaterial")
    return o

def _surface(m):
    o = _out(m); s = o.inputs["Surface"]
    if not s.is_linked:
        p = m.node_tree.nodes.new("ShaderNodeBsdfPrincipled"); m.node_tree.links.new(p.outputs[0], s)
    return s

def principled(m): return [n for n in _nodes(m).nodes if n.type == "BSDF_PRINCIPLED"]

def _layer(m, tag, tree, vals):
    """Put a group node with a Shader input between the material and its output. Reuses its own node when called again."""
    t = _nodes(m); nd = t.nodes.get("DK_" + tag); g = G(t); g.k = 100
    if nd is None:
        s = _surface(m); src = s.links[0].from_socket
        nd = t.nodes.new("ShaderNodeGroup"); nd.name = nd.label = "DK_" + tag; nd.node_tree = tree
        o = _out(m); nd.location = (o.location.x, o.location.y); o.location.x += 260
        t.links.new(src, nd.inputs["Shader"]); t.links.new(nd.outputs["Shader"], s)
    else:
        old = [(l.from_socket, l.to_socket.name) for i in nd.inputs for l in i.links]; outs = [l.to_socket for o_ in nd.outputs for l in o_.links]
        nd.node_tree = tree
        for f, n in old:
            if n in nd.inputs and not nd.inputs[n].is_linked: t.links.new(f, nd.inputs[n])
        for o_ in outs:
            if not o_.is_linked: t.links.new(nd.outputs["Shader"], o_)
    for k, v in vals.items(): g.put(nd.inputs[k], v)
    return nd

def _wrap(m, node, name, fn):
    """Replace input `name` of a node by fn(g, old value as V)."""
    t = m.node_tree; g = G(t); g.k = 140 + len(t.nodes); s = node.inputs.get(name)
    if s is None: return
    if s.is_linked: old = V(g, s.links[0].from_socket)
    elif hasattr(s.default_value, "__len__"):
        c = g.node("ShaderNodeRGB"); c.outputs[0].default_value = tuple(s.default_value) if len(s.default_value) == 4 else (*s.default_value, 1); old = V(g, c.outputs[0])
    else: old = g.val(s.default_value)
    g.put(s, fn(g, old))

def _coord(g, moving):
    if not moving: return g.geo("Position")
    o = V(g, g.node("ShaderNodeTexCoord").outputs["Object"]); r = V(g, g.node("ShaderNodeObjectInfo").outputs["Random"])
    return g.vm("ADD", o, g.com(r * 37.0, r * 91.0, r * 13.0))


# ------------------------------------------------------------------ clean shapes (world XY, metres)
def ring(c, r, w=.004, soft=.0015, amount=1.0): return dict(k="ring", c=c, r=r, w=w, soft=soft, a=amount)
def disc(c, r, soft=.002, amount=1.0): return dict(k="disc", c=c, r=r, soft=soft, a=amount)
def smear(a, b, w=.04, soft=.02, amount=.85): return dict(k="smear", p=a, q=b, w=w, soft=soft, a=amount)
def rect(c, size, rot=0.0, soft=.004, amount=1.0): return dict(k="rect", c=c, s=size, rot=rot, soft=soft, a=amount)

def _keep(g, shapes, pos):
    """1 where dust stays, 0 where something kept it away."""
    x, y, z = g.sep(pos); wob = g.noise(pos, 60, 2, .6) - .5; keep = None
    for s in shapes:
        if s["k"] in ("ring", "disc", "rect"):
            dx, dy = x - s["c"][0], y - s["c"][1]
        if s["k"] == "ring":
            d = g.abs(g.m("SQRT", dx * dx + dy * dy) - s["r"]) - s["w"] / 2
        elif s["k"] == "disc": d = g.m("SQRT", dx * dx + dy * dy) - s["r"]
        elif s["k"] == "rect":
            c, n = math.cos(s["rot"]), math.sin(s["rot"]); d = g.mx(g.abs(dx * c + dy * n) - s["s"][0] / 2, g.abs(dy * c - dx * n) - s["s"][1] / 2)
        else:
            (ax, ay), (bx, by) = s["p"][:2], s["q"][:2]; ux, uy = bx - ax, by - ay; L2 = ux * ux + uy * uy + 1e-9
            h = g.sat(((x - ax) * ux + (y - ay) * uy) / L2); dx, dy = x - ax - h * ux, y - ay - h * uy
            d = g.m("SQRT", dx * dx + dy * dy) - s["w"] / 2 + g.noise(g.vm("MULTIPLY", pos, (1, 1, 1)), 220, 2, .7) * s["soft"] * .8
        k = g.sst(-s["soft"], s["soft"], d + wob * s["soft"] * 1.2, 1 - s["a"], 1.0)
        keep = k if keep is None else g.mn(keep, k)
    return keep


# ------------------------------------------------------------------ DUST
def _dust_group(moving, drips, hero):
    def build(g, I):
        P = _coord(g, moving); N = g.geo("Normal"); nz = g.sep(N)[2]
        big = g.noise(P, I["Scale"], 3, .55); mid = g.noise(P, I["Scale"] * 26.0, 3, .62); fine = g.noise(P, 850, 2, .7)
        up = g.sst(I["Slope"], .93, nz)
        occ = g.attr("dk_occ")
        # thickness 0..1.4: broad drifts, thinner on slopes, more where bake_corners() says so
        th = I["Amount"] * (up * (.45 + big * 1.1) + up * occ * 1.1 + g.sst(-.35, .5, nz) * I["Side"] * (.35 + mid))
        if drips:
            x, y, z = g.sep(P); q = g.com(x, y, 0.0); d, c = g.voro(q, 13, dims="2D"); r = g.sep(c)[0]
            zone = g.sst(.52, .62, g.noise(q, .9, 1)); rad = .06 + r * .22; act = g.sst(.35, .4, g.sep(c)[1])
            hole = g.sst(rad * .75, rad, d); rim = g.exp(-((d - rad * 1.15) / .05) ** 2.0)
            k = zone * act * I["Drips"]; th = th * (1 - k * (1 - hole)) + rim * k * .35 * I["Amount"]
        th = th * I["Keep"]
        a = g.sat(1 - g.exp(-(th * (.55 + mid * .9)) * 3.2) + (mid - .5) * .25 * g.sat(th * 3))
        # a thin layer covers more the flatter you look at it
        c = g.mx(g.abs(g.dot(N, g.geo("Incoming"))), .14); a = 1 - (1 - a) ** (1 / c)
        col = g.mixc(I["Color"], g.mixc(I["Color"], LINT, .75), g.sst(.45, .75, mid * .6 + fine * .4))
        nrm = g.bump((fine * .7 + mid * 1.2 + (a * 3.0 if hero else 0.0)), .0007, I["Bump"])
        return {"Shader": ("Shader", g.mixs(g.sat(a), I["Shader"], g.diffuse(col, 1.0, nrm))), "Mask": ("Float", a)}
    return _group(f"Dust{'_mov' if moving else ''}{'_drip' if drips else ''}{'_hero' if hero else ''}",
                  [("Shader", "Shader", None), ("Amount", "Float", .7), ("Keep", "Float", 1.0), ("Color", "Color", DUST), ("Scale", "Float", 1.3),
                   ("Slope", "Float", .25), ("Side", "Float", .12), ("Drips", "Float", 1.0), ("Bump", "Float", .6)], build)

def dust(x, amount=.7, age=1.0, clean=None, moving=False, drips=False, hero=False, color=None, side=.12, slope=.25, scale=1.3, bump=.6):
    """Dust on faces that look up. amount 0..1 (0.25 = a film you could write in, 0.7 = thirty years, 1 = felt).
    side = the thin film on vertical faces. drips=True: craters under leaks. hero=True: relief at clean edges (close-ups).
    clean = list of ring() disc() smear() rect() in world metres. Returns the group nodes (inputs can be keyed)."""
    out = []
    for m in mats(x):
        v = {"Amount": amount * age, "Side": side, "Slope": slope, "Scale": scale, "Bump": bump, "Color": color or DUST}
        nd = _layer(m, "Dust", _dust_group(moving, drips, hero), v)
        if clean:
            g = G(m.node_tree); g.k = 200; g.put(nd.inputs["Keep"], _keep(g, clean, g.geo("Position")))
        out.append(nd)
    return out

def bake_corners(obj, dist=.12, rays=24):
    """Vertex attribute dk_occ: dust() piles up where this is high. Needs a mesh that has vertices near its corners."""
    me = obj.data; dg = bpy.context.evaluated_depsgraph_get(); bvh = BVHTree.FromObject(obj, dg); rnd = random.Random(1)
    dirs = []
    while len(dirs) < rays:
        v = Vector([rnd.uniform(-1, 1) for _ in range(3)])
        if .05 < v.length < 1: dirs.append(v.normalized())
    at = me.attributes.get("dk_occ") or me.attributes.new("dk_occ", "FLOAT", "POINT")
    for i, v in enumerate(me.vertices):
        n = v.normal; p = v.co + n * dist * .02; h = 0
        for d in dirs:
            if d.dot(n) < 0: d = -d
            if bvh.ray_cast(p, d, dist)[0]: h += 1
        at.data[i].value = h / rays


# ------------------------------------------------------------------ WET FLOOR
FLOOR_DUST = (.128, .123, .112)  # the thin film people walked in, one stop under DUST
FLOOR_LINT = (.088, .084, .076)
SWAP = 630                       # first frame of ground_b.exr. No frame between f608 and f684 sees the hall floor (x < 29.4)
FLOOR_DRY, FLOOR_WET = .66, .29  # what is left of the stone's own colour: dry, and under water or in the damp
def _wet_group(film=True):
    """Depth in mm (above 0 = standing water). Everything else 0..1."""
    def build(g, I):
        P = g.geo("Position"); x, y, z = g.sep(P); q = g.com(x, y, 0.0); N = g.geo("Normal")
        mid = g.noise(q, 31, 4, .62); fine = g.noise(q, 700, 2, .7); low = g.noise(q, 2.1, 3, .55)
        d = I["Depth"] + (mid - .5) * I["Ragged"] * 1.6 + (low - .5) * I["Ragged"] * 1.2
        water = g.sst(0.0, .10, d)
        rim = g.sst(-1.35, -.75, d + (mid - .5) * 1.1 + (fine - .5) * .4)   # 5 to 15 cm of soaked stone round the water (outside, one unit is 10 cm)
        damp = g.sat(g.mx(rim, I["Damp"])); wet_ = g.mx(damp, water)
        # --- silt lines: painted where the damp ends and where older puddles dried, broken up here
        tide = g.sat(I["Silt"] * g.sst(.30, .52, g.noise(q, 6.1, 3) * .6 + mid * .4) * (.7 + fine * .6)) * I["Tide"]
        # --- dust: a matt grey film even on the worn lanes, washed off by the water, soaked dark in the damp
        thick = (I["Dust"] + .055) * (1 - g.sst(-5.0, -1.0, d) * .45) * (.5 + low * 1.0)
        a = g.sat(1 - g.exp(-(thick * (.25 + mid * 1.5)) * 4.6) + (fine - .5) * .22); c = g.mx(g.abs(g.dot(N, g.geo("Incoming"))), .12)
        a = 1 - (1 - g.sat(a)) ** (1 / g.m("POWER", c, .5)); a = a * (1 - damp * .72) * (1 - water * .80); a = g.sat(g.mx(a, tide * .85))
        col = g.mixc(FLOOR_DUST, FLOOR_LINT, g.sst(.42, .72, mid * .6 + fine * .4)); col = g.mixc(col, (.170, .164, .150), g.sst(.55, 1.05, I["Dust"]) * .5)
        col = g.mixc(col, (.040, .038, .034), damp * .90); col = g.mixc(col, (.050, .047, .041), tide * .8)
        dn = g.bump(fine * .9 + mid * 1.1 + a * 1.2, .0008, .6 - damp * .45)
        dustS = g.mixs(damp * g.fresnel(1.40, dn) * .9, g.diffuse(col, 1.0, dn), g.glossy((1, 1, 1), .30 - damp * .16 + (mid - .5) * .10, dn))
        sed = g.sst(.46, .70, low * .55 + mid * .45) * g.sst(0.0, 2.5, d) * .35          # settled silt under the water
        base = g.mixs(g.mx(a, sed), I["Shader"], dustS)
        # --- water: dirty, still, nearly black where it is deep
        clear = g.exp(-(g.mx(d, 0.0) * I["Murk"]))
        silt = g.diffuse(g.mixc((.016, .0155, .014), (.034, .032, .028), mid), 1.0)
        body = g.mixs(clear * .95, silt, base)
        lip = g.sst(0.0, .30, d)
        rip = g.noise(q, 7, 1) * .35 + I["Ripple"]
        wn = g.bump(lip * .7 + rip * .10, .001, 1.0)
        F = g.fresnel(1.42, wn)                                             # water over polished stone: a little more mirror than water alone
        if film:                                                        # floating dust: streaky mats that gather at the lee shore
            f1 = g.noise(g.vm("MULTIPLY", q, (.8, 1.7, 0)), 1.6, 4, .62, .8); f2 = g.sst(.50, .74, f1 + (mid - .5) * .35 + g.exp(-(g.mx(d, 0.0) * 1.1)) * .10)
            spk = g.sst(.60, .70, g.noise(q, 260, 1) * .75 + f1 * .30)
            fa = g.sat(f2 * .34 + spk * .30) * I["Film"]
        else: fa = g.val(0.0)
        gl = g.glossy((1, 1, 1), .006 + fa * .22, wn)
        wet = g.mixs(F, body, gl); wet = g.mixs(fa * .55, wet, g.diffuse((.10, .096, .087), 1.0))
        return {"Shader": ("Shader", g.mixs(water, base, wet)), "Water": ("Float", water), "Damp": ("Float", damp)}
    return _group("Wet" + ("" if film else "_nofilm"),
                  [("Shader", "Shader", None), ("Depth", "Float", -9.0), ("Dust", "Float", .7), ("Damp", "Float", 0.0), ("Silt", "Float", 0.0), ("Tide", "Float", 1.0),
                   ("Murk", "Float", .09), ("Film", "Float", .16), ("Ragged", "Float", .55), ("Ripple", "Float", 0.0)], build)

def _depth_group():
    """No map: water stands in the low spots of a gently uneven floor."""
    def build(g, I):
        x, y, z = g.sep(g.geo("Position")); q = g.com(x + I["Seed"] * 17.3, y - I["Seed"] * 9.1, 0.0)
        h = g.noise(q, I["Scale"], 3, .42, .35)
        return {"Depth": ("Float", (h - 1 + I["Level"]) * 60.0), "Damp": ("Float", g.sst(.45, .7, g.noise(q, I["Scale"] * 1.9, 2)))}
    return _group("Depth", [("Level", "Float", .5), ("Scale", "Float", .34), ("Seed", "Float", 0.0)], build)

def _wet_under(m, depth, damp):
    """The stone itself: a stop darker when dry, 0.3 of its colour and glossy when soaked, on the material's own Principled nodes."""
    g0 = G(m.node_tree); g0.k = 260; q = g0.geo("Position"); rag = (g0.noise(q, 31, 4, .62) - .5) * 1.1; w = g0.sat(g0.mx(g0.sst(-1.35, -.75, depth + rag), damp)); under = g0.sst(0.0, .3, depth)
    for p in principled(m):
        def dark(g, c):
            h = g.node("ShaderNodeHueSaturation"); h.inputs["Saturation"].default_value = 1.12; g.put(h.inputs["Value"], FLOOR_DRY + (FLOOR_WET - FLOOR_DRY) * w); g.put(h.inputs["Color"], c); return V(g, h.outputs[0])
        _wrap(m, p, "Base Color", dark)
        _wrap(m, p, "Roughness", lambda g, r: r + (g.noise(g.geo("Position"), 9, 3) * .14 + .05 - r) * w)
        _wrap(m, p, "Specular IOR Level", lambda g, s: s * (1 - under * .85))

def _apply_wet(m, depth, dst, damp, silt, kw, film):
    if m.node_tree.nodes.get("DK_Wet") is None: _wet_under(m, depth, damp)
    v = {"Depth": depth, "Dust": dst, "Damp": damp, "Silt": silt}
    names = {"tide": "Tide", "murk": "Murk", "film": "Film", "ragged": "Ragged", "ripple": "Ripple"}
    v.update({names[k]: x for k, x in kw.items()})
    return _layer(m, "Wet", _wet_group(film), v)

def puddles(x, level=.5, scale=.34, seed=0, dust=.7, damp=.6, **kw):
    """Puddles on any flat floor without a map. level .3 = a few, .5 = a third under water, .65 = mostly wet.
    kw: tide, murk (per mm, .30), film (floating dust), ragged."""
    out = []
    for m in mats(x):
        t = _nodes(m); g = G(t); g.k = 230; n = t.nodes.get("DK_Depth")
        if n is None: n = t.nodes.new("ShaderNodeGroup"); n.name = n.label = "DK_Depth"; n.node_tree = _depth_group()
        for k, v in (("Level", level), ("Scale", scale), ("Seed", seed)): n.inputs[k].default_value = v
        out.append(_apply_wet(m, V(g, n.outputs["Depth"]), dust, V(g, n.outputs["Damp"]) * damp, 0.0, kw, True))
    return out

def wet_floor(x, which="ground", **kw):
    """The mall floor. Reads common/decay_maps/<which>.exr, which tools of seat DECAY paint (puddle depth, dust, damp, silt).
    SHELL calls it once on the terrazzo material(s). No map on disk yet: falls back to puddles()."""
    path = os.path.join(HERE, "decay_maps", which + ".exr"); jpath = path[:-4] + ".json"
    if not os.path.exists(path): print("DECAY: no map", path, "using puddles()"); return puddles(x, .52, **kw)
    import json; ext = json.load(open(jpath)); out = []
    for m in mats(x):
        t = _nodes(m); g = G(t); g.k = 230; im = t.nodes.get("DK_Map")
        if im is None:
            im = t.nodes.new("ShaderNodeTexImage"); im.name = im.label = "DK_Map"; im.interpolation = "Cubic"; im.extension = "EXTEND"
            im.image = bpy.data.images.load(path, check_existing=True); im.image.colorspace_settings.name = "Non-Color"; im.image.alpha_mode = "CHANNEL_PACKED"
            px, py, _ = g.sep(g.geo("Position")); x0, x1, y0, y1 = ext["x0"], ext["x1"], ext["y0"], ext["y1"]
            g.put(im.inputs[0], g.com((px - x0) / (x1 - x0), (py - y0) / (y1 - y0), 0.0))
        col, al = V(g, im.outputs["Color"]), V(g, im.outputs["Alpha"]); kw2 = dict(kw); pb = path[:-4] + "_b.exr"
        if os.path.exists(pb):                                          # second state of the floor from SWAP on: the hero wide has its own water, the shots before keep theirs
            im2 = t.nodes.get("DK_MapB")
            if im2 is None:
                im2 = t.nodes.new("ShaderNodeTexImage"); im2.name = im2.label = "DK_MapB"; im2.interpolation = "Cubic"; im2.extension = "EXTEND"; im2.image = bpy.data.images.load(pb, check_existing=True); im2.image.colorspace_settings.name = "Non-Color"; im2.image.alpha_mode = "CHANNEL_PACKED"
                px, py, _ = g.sep(g.geo("Position")); g.put(im2.inputs[0], g.com((px - ext["x0"]) / (ext["x1"] - ext["x0"]), (py - ext["y0"]) / (ext["y1"] - ext["y0"]), 0.0))
                sw = t.nodes.new("ShaderNodeValue"); sw.name = sw.label = "DK_Swap"; sw.outputs[0].default_value = 0.0; sw.outputs[0].keyframe_insert("default_value", frame=1); sw.outputs[0].default_value = 1.0; sw.outputs[0].keyframe_insert("default_value", frame=SWAP)
                for c_ in _fcurves(t):
                    if "DK_Swap" in c_.data_path:
                        for k_ in c_.keyframe_points: k_.interpolation = "CONSTANT"
            sw = V(g, t.nodes["DK_Swap"].outputs[0]); col = g.mixc(col, V(g, im2.outputs["Color"]), sw); al = al + (V(g, im2.outputs["Alpha"]) - al) * sw
            px, py, _ = g.sep(g.geo("Position")); ay = g.abs(py); kw2.setdefault("film", .16 + sw * g.sst(19.0, 22.0, px) * g.sst(29.6, 29.2, px) * g.sst(1.2, 1.9, ay) * g.sst(4.6, 3.9, ay) * .42)   # skins of dust on the two coloured bands
        s = g.node("ShaderNodeSeparateColor"); g.put(s.inputs[0], col); r, gg, b = (V(g, o) for o in s.outputs)
        out.append(_apply_wet(m, r, gg, b, al, kw2, True))
    return out

def near_water(x=None, x0=21.0, x1=24.4, ripple=80.0, blur=(.06, .16)):
    """The nearest third of the hero wide: a faint ripple and an uneven skin of dust on the two coloured bands, so that the mirrored
    ceiling holes lose their straight edges. Works from SWAP on only (multiplied with DK_Swap), leaves the middle water and the clock alone.
    x None = every material with DK_Swap in the open file. Safe to run twice."""
    out = []
    for m in ([m for m in bpy.data.materials if m.node_tree and m.node_tree.nodes.get("DK_Swap")] if x is None else mats(x)):
        t = m.node_tree; W, S = t.nodes.get("DK_Wet"), t.nodes.get("DK_Swap")
        if W is None or S is None or t.nodes.get("DK_Near"): continue
        gt = W.node_tree
        if "Blur" not in W.inputs:                                          # one more input on the water's mirror
            s_ = gt.interface.new_socket("Blur", in_out="INPUT", socket_type="NodeSocketFloat"); s_.default_value = 0.0
            fr = next(n for n in gt.nodes if n.type == "FRESNEL" and abs(n.inputs[0].default_value - 1.42) < 1e-4); src = fr.inputs[1].links[0].from_socket
            gl = next(n for n in gt.nodes if n.type == "BSDF_GLOSSY" and n.inputs["Normal"].is_linked and n.inputs["Normal"].links[0].from_socket == src)
            g = G(gt); g.k = 300; gi = next(n for n in gt.nodes if n.type == "GROUP_INPUT"); r = gl.inputs["Roughness"].links[0].from_socket; g.put(gl.inputs["Roughness"], V(g, r) + V(g, gi.outputs["Blur"]))
        g = G(t); g.k = 420; P = g.geo("Position"); px, py, pz = g.sep(P); q = g.com(px, py, 0.0); ay = g.abs(py)
        def hole(a, b, r_): d2 = ((px - a) / r_) * ((px - a) / r_) + ((py - b) / r_) * ((py - b) / r_); return 1 - g.exp(-(d2 * d2)) * .92      # clean water where the wave sign and the record sign stand
        near = g.m("MULTIPLY", V(g, S.outputs[0]), g.sst(x0, x1, px) * g.sst(29.6, 29.2, px) * g.sst(1.5, 2.2, ay) * hole(24.75, 3.42, .50) * hole(22.1, -3.4, .65)); near.s.node.name = near.s.node.label = "DK_Near"
        n = g.sst(.36, .66, g.noise(g.vm("MULTIPLY", q, (.8, 1.7, 0.0)), 1.9, 3, .6, .8))
        def plus(name, v):
            i = W.inputs[name]; old = V(g, i.links[0].from_socket) if i.is_linked else i.default_value; g.put(i, v + old)
        plus("Ripple", near * g.noise(q, 2.3, 1.0, .5) * ripple); plus("Film", near * .25); g.put(W.inputs["Blur"], near * (blur[0] + n * (blur[1] - blur[0]))); out.append(m.name)
    return out

def floor_group(which="ground"):
    """Node group DECAY_floor (or DECAY_floor_food): inputs Color, Roughness, Normal, output Shader. The last node of the floor material:
    it holds the Principled, soaks the stone, lays dust and mud on it and floods the low spots. Reads world position and the painted map."""
    nm = "DECAY_floor" + ("" if which == "ground" else "_" + which); old = bpy.data.node_groups.get(nm)
    if old: return old
    import json; path = os.path.join(HERE, "decay_maps", which + ".exr"); ext = json.load(open(path[:-4] + ".json"))
    t = bpy.data.node_groups.new(nm, "ShaderNodeTree"); g = G(t); io = t.interface
    for n, ty, d in (("Color", "Color", (.6, .52, .42, 1)), ("Roughness", "Float", .25), ("Normal", "Vector", None), ("Film", "Float", .16), ("Murk", "Float", .09), ("Tide", "Float", 1.0), ("Dust", "Float", 1.0), ("Ripple", "Float", 0.0)):
        q = io.new_socket(n, in_out="INPUT", socket_type="NodeSocket" + ty)
        if d is not None: q.default_value = d
        if n == "Normal": q.hide_value = True
    io.new_socket("Shader", in_out="OUTPUT", socket_type="NodeSocketShader")
    gi = g.node("NodeGroupInput"); I = {k: V(g, gi.outputs[k]) for k in ("Color", "Roughness", "Normal", "Film", "Murk", "Tide", "Dust", "Ripple")}
    im = g.node("ShaderNodeTexImage", interpolation="Cubic", extension="EXTEND"); im.image = bpy.data.images.load(path, check_existing=True); im.image.colorspace_settings.name = "Non-Color"; im.image.alpha_mode = "CHANNEL_PACKED"
    if not im.image.packed_file: im.image.pack()
    x, y, z = g.sep(g.geo("Position")); g.put(im.inputs[0], g.com((x - ext["x0"]) / (ext["x1"] - ext["x0"]), (y - ext["y0"]) / (ext["y1"] - ext["y0"]), 0.0))
    s = g.node("ShaderNodeSeparateColor"); g.put(s.inputs[0], V(g, im.outputs["Color"])); depth, dst, damp = (V(g, o) for o in s.outputs)
    w = g.sat(g.mx(g.sst(-1.7, 0.0, depth), damp)); under = g.sst(0.0, .3, depth); p = g.node("ShaderNodeBsdfPrincipled")
    h = g.node("ShaderNodeHueSaturation"); h.inputs["Saturation"].default_value = 1.15; h.inputs["Value"].default_value = .60; g.put(h.inputs["Color"], I["Color"])
    g.put(p.inputs["Base Color"], g.mixc(I["Color"], V(g, h.outputs[0]), w)); g.put(p.inputs["Roughness"], I["Roughness"] + (g.noise(g.geo("Position"), 9, 3) * .16 + .05 - I["Roughness"]) * w)
    g.put(p.inputs["Specular IOR Level"], .5 - under * .42); g.put(p.inputs["Normal"], I["Normal"])
    rings = _drip_rings(g, g.com(x, y, 0.0), which); n = g.node("ShaderNodeGroup"); n.node_tree = _wet_group(True)
    for k, v in (("Shader", V(g, p.outputs[0])), ("Depth", depth), ("Dust", dst * I["Dust"]), ("Damp", damp), ("Silt", V(g, im.outputs["Alpha"])), ("Film", I["Film"]), ("Murk", I["Murk"]), ("Tide", I["Tide"]), ("Ripple", I["Ripple"] + rings if rings is not None else I["Ripple"])): g.put(n.inputs[k], v)
    g.put(g.node("NodeGroupOutput").inputs["Shader"], n.outputs["Shader"]); return t

def _drip_rings(g, pos, which):
    """rings on the water from every DRIP_* event of common/events.json, a pure function of the frame"""
    import json
    p = os.path.join(HERE, "events.json")
    if not os.path.exists(p): return None
    ev = json.load(open(p, encoding="utf8")); ev = ev["events"] if isinstance(ev, dict) else ev; loc = {}
    for e in ev:
        if e["id"].startswith("DRIP") and (e["pos"][2] > 3) == (which == "food") and e["pos"][2] < 5: loc.setdefault((round(e["pos"][0], 2), round(e["pos"][1], 2)), []).append(e["frame"])
    tot = None
    for (x, y), fr in loc.items():
        a = g.node("ShaderNodeValue", label="drip age"); s = a.outputs[0]; s.default_value = 99.0; fr = sorted(fr); s.keyframe_insert("default_value", frame=fr[0] - 1)
        for i, f0 in enumerate(fr):
            end = (fr[i + 1] - 1) if i + 1 < len(fr) else f0 + 240
            for f, v in ((f0, 0.0), (end, (end - f0) / 24)): s.default_value = v; s.keyframe_insert("default_value", frame=f)
        try:
            for c in _fcurves(g.t):
                for k in c.keyframe_points: k.interpolation = "LINEAR"
        except Exception as e: print("DECAY fcurves", e)
        t = V(g, s); d = g.vm("DISTANCE", pos, (x, y, 0.0), out=1); u = d - t * .27; w = g.m("SINE", u * 262.0) * g.exp(-((u / .032) ** 2.0)) * g.exp(-(t * 1.0)) / (1 + d * 3.0); tot = w if tot is None else tot + w
    return tot

def _fcurves(idb):
    a = idb.animation_data.action
    if hasattr(a, "fcurves"): return list(a.fcurves)
    return [c for l in a.layers for st in l.strips for b in st.channelbags for c in b.fcurves]

_MAP = {}
def floor_sample(x, y, which="ground"):
    """(depth mm, dust, damp, silt) of the painted floor at a point: for placing things in or beside the water"""
    import json, numpy as np
    if which not in _MAP: _MAP[which] = (np.load(os.path.join(HERE, "decay_maps", which + ".npy"), mmap_mode="r"), json.load(open(os.path.join(HERE, "decay_maps", which + ".json"))))
    a, e = _MAP[which]; i = int((x - e["x0"]) / (e["x1"] - e["x0"]) * e["w"]); j = int((y - e["y0"]) / (e["y1"] - e["y0"]) * e["h"])
    return tuple(float(v) for v in a[min(max(j, 0), e["h"] - 1), min(max(i, 0), e["w"] - 1)])


# ------------------------------------------------------------------ WEAR
def edge_wear(x, amount=.5, width=.010, under=(.30, .19, .11), rough=.6, metallic=0.0, moving=False, samples=4):
    """Chipped and rubbed edges (Bevel node: use it on things the camera sees within about 6 m, skip it on the rest)."""
    out = []
    def build(g, I):
        P = _coord(g, moving); b = g.node("ShaderNodeBevel", samples=samples); g.put(b.inputs["Radius"], I["Width"])
        c = g.dot(V(g, b.outputs[0]), g.geo("Normal")); e = g.mx(g.m("SQRT", g.mx(1 - c * c, 0.0)), g.sst(.53, .60, g.geo("Pointiness"))); n = g.noise(P, 55, 4, .7); n2 = g.sst(.42, .66, g.noise(P, 2.6, 3))
        k = g.sst(.26, .40, e * (.30 + n2 * 1.15) * (.35 + I["Amount"] * 1.1) + (n - .5) * 1.25 * g.sst(.02, .25, e))
        p = g.node("ShaderNodeBsdfPrincipled"); g.put(p.inputs["Base Color"], g.mixc(I["Color"], g.mixc(I["Color"], (.02, .017, .014), .7), n)); g.put(p.inputs["Roughness"], I["Rough"]); g.put(p.inputs["Metallic"], I["Metal"])
        g.put(p.inputs["Normal"], g.bump(k * -1.0 + n * .3, .0008, .7))
        return {"Shader": ("Shader", g.mixs(k, I["Shader"], V(g, p.outputs[0])))}
    for m in mats(x):
        t = _group(f"Edge{'_mov' if moving else ''}{samples}", [("Shader", "Shader", None), ("Amount", "Float", .5), ("Width", "Float", .006), ("Color", "Color", under), ("Rough", "Float", .6), ("Metal", "Float", 0.0)], build)
        out.append(_layer(m, "Edge", t, {"Amount": amount, "Width": width, "Color": under, "Rough": rough, "Metal": metallic}))
    return out

def sun_fade(x, direction=(0, 0, 1), amount=.7, kind="ink"):
    """Bleaches the side that faces `direction` (from the surface toward the light). kind: ink = posters go blue and pale,
    paint = pale and chalky, plastic = yellowed. direction=None fades the whole thing."""
    for m in mats(x):
        if m.get("dk_fade"): continue
        m["dk_fade"] = 1
        for p in principled(m):
            def f(g, c):
                k = g.val(amount)
                if direction is not None:
                    d = Vector(direction).normalized(); k = g.sst(-.15, .8, g.dot(g.geo("Normal"), tuple(d))) * amount
                k = k * (.8 + g.noise(g.geo("Position"), 2.3, 2) * .4)
                bw = g.node("ShaderNodeRGBToBW"); g.put(bw.inputs[0], c); L = V(g, bw.outputs[0])
                if kind == "ink": t = g.mixc((.10, .22, .36), (.80, .83, .80), g.sat(L ** .55))
                elif kind == "paint": t = g.mixc((.30, .29, .27), (.78, .76, .70), g.sat(L ** .7))
                else: t = g.mixc(c, (.62, .47, .22), .75, "MULTIPLY")
                return g.mixc(c, t, g.sat(k))
            _wrap(m, p, "Base Color", f)
            if kind == "paint": _wrap(m, p, "Roughness", lambda g, r: g.mx(r, .75))

def water_run(x, top, length=1.6, amount=.7, color=(.085, .052, .028), spacing=.16, wet=0.0, bottom_ring=False):
    """Stains that ran down a wall from height `top` (world z). wet > 0: still running tonight, shiny."""
    def build(g, I):
        P = g.geo("Position"); N = g.geo("Normal"); px, py, pz = g.sep(P); nx, ny, nz = g.sep(N)
        s = py * nx - px * ny                                          # distance along the wall
        drop = I["Top"] - pz; wob = (g.noise(g.vm("MULTIPLY", P, (1, 1, .45)), 2.6, 3, .55) - .5) * .045; tot = None; sheen = None
        for i, (sp, w) in enumerate(((1.0, .30), (2.7, .20), (.37, .42))):
            d, c = g.voro(None, 1.0, dims="1D", w=(s + wob * (1 + i * .6)) / (I["Spacing"] * sp) + i * 31.7); r, r2, r3 = g.sep(c)
            L = I["Length"] * (.12 + r * r * 1.1); f = drop / L
            ww = w * (.35 + r2 * .8) * (1 - g.sat(f) * .55)
            body = g.sst(ww, ww * .25, d) * g.sst(1.0, .55, f) * g.sst(0, .02, drop); edge = g.sst(ww * .34, 0.0, g.abs(d - ww * .70)) * g.sst(1.05, .7, f) * g.sst(0, .02, drop)
            v = (body * .55 + edge * .34) * (.35 + r3 * .8); tot = v if tot is None else g.mx(tot, v)
        grain = g.noise(g.vm("MULTIPLY", P, (1, 1, .18)), 46, 3, .65)
        soak = g.sst(.42 * 1.0, 0.0, drop / I["Length"] + (g.noise(P, 5, 3) - .5) * .35) * .5 * g.sst(0, .01, drop)
        a = g.sat((tot * (.45 + grain * 1.0) + soak * grain) * I["Amount"] * 1.35) * g.sst(.75, .35, g.abs(nz))
        col = g.mixc(I["Color"], (.028, .020, .014), g.sst(.4, .8, tot + grain * .3))
        sh = g.mixs(a, I["Shader"], g.diffuse(col)); sh = g.mixs(g.sat(tot * 2) * I["Wet"] * g.fresnel(1.36), sh, g.glossy((1, 1, 1), .12))
        return {"Shader": ("Shader", sh)}
    t = _group("Run", [("Shader", "Shader", None), ("Top", "Float", 3.0), ("Length", "Float", 1.6), ("Amount", "Float", .7), ("Color", "Color", color), ("Spacing", "Float", .16), ("Wet", "Float", 0.0)], build)
    return [_layer(m, "Run", t, {"Top": top, "Length": length, "Amount": amount, "Color": color, "Spacing": spacing, "Wet": wet}) for m in mats(x)]

def rust(x, amount=.4, moving=False, scale=9.0):
    """Rust that starts in patches and low edges. .2 = pitting on chrome, .5 = blooming through paint, .9 = gone."""
    def build(g, I):
        P = _coord(g, moving); nz = g.sep(g.geo("Normal"))[2]; x, y, z = g.sep(P); q = g.com(x, y, z * .38); n = g.noise(P, I["Scale"], 5, .66, .4) * .55 + g.noise(q, I["Scale"] * 1.6, 4, .6) * .45; f = g.noise(P, I["Scale"] * 11, 3, .7); occ = g.attr("dk_occ")
        k0 = n * .75 + f * .25 + occ * .2 + nz * .03; th = .86 - I["Amount"] * .62; k = g.sst(th, th + .05, k0); halo = g.sst(th - .13, th, k0) * .5
        pits = g.sst(.24, .10, g.voro(P, I["Scale"] * 26)[0]) * g.sst(.40, .62, n) * g.sat(I["Amount"] * 2)
        k = g.sat(k + pits * .8)
        rim = g.sst(th + .10, th + .02, k0); col = g.mixc((.022, .012, .009), (.070, .030, .017), g.sst(.35, .7, f)); col = g.mixc(col, (.21, .085, .030), g.sat(rim * .75 + g.sst(.62, .8, f) * .35))
        sh = g.mixs(halo, I["Shader"], g.diffuse((.120, .055, .026))); sh = g.mixs(k, sh, g.diffuse(col, 1.0, g.bump(f * .7 + n * .5 + k * .6, .0007, .8)))
        return {"Shader": ("Shader", sh)}
    t = _group("Rust" + ("_mov" if moving else ""), [("Shader", "Shader", None), ("Amount", "Float", .4), ("Scale", "Float", 9.0)], build)
    return [_layer(m, "Rust", t, {"Amount": amount, "Scale": scale}) for m in mats(x)]

def peel(x, amount=.4, under=(.52, .50, .46), size=.22, top=None):
    """Paint that let go in plates: bare plaster with a lifted, shaded lip. Add peel_plates() geometry within 5 m of the camera.
    top = world z of the leak: worse near it."""
    def build(g, I):
        P = g.geo("Position"); pz = g.sep(P)[2]; w = g.vm("ADD", P, g.vm("SCALE", g.noise(P, 6, 3, col=True), scale=.09))
        d, c = g.voro(w, 1 / size); e = g.voro(w, 1 / size, "DISTANCE_TO_EDGE"); r = g.sep(c)[0]
        zone = g.noise(P, 1.1, 3, .6) + g.sst(1.2, 0.0, g.abs(I["Top"] - pz)) * .22
        gone = g.sst(.0, .02, zone * .8 + r * .28 - (1.02 - I["Amount"] * .62)); crack = g.sst(.012, .004, e) * g.sst(.0, .12, zone * .8 + r * .2 - (.86 - I["Amount"] * .6))
        k = g.sat(gone); f = g.noise(P, 38, 4, .65)
        pl = g.mixc(I["Under"], g.mixc(I["Under"], (.23, .19, .14), .8), g.sst(.4, .75, f * .5 + zone * .5))
        lip = g.sst(.0, .05, e) * k
        sh = g.mixs(g.mx(k, crack), I["Shader"], g.diffuse(g.mixc(g.mixc(pl, (.03, .025, .02), .75), pl, g.sat(lip + (1 - k) * 0)), 1.0, g.bump(f * .5 - k * 1.2, .0012, .9)))
        return {"Shader": ("Shader", sh)}
    t = _group(f"Peel{int(size*1000)}", [("Shader", "Shader", None), ("Amount", "Float", .4), ("Under", "Color", under), ("Top", "Float", -99.0)], build)
    return [_layer(m, "Peel", t, {"Amount": amount, "Under": under, "Top": -99.0 if top is None else top}) for m in mats(x)]

def grime_floor(x, amount=.6, path_y=None, path_width=3.0):
    """Dry floors: ground-in dirt, scuffs, dull walked path (centre line y = path_y) and glossier edges. Follow with dust()."""
    for m in mats(x):
        if m.get("dk_grime"): continue
        m["dk_grime"] = 1
        def field(g):
            P = g.geo("Position"); px, py, _ = g.sep(P); a = g.noise(P, .55, 4, .6); b = g.noise(P, 14, 4, .68); c = g.noise(g.vm("MULTIPLY", P, (1, 4.5, 1)), 5, 4, .7, 1.5)
            path = g.sst(path_width * .75, path_width * .25, g.abs(py - path_y + (a - .5) * 1.4)) if path_y is not None else g.sst(.4, .65, a)
            scuff = g.sst(.66, .74, c) * path
            return a, b, path, scuff
        for p in principled(m):
            def colr(g, c):
                a, b, path, scuff = field(g); k = g.sat((g.sst(.35, .75, a * .55 + b * .45) * .8 + path * .15) * amount)
                return g.mixc(g.mixc(c, g.mixc(c, (.23, .18, .13), .9, "MULTIPLY"), k), (.03, .027, .025), scuff * amount * .5)
            _wrap(m, p, "Base Color", colr)
            def rgh(g, r):
                a, b, path, scuff = field(g); return g.sat(r + (path * .30 + (b - .4) * .35) * amount)
            _wrap(m, p, "Roughness", rgh)

def glass_foxed(x, amount=.5, edge=.10):
    """Old mirrors and glass: silver gone black from the rim inward, tea-coloured spots, a dull film. Uses the object's bounding box."""
    def build(g, I):
        u, v, w = g.sep(V(g, g.node("ShaderNodeTexCoord").outputs["Generated"])); P = _coord(g, True)
        def e(t): return g.mn(t, 1 - t)
        flat = lambda t: e(t) + g.sst(.499, .5, g.abs(t - .5))         # an axis with no thickness must not count
        n = g.noise(P, 7, 5, .68, .6); f = g.noise(P, 60, 3, .7)
        r = g.mn(e(u) + I["Flat"] * 0, e(w)); r = g.mn(r, 9.0)
        k = g.sst(.0, .5, I["Amount"] * 1.1 - r / I["Edge"] * .55 + (n - .5) * 2.6)
        sp = g.sst(.30, .12, g.voro(P, 34)[0]) * g.sst(.50, .66, n) * I["Amount"]
        film = g.sst(.3, .8, n * .6 + f * .4) * .16 * I["Amount"]
        sh = g.mixs(film, I["Shader"], g.diffuse((.30, .275, .23))); sh = g.mixs(g.sat(sp * .9), sh, g.diffuse((.11, .062, .028)))
        sh = g.mixs(k * .94, sh, g.diffuse(g.mixc((.012, .010, .008), (.075, .055, .036), g.sst(.45, .8, f))))
        return {"Shader": ("Shader", sh)}
    t = _group("Foxed", [("Shader", "Shader", None), ("Amount", "Float", .5), ("Edge", "Float", .10), ("Flat", "Float", 0.0)], build)
    return [_layer(m, "Foxed", t, {"Amount": amount, "Edge": edge}) for m in mats(x)]


# ------------------------------------------------------------------ ready-made materials
def new_mat(name, color, rough=.6, metallic=0.0, spec=.5):
    m = bpy.data.materials.get(name)
    if m: return m
    m = bpy.data.materials.new(name); _nodes(m); _surface(m); p = principled(m)[0]
    p.inputs["Base Color"].default_value = (*color, 1); p.inputs["Roughness"].default_value = rough; p.inputs["Metallic"].default_value = metallic; p.inputs["Specular IOR Level"].default_value = spec
    return m

def dust_mat(color=DUST):
    """Solid dust, for geometry that IS dust (dust_shell, clumps)."""
    m = bpy.data.materials.get("DK_dust_solid")
    if m: return m
    m = bpy.data.materials.new("DK_dust_solid"); t = _nodes(m); t.nodes.clear(); g = G(t); P = g.geo("Position")
    a = g.noise(P, 90, 3, .65); f = g.noise(P, 1400, 2, .75)
    c = g.mixc(color, LINT, g.sst(.42, .75, a * .55 + f * .45)); o = g.node("ShaderNodeOutputMaterial")
    g.put(o.inputs["Surface"], g.diffuse(c, 1.0, g.bump(f * .8 + a, .0006, .8))); return m


# ------------------------------------------------------------------ geometry: dust with real thickness
def dust_shell(objs, thickness=.0016, res=.003, clean=None, name=None, collection=None, zmin=None, seed=0, slope=.55, bounds=None):
    """A real layer of dust, for close-ups: looks straight down on objs, finds the top surface on a grid and lays a soft sheet on it
    that rounds off at every edge and leaves the clean shapes free. Static objects only. Keep it under about 400 x 400 cells."""
    objs = objs if isinstance(objs, (list, tuple)) else [objs]; dg = bpy.context.evaluated_depsgraph_get(); dg.update(); vs, fs = [], []
    for o in objs:
        ev = o.evaluated_get(dg); me = ev.to_mesh(); b = len(vs); vs += [ev.matrix_world @ v.co for v in me.vertices]; fs += [[b + i for i in p.vertices] for p in me.polygons]; ev.to_mesh_clear()
    bvh = BVHTree.FromPolygons(vs, fs); x0, x1 = min(v.x for v in vs), max(v.x for v in vs); y0, y1 = min(v.y for v in vs), max(v.y for v in vs); zt = max(v.z for v in vs) + .01
    if bounds: x0, x1, y0, y1 = max(x0, bounds[0]), min(x1, bounds[1]), max(y0, bounds[2]), min(y1, bounds[3])
    nx, ny = int((x1 - x0) / res) + 2, int((y1 - y0) / res) + 2
    if nx * ny > 400000: s = math.sqrt(nx * ny / 400000); res *= s; nx, ny = int((x1 - x0) / res) + 2, int((y1 - y0) / res) + 2
    H = [[None] * ny for _ in range(nx)]; Nn = [[0.0] * ny for _ in range(nx)]; dn = Vector((0, 0, -1))
    for i in range(nx):
        for j in range(ny):
            h, n, _, _ = bvh.ray_cast(Vector((x0 + i * res, y0 + j * res, zt)), dn)
            if h and abs(n.z) > slope and (zmin is None or h.z > zmin): H[i][j] = h.z; Nn[i][j] = abs(n.z)
    def keepat(x, y):
        k = 1.0
        for s in clean or ():
            w = (mnoise.noise(Vector((x * 130, y * 130, 3))) + .5 * mnoise.noise(Vector((x * 400, y * 400, 7)))) * s["soft"]
            if s["k"] == "ring": d = abs(math.hypot(x - s["c"][0], y - s["c"][1]) - s["r"]) - s["w"] / 2
            elif s["k"] == "disc": d = math.hypot(x - s["c"][0], y - s["c"][1]) - s["r"]
            elif s["k"] == "rect":
                c, n = math.cos(s["rot"]), math.sin(s["rot"]); dx, dy = x - s["c"][0], y - s["c"][1]; d = max(abs(dx * c + dy * n) - s["s"][0] / 2, abs(dy * c - dx * n) - s["s"][1] / 2)
            else:
                ax, ay = s["p"][:2]; ux, uy = s["q"][0] - ax, s["q"][1] - ay; t = min(1, max(0, ((x - ax) * ux + (y - ay) * uy) / (ux * ux + uy * uy + 1e-9))); d = math.hypot(x - ax - t * ux, y - ay - t * uy) - s["w"] / 2
            t = min(1, max(0, (d + w + s["soft"]) / (2 * s["soft"]))); k = min(k, 1 - s["a"] + s["a"] * t * t * (3 - 2 * t))
        return k
    R = 3; verts, faces, idx = [], [], {}
    for i in range(nx):
        for j in range(ny):
            if H[i][j] is None: continue
            miss = 0; tot = 0
            for a in range(-R, R + 1):
                for b in range(-R, R + 1):
                    if a * a + b * b > R * R: continue
                    tot += 1; ii, jj = i + a, j + b
                    if not (0 <= ii < nx and 0 <= jj < ny) or H[ii][jj] is None or abs(H[ii][jj] - H[i][j]) > res * 1.6: miss += 1
            e = max(0, 1 - miss / tot * 2.0); e = math.sqrt(e) if e > 0 else 0; x, y = x0 + i * res, y0 + j * res
            nn = .75 + .5 * mnoise.noise(Vector((x * 21 + seed, y * 21, 0))) + .35 * mnoise.noise(Vector((x * 90, y * 90, seed))) + .22 * mnoise.noise(Vector((x * 330, y * 330, seed)))
            t = thickness * max(0, nn) * e * keepat(x, y); idx[i, j] = len(verts); verts.append((x, y, H[i][j] + t - .00012 * (t < thickness * .12) - .00002))
    for (i, j), a in idx.items():
        q = [idx.get((i + 1, j)), idx.get((i + 1, j + 1)), idx.get((i, j + 1))]
        if None in q: continue
        z = [verts[k][2] for k in (a, *q)]
        if max(z) - min(z) < res * 2.5: faces.append((a, *q))
    me = bpy.data.meshes.new(name or f"DECAY_dust_{objs[0].name}"); me.from_pydata(verts, [], faces); me.polygons.foreach_set("use_smooth", [True] * len(faces)); me.materials.append(dust_mat())
    ob = bpy.data.objects.new(me.name, me); (collection or bpy.context.scene.collection).objects.link(ob); return ob


def peel_plates(origin, u, v, n=40, size=(.02, .10), paint=(.62, .42, .34), back=(.70, .67, .60), seed=0, collection=None, scar=(.50, .47, .42)):
    """Curled paint plates with real geometry on a wall patch. origin = lower left corner, u and v = the patch's side vectors (metres, u x v = away from
    the wall). Each plate is still glued along its top and curls outward and down; under it is a bare scar."""
    rnd = random.Random(seed); o, u, v = Vector(origin), Vector(u), Vector(v); nrm = u.cross(v).normalized(); uu, vv = u.normalized(), v.normalized(); vs, fs, mi = [], [], []; R = 9
    for k in range(n):
        s = size[0] * (size[1] / size[0]) ** (rnd.random() ** 1.6); c = o + u * rnd.random() + v * rnd.random(); asp = rnd.uniform(.6, 1.5); curl = rnd.uniform(.8, 3.4); ph = rnd.uniform(-.9, .9); a = rnd.uniform(0, 9)
        prof = [1 + .30 * mnoise.noise(Vector((math.cos(2 * math.pi * i / 28) * 1.7 + a, math.sin(2 * math.pi * i / 28) * 1.7, k * 3.1))) * 1.6 for i in range(28)]
        def rad(t): f = (t / (2 * math.pi) % 1) * 28; i = int(f); return prof[i % 28] * (1 - f + i) + prof[(i + 1) % 28] * (f - i)
        for part in (0, 1):                                            # 0 scar flat on the wall, 1 the plate
            b = len(vs); grid = {}
            for i in range(R + 1):
                for j in range(28 if i else 1):
                    t = 2 * math.pi * j / 28; r = i / R * rad(t) * s * .5 * (1.10 if part == 0 else 1); x, y = r * math.cos(t) * asp, r * math.sin(t); z = .0004
                    if part:
                        cx = x * math.cos(ph) - y * math.sin(ph); cy = x * math.sin(ph) + y * math.cos(ph); top = s * .5; d = max(0, (top - cy)) / s   # 0 at the glued top
                        ang = curl * d ** 1.5; rr = s / max(curl, .2); down = top - rr * math.sin(ang) if ang < 2.8 else top - rr * math.sin(2.8); out = rr * (1 - math.cos(min(ang, 2.8))) * .8
                        x, y, z = cx, down, .0008 + out
                    grid[i, j] = len(vs); vs.append(c + uu * x + vv * y + nrm * z)
            for i in range(R):
                for j in range(28):
                    a1, b1 = grid[i + 1, j], grid[i + 1, (j + 1) % 28]
                    fs.append((grid[0, 0], a1, b1) if i == 0 else (grid[i, j], a1, b1, grid[i, (j + 1) % 28])); mi.append(part)
    me = bpy.data.meshes.new("DECAY_peel"); me.from_pydata(vs, [], fs); me.materials.append(new_mat("DK_scar", scar, .95))
    m = bpy.data.materials.get("DK_plate_%02x%02x%02x" % tuple(int(c * 255) for c in paint))
    if m is None:
        m = bpy.data.materials.new("DK_plate_%02x%02x%02x" % tuple(int(c * 255) for c in paint)); t = _nodes(m); t.nodes.clear(); g = G(t); f = g.noise(g.geo("Position"), 45, 3, .6)
        g.put(g.node("ShaderNodeOutputMaterial").inputs[0], g.diffuse(g.mixc(g.mixc(paint, g.mixc(paint, (.3, .24, .17), .7, "MULTIPLY"), f), back, g.geo("Backfacing")), 1.0))
    me.materials.append(m); me.polygons.foreach_set("material_index", mi); me.polygons.foreach_set("use_smooth", [True] * len(fs))
    ob = bpy.data.objects.new("DECAY_peel", me); mod = ob.modifiers.new("t", "SOLIDIFY"); mod.thickness = .0004; mod.offset = 0; (collection or bpy.context.scene.collection).objects.link(ob); return ob
