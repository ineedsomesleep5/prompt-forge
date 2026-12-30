"""NEON KIT for CLOSING TIME (seat SHOPS). Real-looking glass tube neon, made in code.

    import sys; sys.path.insert(0, r"{{FOLDER}}/common")
    import ct, neon
    M  = neon.plane(origin=(45.6, 2.9, 5.0), right=(0, 1, 0), up=(0, 0, 1))      # sign plane in world: local x right, y up, z to the viewer
    ob = neon.sign("TABLE_palm_trunk", runs, "pink", "palm.trunk", coll, M, r=0.0075, lift=0.045)

runs    = list of runs. One run = one glass unit with an electrode at each end = list of strokes. A stroke = list of (x, y) or (x, y, z)
          points in metres in the sign plane (z is added to lift). Between two strokes of one run the tube dives back and is painted black.
colours = neon.COLOURS (pink magenta red orange amber yellow green teal turquoise cyan blue violet white warmwhite)
result  = the lit tube object, tagged with ct.tag_lamp(ob, ev, 'neon', power). A second object <name>_hw holds black returns, electrodes, boots,
          standoffs. dead=True gives an untagged burnt-out tube. One object per thing that switches on by itself (each frond = one call).
helpers = arc(), circle(), fillet(), smooth(), text(), wave(), cable(), transformer(), Geo (fast mesh builder)
Example: python tools/bl.py script SHOPS common/neon.py   renders seats/SHOPS/test/neon_example.png
"""
import sys, math, random
import numpy as np
sys.path.insert(0, r"{{FOLDER}}/common")
import bpy
from mathutils import Matrix, Vector
import ct

# name: (core colour, rim colour) linear RGB. Core is what the hot middle shows, rim is the saturated edge.
COLOURS = {
    "red": ((1.0, .085, .03), (1.0, .012, .003)), "orange": ((1.0, .22, .035), (1.0, .085, .005)), "amber": ((1.0, .42, .07), (1.0, .20, .008)),
    "yellow": ((1.0, .70, .12), (1.0, .46, .02)), "green": ((.13, 1.0, .15), (.012, .80, .045)), "teal": ((.06, 1.0, .52), (.005, .68, .30)),
    "turquoise": ((.035, .88, .68), (.003, .55, .42)), "cyan": ((.045, .56, 1.0), (.004, .30, 1.0)), "blue": ((.07, .19, 1.0), (.008, .04, 1.0)),
    "violet": ((.40, .10, 1.0), (.17, .012, 1.0)), "magenta": ((1.0, .085, .50), (1.0, .008, .26)), "pink": ((1.0, .19, .32), (1.0, .045, .12)),
    "white": ((.90, .97, 1.0), (.62, .80, 1.0)), "warmwhite": ((1.0, .74, .45), (1.0, .48, .20))}
GAIN = 3.4        # emission of the core at lit = 1 (LIGHT: neon keeps its colour between 2.5 and 4)

# ============================================================ mesh builder
class Geo:
    """fast mesh accumulator: add(V, F, mat) with V (n,3) and F (k,3|4|m) index arrays"""
    def __init__(s): s.V, s.F, s.n = [], [], 0
    def add(s, V, F, mat=0, uv=None, smooth=False, M=None, a=0.0):
        V = np.asarray(V, float).reshape(-1, 3)
        if M is not None: M = np.array(M); V = V @ M[:3, :3].T + M[:3, 3]
        F = np.asarray(F, int); F = F.reshape(1, -1) if F.ndim == 1 else F
        s.V.append((V, np.broadcast_to(np.asarray(a, float), (len(V),)))); s.F.append((F + s.n, mat, None if uv is None else np.asarray(uv, float).reshape(-1, 2), smooth)); s.n += len(V)
        return s
    def merge(s, g, M=None, matmap=None):
        for (V, a) in g.V:
            if M is not None: m = np.array(M); V = V @ m[:3, :3].T + m[:3, 3]
            s.V.append((V, a))
        for F, mat, uv, sm in g.F: s.F.append((F + s.n, matmap[mat] if matmap else mat, uv, sm))
        s.n += g.n; return s
    def mesh(s, name, mats):
        me = bpy.data.meshes.new(name); V = np.concatenate([v for v, _ in s.V]) if s.V else np.zeros((0, 3)); A = np.concatenate([a for _, a in s.V]) if s.V else np.zeros(0)
        me.vertices.add(len(V)); me.vertices.foreach_set("co", V.astype(np.float32).ravel())
        loops, starts, mi, sm, uv, p, any_uv = [], [], [], [], [], 0, any(u is not None for _, _, u, _ in s.F)
        for F, mat, u, smo in s.F:
            k, m = F.shape; loops.append(F.ravel()); starts.append(p + np.arange(k) * m); p += k * m; mi.append(np.full(k, mat)); sm.append(np.full(k, smo))
            if any_uv: uv.append(u if u is not None else np.zeros((k * m, 2)))
        if p:
            me.loops.add(p); me.loops.foreach_set("vertex_index", np.concatenate(loops).astype(np.int32))
            st = np.concatenate(starts).astype(np.int32); me.polygons.add(len(st)); me.polygons.foreach_set("loop_start", st)
            me.polygons.foreach_set("material_index", np.concatenate(mi).astype(np.int32)); me.polygons.foreach_set("use_smooth", np.concatenate(sm).astype(bool))
            if any_uv: me.uv_layers.new(name="UVMap").data.foreach_set("uv", np.concatenate(uv).astype(np.float32).ravel())
        if A.any(): me.attributes.new("nt", "FLOAT", "POINT").data.foreach_set("value", A.astype(np.float32))
        for m in mats: me.materials.append(m)
        me.update(calc_edges=True); me.validate(); return me
    def obj(s, name, coll, mats, M=None):
        ob = bpy.data.objects.new(name, s.mesh(name, mats)); coll.objects.link(ob)
        if M is not None: ob.matrix_world = Matrix(M)
        return ob

def plane(origin, right, up):
    """matrix of a sign plane: local x = right, y = up, z = out of the sign toward the viewer"""
    r = Vector(right).normalized(); u = Vector(up); u = (u - r * u.dot(r)).normalized(); n = r.cross(u); M = Matrix((r, u, n)).transposed().to_4x4(); M.translation = Vector(origin); return M

def cbox(sx, sy, sz, b=0.003):
    """chamfered box centred on the origin -> V, [F4, F3]"""
    h = np.array([sx, sy, sz]) / 2; b = min(b, h.min() * .9); V = []; idx = {}
    for i, S in enumerate([(a, c, d) for a in (-1, 1) for c in (-1, 1) for d in (-1, 1)]):
        for ax in range(3):
            p = h - b; p[ax] = h[ax]; idx[(S, ax)] = len(V); V.append(p * np.array(S))
    Q, T = [], []
    def quad(ids, n):
        P = np.array([V[i] for i in ids]); c = np.cross(P[1] - P[0], P[2] - P[1]); Q.append(ids if np.dot(c, n) > 0 else ids[::-1])
    for ax in range(3):
        u, w = [k for k in range(3) if k != ax]
        for s in (-1, 1):
            ids = []
            for a, c in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
                S = [0, 0, 0]; S[ax], S[u], S[w] = s, a, c; ids.append(idx[(tuple(S), ax)])
            n = np.zeros(3); n[ax] = s; quad(ids, n)
            for t in (-1, 1):      # edges between +-u and +-w faces, along ax
                A, B = [0] * 3, [0] * 3; A[ax], A[u], A[w] = -1, s, t; B[ax], B[u], B[w] = 1, s, t; A, B = tuple(A), tuple(B)
                n = np.zeros(3); n[u], n[w] = s, t; quad([idx[(A, u)], idx[(B, u)], idx[(B, w)], idx[(A, w)]], n)
    for S in [(a, c, d) for a in (-1, 1) for c in (-1, 1) for d in (-1, 1)]:
        ids = [idx[(S, k)] for k in range(3)]; P = np.array([V[i] for i in ids]); T.append(ids if np.dot(np.cross(P[1] - P[0], P[2] - P[1]), S) > 0 else ids[::-1])
    return np.array(V), np.array(Q), np.array(T)
def add_box(g, c, s, mat=0, b=0.003, M=None, rot=None):
    """chamfered box with centre c, size s"""
    V, Q, T = cbox(*s, b)
    if rot is not None: V = V @ np.array(rot.to_matrix() if hasattr(rot, "to_matrix") else rot)[:3, :3].T
    V = V + np.array(c); n = g.n; g.add(V, Q, mat, M=M); g.F.append((T + n, mat, None, False)); return g

def frames(P, up=None):
    """parallel transport frames along a polyline"""
    P = np.asarray(P, float); T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1)[:, None] + 1e-12
    a = np.array([0, 0, 1.0]) if up is None else np.array(up, float)
    if abs(np.dot(a, T[0])) > .95: a = np.array([1.0, 0, 0])
    N = np.zeros_like(P); N[0] = a - T[0] * np.dot(a, T[0]); N[0] /= np.linalg.norm(N[0])
    for i in range(1, len(P)):
        n = N[i - 1] - T[i] * np.dot(N[i - 1], T[i]); N[i] = n / (np.linalg.norm(n) + 1e-12)
    return T, N, np.cross(T, N)
def sweep(g, P, r, mat=0, sides=8, caps=True, a=0.0, smooth=True, M=None):
    """round tube along P. r scalar or per point, a = per point value stored in the vertex attribute 'nt'"""
    P = np.asarray(P, float); keep = np.r_[True, np.linalg.norm(np.diff(P, axis=0), axis=1) > 1e-6]; P = P[keep]; n = len(P)
    if n < 2: return g
    r = np.broadcast_to(np.asarray(r, float), (len(keep),))[keep]; a = np.broadcast_to(np.asarray(a, float), (len(keep),))[keep]; _, N, B = frames(P)
    t = np.arange(sides) * 2 * np.pi / sides; V = P[:, None] + r[:, None, None] * (np.cos(t)[None, :, None] * N[:, None] + np.sin(t)[None, :, None] * B[:, None])
    i = np.arange(n - 1)[:, None] * sides; j = np.arange(sides)[None]; k = (j + 1) % sides
    F = np.stack([i + j, i + k, i + k + sides, i + j + sides], -1).reshape(-1, 4)
    n0 = g.n; g.add(V.reshape(-1, 3), F, mat, smooth=smooth, M=M, a=np.repeat(a, sides))
    if caps: g.F.append((np.arange(sides)[None, ::-1] + n0, mat, None, False)); g.F.append((np.arange(sides)[None] + n0 + (n - 1) * sides, mat, None, False))
    return g
def lathe(g, prof, mat=0, sides=16, M=None, smooth=True):
    """profile [(r, z), ...] turned round z"""
    p = np.asarray(prof, float); t = np.arange(sides) * 2 * np.pi / sides
    V = np.stack([p[:, 0:1] * np.cos(t), p[:, 0:1] * np.sin(t), np.repeat(p[:, 1:2], sides, 1)], -1); i = np.arange(len(p) - 1)[:, None] * sides; j = np.arange(sides)[None]; k = (j + 1) % sides
    return g.add(V.reshape(-1, 3), np.stack([i + j, i + k, i + k + sides, i + j + sides], -1).reshape(-1, 4), mat, smooth=smooth, M=M)

# ============================================================ 2D paths
def arc(cx, cy, rx, ry=None, a0=0, a1=360, n=None):
    """arc in degrees, counter-clockwise if a1 > a0"""
    ry = rx if ry is None else ry; n = n or max(6, int(abs(a1 - a0) / 9)); t = np.radians(np.linspace(a0, a1, n + 1)); return np.stack([cx + rx * np.cos(t), cy + ry * np.sin(t)], 1)
def circle(cx, cy, r, ry=None, gap=5, start=-90):
    """open ring with a small gap where the two electrodes sit, the way real rings are bent"""
    return arc(cx, cy, r, ry, start + gap, start + 360 - gap)
def to3(P):
    P = np.asarray(P, float); return np.c_[P, np.zeros(len(P))] if P.shape[1] == 2 else P
def fillet(P, R=0.018, n=5):
    """round the corners of a polyline: glass can't be bent to a point"""
    P = to3(P); out = [P[0]]
    for i in range(1, len(P) - 1):
        a, b, c = P[i - 1], P[i], P[i + 1]; u, v = a - b, c - b; lu, lv = np.linalg.norm(u), np.linalg.norm(v)
        if lu < 1e-9 or lv < 1e-9: continue
        u, v = u / lu, v / lv; ang = math.acos(max(-1, min(1, float(np.dot(u, v)))))
        if ang > math.radians(158): out.append(b); continue
        d = min(R / math.tan(ang / 2) if ang > .05 else 9, lu * .48, lv * .48); p, q = b + u * d, b + v * d
        for s in np.linspace(0, 1, n + 1): out.append((1 - s) ** 2 * p + 2 * s * (1 - s) * b + s * s * q)
    out.append(P[-1]); return np.array(out)
def smooth(P, step=0.012):
    """Catmull-Rom through the points, resampled about every step metres"""
    P = to3(P); Q = np.vstack([2 * P[0] - P[1], P, 2 * P[-1] - P[-2]]); out = []
    for i in range(1, len(Q) - 2):
        p0, p1, p2, p3 = Q[i - 1:i + 3]; n = max(1, int(np.linalg.norm(p2 - p1) / step)); s = np.linspace(0, 1, n, endpoint=False)[:, None]
        out.append(.5 * (2 * p1 + (p2 - p0) * s + (2 * p0 - 5 * p1 + 4 * p2 - p3) * s ** 2 + (3 * p1 - p0 - 3 * p2 + p3) * s ** 3))
    return np.vstack(out + [P[-1:]])
def wave(x0, x1, y, amp, period, phase=0.0, n=None):
    x = np.linspace(x0, x1, n or int(abs(x1 - x0) / period * 14)); return np.stack([x, y + amp * np.sin(2 * np.pi * x / period + phase)], 1)
def length(P): return float(np.linalg.norm(np.diff(to3(P), axis=0), axis=1).sum())
def resample(P, step):
    P = to3(P); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; n = max(2, int(s[-1] / step) + 1); t = np.linspace(0, s[-1], n); return np.stack([np.interp(t, s, P[:, k]) for k in range(3)], 1)

# single-stroke geometric capitals on cap height 1: letter -> (width, [strokes])
def _L():
    A = arc
    return {
    "A": (.80, [[(0, 0), (.40, 1), (.80, 0)], [(.14, .33), (.66, .33)]]),
    "B": (.66, [np.vstack([[(0, 0), (0, 1), (.36, 1)], A(.36, .76, .24, .24, 90, -90), [(.10, .52)]]), np.vstack([[(.36, .52)], A(.38, .26, .28, .26, 90, -90), [(.05, 0)]])]),
    "C": (.86, [A(.48, .5, .48, .5, 48, 312)]), "D": (.80, [np.vstack([[(0, .06), (0, 1), (.30, 1)], A(.30, .5, .50, .5, 90, -90), [(.05, 0)]])]),
    "E": (.58, [[(.58, 1), (0, 1), (0, 0), (.58, 0)], [(.07, .52), (.50, .52)]]), "F": (.56, [[(.56, 1), (0, 1), (0, 0)], [(.07, .52), (.46, .52)]]),
    "G": (.92, [np.vstack([A(.50, .5, .50, .5, 45, 330), [(.93, .46), (.56, .46)]])]), "H": (.74, [[(0, 0), (0, 1)], [(.74, 1), (.74, 0)], [(.07, .5), (.67, .5)]]),
    "I": (.0, [[(0, 0), (0, 1)]]), "J": (.50, [np.vstack([[(.50, 1), (.50, .26)], A(.25, .25, .25, .25, 0, -165)])]), "K": (.68, [[(0, 0), (0, 1)], [(.64, 1), (.08, .46), (.68, 0)]]),
    "L": (.54, [[(0, 1), (0, 0), (.54, 0)]]), "M": (.92, [[(0, 0), (.08, 1), (.46, .22), (.84, 1), (.92, 0)]]), "N": (.76, [[(0, 0), (0, 1), (.76, 0), (.76, 1)]]),
    "O": (1.0, [A(.5, .5, .5, .5, -86, 266)]), "P": (.64, [np.vstack([[(0, 0), (0, 1), (.36, 1)], A(.36, .74, .28, .26, 90, -90), [(.07, .48)]])]),
    "Q": (1.0, [A(.5, .5, .5, .5, -40, 312), [(.60, .30), (.98, -.06)]]), "R": (.66, [np.vstack([[(0, 0), (0, 1), (.36, 1)], A(.36, .75, .27, .25, 90, -90), [(.07, .50)]]), [(.30, .43), (.66, 0)]]),
    "S": (.62, [np.vstack([A(.32, .745, .28, .255, 35, 180), A(.32, .745, .28, .245, 180, 262)[1:], A(.32, .26, .30, .26, 78, -148)[0:]])]),
    "T": (.72, [[(0, 1), (.72, 1)], [(.36, .93), (.36, 0)]]), "U": (.74, [np.vstack([[(0, 1), (0, .37)], A(.37, .37, .37, .37, 180, 360), [(.74, 1)]])]),
    "V": (.78, [[(0, 1), (.39, 0), (.78, 1)]]), "W": (1.10, [[(0, 1), (.28, 0), (.55, .82), (.82, 0), (1.10, 1)]]), "X": (.74, [[(0, 1), (.74, 0)], [(.74, 1), (.42, .57)], [(.32, .43), (0, 0)]]),
    "Y": (.74, [[(0, 1), (.37, .48), (.74, 1)], [(.37, .41), (.37, 0)]]), "Z": (.68, [[(0, 1), (.68, 1), (0, 0), (.68, 0)]]), " ": (.34, []),
    "&": (.80, [np.vstack([[(.78, .40)], A(.34, .27, .33, .27, -10, -195), [(.42, .62)], A(.32, .80, .19, .19, -35, 200), [(.80, 0)]])])}
GLYPH = _L()
def text(s, h=0.4, gap=0.26, x=0.0, y=0.0, center=False, R=None):
    """capitals as strokes: returns [(letter, [strokes])] in metres; h = cap height, gap between letters in cap heights"""
    out, cx = [], 0.0; R = 0.045 * h if R is None else R
    for ch in s:
        w, st = GLYPH[ch]; out.append((ch, [np.asarray(p, float) * h + (cx, 0) for p in st])); cx += (w + (gap if ch != " " else .12)) * h
    dx = x - (cx - gap * h) / 2 if center else x
    return [(ch, [fillet(p + (dx, y), R) for p in st]) for ch, st in out if st]

# ============================================================ materials
def _nt(name):
    m = bpy.data.materials.get(name)
    if m: return m, None
    m = bpy.data.materials.new(name); m.use_nodes = True; m.node_tree.nodes.clear(); return m, m.node_tree
def _N(nt, kind, **k):
    n = nt.nodes.new("ShaderNode" + kind); inp = {}
    for a, v in k.items():
        if a[0] == "i" and a[1:].isdigit(): n.inputs[int(a[1:])].default_value = v
        elif hasattr(n, a): setattr(n, a, v)
        else: n.inputs[a.replace("_", " ")].default_value = v
    return n
def _math(nt, op, a, b=None, c=None):
    n = nt.nodes.new("ShaderNodeMath"); n.operation = op
    for i, v in enumerate((a, b, c)):
        if v is None: continue
        if isinstance(v, (int, float)): n.inputs[i].default_value = v
        else: nt.links.new(v, n.inputs[i])
    return n.outputs[0]
def dust_fac(nt, amount=1.0, scale=35.0):
    """0..1: dust lying on faces that look up"""
    g = _N(nt, "NewGeometry"); s = _N(nt, "SeparateXYZ"); nt.links.new(g.outputs["Normal"], s.inputs[0]); n = _N(nt, "TexNoise", Scale=scale, Detail=2.0); nt.links.new(g.outputs["Position"], n.inputs["Vector"])
    a = _math(nt, "ADD", s.outputs[2], _math(nt, "MULTIPLY_ADD", n.outputs[0], .7, -.35)); m = _N(nt, "MapRange", interpolation_type="SMOOTHSTEP"); nt.links.new(a, m.inputs[0]); m.inputs[1].default_value = .35; m.inputs[2].default_value = .85
    return _math(nt, "MULTIPLY", m.outputs[0], amount)
def mat_tube(colour="pink", dead=False):
    m, nt = _nt(f"NEON_{colour}{'_dead' if dead else ''}")
    if not nt: return m
    core, rim = COLOURS[colour]; L = nt.links.new; out = _N(nt, "OutputMaterial"); p = _N(nt, "BsdfPrincipled", Roughness=.09); L(p.outputs[0], out.inputs[0])
    lw = _N(nt, "LayerWeight", Blend=.5); f = lw.outputs["Facing"]; at = _N(nt, "Attribute", attribute_name="nt"); d = dust_fac(nt, .75, 60)
    base = _N(nt, "MixRGB"); base.inputs[1].default_value = (.56, .55, .50, 1) if not dead else (.30, .27, .23, 1); base.inputs[2].default_value = (.30, .27, .22, 1); L(d, base.inputs[0]); L(base.outputs[0], p.inputs["Base Color"])
    L(_math(nt, "MULTIPLY_ADD", d, .75, .09), p.inputs["Roughness"]); p.inputs["Coat Weight"].default_value = .3; p.inputs["Coat Roughness"].default_value = .05
    if not dead:
        mx = _N(nt, "MixRGB"); mx.inputs[1].default_value = (*core, 1); mx.inputs[2].default_value = (*rim, 1); rm = _N(nt, "MapRange", interpolation_type="SMOOTHSTEP"); L(f, rm.inputs[0]); rm.inputs[1].default_value = .10; rm.inputs[2].default_value = .72; L(rm.outputs[0], mx.inputs[0])
        L(mx.outputs[0], p.inputs["Emission Color"]); lit = ct.lit_node(nt)
        k = _math(nt, "MULTIPLY_ADD", rm.outputs[0], -.62, 1.0)                                  # rim is dimmer: glass wall without gas
        k = _math(nt, "MULTIPLY", k, _math(nt, "SUBTRACT", 1.0, _math(nt, "MULTIPLY", at.outputs["Fac"], .85)))   # blackened glass near the electrodes
        k = _math(nt, "MULTIPLY", k, _math(nt, "SUBTRACT", 1.0, _math(nt, "MULTIPLY", d, .75)))                    # dust on top
        L(_math(nt, "MULTIPLY", _math(nt, "MULTIPLY", k, GAIN), lit.outputs["Fac"]), p.inputs["Emission Strength"])
    m.diffuse_color = (*rim, 1); return m
def mat_plain(name, rgb, rough=.5, metal=0.0, dust=.6, bump=0.0):
    m, nt = _nt(name)
    if not nt: return m
    L = nt.links.new; out = _N(nt, "OutputMaterial"); p = _N(nt, "BsdfPrincipled", Metallic=metal); L(p.outputs[0], out.inputs[0]); d = dust_fac(nt, dust, 28); g = _N(nt, "NewGeometry")
    n = _N(nt, "TexNoise", Scale=11.0, Detail=4.0, Roughness=.62); L(g.outputs["Position"], n.inputs["Vector"])
    v = _N(nt, "MixRGB"); v.inputs[1].default_value = (*[c * .62 for c in rgb], 1); v.inputs[2].default_value = (*[min(1, c * 1.25) for c in rgb], 1); L(n.outputs[0], v.inputs[0])
    mx = _N(nt, "MixRGB"); L(d, mx.inputs[0]); L(v.outputs[0], mx.inputs[1]); mx.inputs[2].default_value = (.33, .29, .235, 1); L(mx.outputs[0], p.inputs["Base Color"])
    r = _math(nt, "ADD", _math(nt, "MULTIPLY_ADD", n.outputs[0], .3, rough - .15), _math(nt, "MULTIPLY", d, .6)); L(r, p.inputs["Roughness"]); m.diffuse_color = (*rgb, 1); return m
def hw_mats():
    return [mat_plain("NEON_blackout", (.012, .012, .013), .32, 0, .5), mat_plain("NEON_boot", (.035, .034, .036), .6, 0, .7), mat_plain("NEON_steel", (.42, .40, .37), .38, 1, .6),
            mat_plain("NEON_gto", (.42, .39, .31), .45, 0, .7), mat_plain("NEON_glasspost", (.46, .48, .46), .12, 0, .5), mat_plain("NEON_box", (.16, .17, .165), .45, .3, .9)]

# ============================================================ the sign
def sign(name, runs, colour, ev, coll, M=None, r=0.0075, lift=0.045, dead=False, power=1.0, black=0.024, sides=10, post_every=0.26, step=0.012, boots=True, seed=0, posts=True, hw=True, back=0.0):
    """one switching unit of neon. See the module text. black = how far the painted returns sit behind the lit tube; back = z of the backing the hardware stands on"""
    rnd = random.Random(f"{name}{seed}"); g, h = Geo(), Geo(); M = Matrix(M) if M is not None else Matrix()
    for run in runs:
        run = [run] if np.ndim(run[0][0]) == 0 else run                     # a run may be given as a single stroke
        S = [resample(to3(p), step) + (0, 0, lift) for p in run]
        for i, P in enumerate(S):
            n = len(P); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; tot = s[-1]; P = P.copy()
            ph = [rnd.random() * 6.3 for _ in range(4)]; w = np.clip(np.minimum(s, tot - s) / .05, 0, 1); T0 = np.gradient(P, axis=0); T0 /= np.linalg.norm(T0, axis=1)[:, None] + 1e-9
            P[:, 2] += .0014 * np.sin(s * 9 + ph[0]); off = w * (.0011 * np.sin(s * 14 + ph[1]) + .0007 * np.sin(s * 37 + ph[2])); P[:, 0] -= T0[:, 1] * off; P[:, 1] += T0[:, 0] * off      # hand-bent: never straight
            a = np.zeros(n)
            if i == 0: a += np.exp(-s / .035)
            if i == len(S) - 1: a += np.exp(-(tot - s) / .035)
            sweep(g, P, r * (1 + .03 * np.sin(s * 23 + i)), 0, sides, True, np.clip(a, 0, 1))
            if posts and hw:                                               # glass posts with a wire clip
                k = max(1, int(tot / post_every));
                for q in (np.arange(k) + .5) / k * tot + [rnd.uniform(-.03, .03) for _ in range(k)]:
                    j = int(np.clip(np.searchsorted(s, q), 1, n - 1)); c = P[j]; T = P[j] - P[j - 1]; T /= np.linalg.norm(T) + 1e-9
                    if c[2] - back < .012: continue
                    lathe(h, [(.0001, 0), (.010, 0), (.010, .003), (.0045, .005), (.0035, .008), (.0032, c[2] - back - r * 1.1), (.0055, c[2] - back - r * .9), (.0001, c[2] - back - r * .85)], 4, 8, Matrix.Translation((c[0], c[1], back)))
                    o = np.array([-T[1], T[0], 0]); w = np.linspace(-2.2, 2.2, 9); ring = [c + o * math.sin(x) * r * 1.13 + np.array([0, 0, 1]) * math.cos(x) * r * 1.13 for x in w]; sweep(h, ring, .0009, 2, 4)
            nxt = S[i + 1][0] if i + 1 < len(S) else None
            if hw and nxt is not None:                                    # painted return to the next stroke
                e, d0 = P[-1], P[-1] - P[-2]; d0 /= np.linalg.norm(d0); d1 = S[i + 1][1] - nxt; d1 /= np.linalg.norm(d1); z = np.array([0, 0, -black])
                path = fillet([e, e + d0 * r * 1.6, e + d0 * r * 2.0 + z, nxt - d1 * r * 2.0 + z, nxt - d1 * r * 1.6, nxt], r * 1.8, 4); sweep(h, resample(path, .008), r * 1.02, 0, 8)
        if hw:                                                            # electrodes: tube turns back into the wall
            for P, sgn in ((S[0], 0), (S[-1], -1)):
                e = P[0] if sgn == 0 else P[-1]; d = (P[0] - P[1]) if sgn == 0 else (P[-1] - P[-2]); d /= np.linalg.norm(d); dep = e[2] - back
                q = fillet([e, e + d * r * 2.2, e + d * r * 2.6 + (0, 0, -dep * .35), e + d * r * 2.6 + (0, 0, -dep)], r * 2, 5); sweep(h, resample(q, .006), r * 1.02, 0, 8)
                if boots: lathe(h, [(r * 1.02, dep * .55), (r * 1.55, dep * .52), (r * 1.7, dep * .30), (r * 1.7, .004), (r * 2.4, .003), (r * 2.4, 0)], 1, 10, Matrix.Translation((*(q[-1][:2]), back)))
    ob = g.obj(name, coll, [mat_tube(colour, dead)], M); ob["ct_colour"] = colour; ob["neon_len"] = float(sum(length(p) for run in runs for p in ([run] if np.ndim(run[0][0]) == 0 else run)))
    ob["ct_rgb"] = [round(.55 * a + .45 * b, 4) for a, b in zip(*COLOURS[colour])]
    ob["ct_fate"] = "dead" if dead else "ok"
    if dead: ob["lit"] = 0.0
    else: ct.tag_lamp(ob, ev, "neon", power)
    if hw and h.n: h.obj(name + "_hw", coll, hw_mats(), M)
    return ob

def sag(a, b, drop=0.08, n=16):
    """a cable between two points that hangs"""
    a, b = np.array(a, float), np.array(b, float); u = np.linspace(0, 1, n)[:, None]; P = a + (b - a) * u; P[:, 2] -= (4 * drop * u * (1 - u))[:, 0]; return P
def cable(name, P, coll, r=0.0035, mat=None, sides=6):
    g = Geo(); sweep(g, P, r, 0, sides); return g.obj(name, coll, [mat or hw_mats()[3]])
def transformer(name, coll, M, size=(.26, .115, .10), leads=()):
    """steel transformer box lying on local z = 0, local x long side. leads: world points the high-voltage cables run to"""
    g = Geo(); x, y, z = size; add_box(g, (0, 0, z / 2 + .006), (x, y, z), 5, .004); add_box(g, (0, 0, .003), (x + .07, y * .7, .005), 2, .001)
    for s in (-1, 1):
        lathe(g, [(.019, 0), (.019, .012), (.012, .016), (.012, .032), (.006, .036), (.0001, .036)], 4, 12, Matrix.Translation((s * (x / 2 - .05), y * .1, z + .006))); add_box(g, (s * (x / 2 + .022), 0, .008), (.012, .012, .006), 2, .002)
    add_box(g, (0, -y / 2 - .001, z * .55), (x * .5, .002, z * .55), 2, .0005); ob = g.obj(name, coll, hw_mats(), M); M = Matrix(M)
    for i, p in enumerate(leads):
        a = M @ Vector(((-1) ** i * (x / 2 - .05), y * .1, z + .04)); cable(f"{name}_gto{i}", sag(a, p, .05), coll, .0042)
    return ob

# ============================================================ example
if __name__ == "__main__":
    s = ct.reset(); C = ct.coll("NEON_EX"); test = ct.ROOT + "/seats/SHOPS/test"; import os; os.makedirs(test, exist_ok=True)
    wall = ct.box("wall", (-1.2, 1.2), (0, .1), (0, 1.6), C, mat_plain("ex_wall", (.05, .055, .075), .5)); M = plane((0, 0, .8), (1, 0, 0), (0, 0, 1))
    L = text("ORBIT", .30, y=.20, center=True)
    for i, (ch, st) in enumerate(L): sign(f"EX_{ch}{i}", [st], "cyan", "ALWAYS", C, M, r=.0075, dead=(i == 3))
    for i, (ch, st) in enumerate(text("OPEN", .22, y=-.28, center=True)): sign(f"EX2_{ch}{i}", [st], ["magenta", "orange", "green", "violet"][i], "ALWAYS", C, M, r=.0065)
    sign("EX_ring", [circle(-.92, .2, .15), circle(-.92, .2, .10)], "turquoise", "ALWAYS", C, M); sign("EX_wave", [[smooth(np.c_[wave(-.9, .9, -.46, .03, .3), ])]], "pink", "ALWAYS", C, M)
    off = sign("EX_off", [circle(.92, .2, .15), circle(.92, .2, .10)], "green", "ALWAYS", C, M); off["lit"] = 0.0
    transformer("EX_tr", C, Matrix.Translation((.9, -.06, .0)), leads=[(.92, -.01, .85), (.6, -.01, .5)])
    cd = bpy.data.cameras.new("c"); cam = bpy.data.objects.new("c", cd); C.objects.link(cam); cam.location = (.25, -2.6, 1.0); cam.rotation_euler = (math.radians(86), 0, math.radians(5)); cd.lens = 40; s.camera = cam
    ld = bpy.data.lights.new("l", "AREA"); ld.energy = 6; ld.size = 1; lo = bpy.data.objects.new("l", ld); C.objects.link(lo); lo.location = (1.5, -2, 2.6); lo.rotation_euler = (.7, .4, 0)
    s.world = bpy.data.worlds.new("w"); s.world.use_nodes = True; s.world.node_tree.nodes["Background"].inputs[0].default_value = (.004, .005, .008, 1)
    p = bpy.context.preferences.addons["cycles"].preferences; p.compute_device_type = "OPTIX"; p.get_devices()
    for d in p.devices: d.use = d.type == "OPTIX"
    s.cycles.device = "GPU"; s.cycles.samples = 96; s.cycles.use_denoising = True; s.render.resolution_x, s.render.resolution_y = 1600, 1000; s.render.filepath = test + "/neon_example.png"; bpy.ops.render.render(write_still=True); print("EXAMPLE OK")
