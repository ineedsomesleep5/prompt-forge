"""SHOPS building blocks (Blender side)."""
import sys, json, math, random, os
sys.path.insert(0, r"{{FOLDER}}/common")
import bpy, numpy as np, ct, neon
from mathutils import Matrix, Vector, Euler, geometry
from neon import Geo, add_box, sweep, lathe, plane, fillet, sag
HERE = ct.ROOT + "/seats/SHOPS"; TEX = HERE + "/tex"
GL = json.load(open(TEX + "/glyphs.json")); UV = {n: json.load(open(f"{TEX}/{n}.json")) for n in ("posters", "covers", "vhs", "small", "signs")}
T = Matrix.Translation
def R(x=0, y=0, z=0): return Euler((math.radians(x), math.radians(y), math.radians(z))).to_matrix().to_4x4()
def at(x, y, z, rz=0, rx=0, ry=0): return T((x, y, z)) @ R(0, 0, rz) @ R(rx, ry, 0)
LIN = lambda h: tuple(((int(h[i:i+2], 16) / 255 + .055) / 1.055) ** 2.4 if int(h[i:i+2], 16) > 10 else int(h[i:i+2], 16) / 255 / 12.92 for i in (0, 2, 4))
N, MA = neon._N, neon._math

def mat(name, rgb=(.5, .5, .5), rough=.6, metal=0.0, dust=.6, var=.22, scale=6.0, img=None, spec=.5, emit=None, lit=False, bump=0.0, uv=False, extension="CLIP", rgb2=None, stripes=None):
    """one workhorse material: base colour (or atlas image), slow and fine variation, optional emission x lit. Dust from DECAY is added in finish()"""
    name = "SHOPS_" + name; m = bpy.data.materials.get(name)
    if m: return m
    m = bpy.data.materials.new(name); nt = m.node_tree; nt.nodes.clear(); L = nt.links.new; out = N(nt, "OutputMaterial"); p = N(nt, "BsdfPrincipled", Metallic=metal); L(p.outputs[0], out.inputs[0]); p.inputs["Specular IOR Level"].default_value = spec
    g = N(nt, "NewGeometry"); n = N(nt, "TexNoise", Scale=scale, Detail=3.0, Roughness=.6); L(g.outputs["Position"], n.inputs["Vector"])
    if img:
        t = N(nt, "TexImage", interpolation="Linear", extension=extension); t.image = bpy.data.images.load(f"{TEX}/{img}_names.png" if "names=0" not in sys.argv and os.path.exists(f"{TEX}/{img}_names.png") else f"{TEX}/{img}.png", check_existing=True); t.image.name = f"{img}.png"; col = t.outputs[0]  # the invented names are the default; the image keeps the plain name because CAMERA's texture limits go by name
    else:
        c = N(nt, "RGB"); c.outputs[0].default_value = (*rgb, 1); col = c.outputs[0]
        if rgb2:
            mx = N(nt, "MixRGB"); rp = N(nt, "MapRange", interpolation_type="SMOOTHSTEP"); L(n.outputs[0], rp.inputs[0]); rp.inputs[1].default_value = .42; rp.inputs[2].default_value = .62; L(rp.outputs[0], mx.inputs[0]); L(col, mx.inputs[1]); mx.inputs[2].default_value = (*rgb2, 1); col = mx.outputs[0]
    h = N(nt, "HueSaturation"); L(col, h.inputs["Color"]); L(MA(nt, "MULTIPLY_ADD", n.outputs[0], 2 * var, 1 - var), h.inputs["Value"]); col = h.outputs[0]
    L(col, p.inputs["Base Color"]); L(MA(nt, "MULTIPLY_ADD", n.outputs[0], .28, rough - .14), p.inputs["Roughness"])
    if emit:
        if img: L(t.outputs[0], p.inputs["Emission Color"])
        else: p.inputs["Emission Color"].default_value = (*(rgb if emit is True else rgb), 1)
        s = MA(nt, "MULTIPLY", MA(nt, "MULTIPLY_ADD", n.outputs[0], .7, .62), float(emit))
        if lit: s = MA(nt, "MULTIPLY", s, ct.lit_node(nt).outputs["Fac"])
        L(s, p.inputs["Emission Strength"])
    if bump:
        b = N(nt, "Bump", Strength=bump, Distance=.002); n2 = N(nt, "TexNoise", Scale=scale * 40, Detail=1.0); L(g.outputs["Position"], n2.inputs["Vector"]); L(n2.outputs[0], b.inputs["Height"]); L(b.outputs[0], p.inputs["Normal"])
    m["dust"] = float(dust); m.diffuse_color = (*rgb, 1); return m
def glass(name="glass", dirt=.22, tint=(.93, .97, .95), ior=1.62):
    """old shop glass: clear and mirror in the middle, film of dust, hand smears, runs. One face, no refraction"""
    name = f"SHOPS_{name}_{round(dirt * 100):02d}"; m = bpy.data.materials.get(name)
    if m: return m
    m = bpy.data.materials.new(name); nt = m.node_tree; nt.nodes.clear(); L = nt.links.new; out = N(nt, "OutputMaterial"); g = N(nt, "NewGeometry"); sx = N(nt, "SeparateXYZ"); L(g.outputs["Position"], sx.inputs[0])
    tr = N(nt, "BsdfTransparent"); tr.inputs[0].default_value = (*tint, 1); gl = N(nt, "BsdfGlossy", Roughness=.015); fr = N(nt, "Fresnel", IOR=ior); a = N(nt, "MixShader"); L(fr.outputs[0], a.inputs[0]); L(tr.outputs[0], a.inputs[1]); L(gl.outputs[0], a.inputs[2])
    mp = N(nt, "Mapping"); L(g.outputs["Position"], mp.inputs[0]); mp.inputs["Scale"].default_value = (14, 14, .9); n = N(nt, "TexNoise", Scale=1.0, Detail=4.0, Roughness=.65); L(mp.outputs[0], n.inputs["Vector"]); n2 = N(nt, "TexNoise", Scale=2.2, Detail=3.0); L(g.outputs["Position"], n2.inputs["Vector"])
    d = MA(nt, "MULTIPLY", MA(nt, "POWER", n.outputs[0], 1.6), MA(nt, "POWER", n2.outputs[0], 1.3)); low = N(nt, "MapRange"); L(sx.outputs[2], low.inputs[0]); low.inputs[1].default_value = 1.1; low.inputs[2].default_value = .35; low.inputs[3].default_value = 1.0; low.inputs[4].default_value = 2.3
    k = MA(nt, "MINIMUM", MA(nt, "MULTIPLY", MA(nt, "MULTIPLY", d, low.outputs[0]), dirt * 4.2), .7); df = N(nt, "BsdfDiffuse"); df.inputs[0].default_value = (.34, .31, .27, 1); b = N(nt, "MixShader"); L(k, b.inputs[0]); L(a.outputs[0], b.inputs[1]); L(df.outputs[0], b.inputs[2]); L(b.outputs[0], out.inputs[0]); m["dust"] = 0.0; return m
def finish():
    """DECAY's dust on every SHOPS material, amount from its 'dust' property"""
    try: import decay as dk
    except Exception as e: print("no decay kit:", e); return
    for m in bpy.data.materials:
        if m.name.startswith("SHOPS_") and m.get("dust", 0) > 0 and not m.get("dusted"):
            try: dk.dust(m, float(m["dust"])); m["dusted"] = 1
            except Exception as e: print("dust failed", m.name, e)

# ============================================================ sheets, boxes, letters
def uvr(atlas, key): return UV[atlas][key]
def quad(g, w, h, M, mat, uv=None, z=0.0):
    """flat w x h rectangle centred on M, facing local +z"""
    u = uv or (0, 0, 1, 1); return g.add([(-w/2, -h/2, z), (w/2, -h/2, z), (w/2, h/2, z), (-w/2, h/2, z)], [0, 1, 2, 3], mat, uv=[(u[0], u[1]), (u[2], u[1]), (u[2], u[3]), (u[0], u[3])], M=M)
def sheet(g, w, h, M, mat, uv, rnd, curl=.03, wave=.004, nx=8, ny=10, corners=None, back=None, follow=False):
    """a sheet of paper that has hung for thirty years: slow waves, corners that let go and roll in. local +z = printed side"""
    nx, ny = max(nx, min(34, int(w / .022))), max(ny, min(48, int(h / .022)))          # fine enough for the roll of a corner
    U, V = np.meshgrid(np.linspace(0, 1, nx + 1), np.linspace(0, 1, ny + 1)); x, y = (U - .5) * w, (V - .5) * h; ph = [rnd.uniform(0, 6) for _ in range(3)]
    z = wave * (np.sin(U * 5 + ph[0]) + np.sin(V * 4 + ph[1] + U * 2)) + wave * 1.5
    for cx, cy in (corners if corners is not None else [c for c in ((0, 0), (1, 0), (0, 1), (1, 1)) if rnd.random() < .55]):
        rad = rnd.uniform(.16, .42) * min(w, h); d = np.maximum(0, rad - ((np.abs(U - cx) * w) + (np.abs(V - cy) * h)) / 1.41) ; q = d / max(curl * 1.2, .01); s = 1 if cx == 0 else -1; t = 1 if cy == 0 else -1
        x += s * (d - np.sin(np.minimum(q, 3)) * curl * 1.2) * .71; y += t * (d - np.sin(np.minimum(q, 3)) * curl * 1.2) * .71; z += (1 - np.cos(np.minimum(q, 3))) * curl * 1.2
    n0 = nx + 1; i = (np.arange(ny)[:, None] * n0 + np.arange(nx)[None]).ravel(); F = np.stack([i, i + 1, i + 1 + n0, i + n0], 1); P = np.stack([x, y, z], -1).reshape(-1, 3)
    tu = np.stack([uv[0] + (uv[2] - uv[0]) * U, uv[1] + (uv[3] - uv[1]) * V], -1).reshape(-1, 2); g.add(P, F, mat, uv=tu[F].reshape(-1, 2), smooth=True, M=M)
    if back is not None and follow:                            # print and back split along the same diagonal, otherwise they cut through each other in a roll
        g.F.pop(); T3 = np.vstack([F[:, [0, 1, 2]], F[:, [0, 2, 3]]]); g.F.append((T3 + g.n - len(P), mat, tu[T3].reshape(-1, 2), True)); F = T3
    if back is not None:
        off = np.array([0, 0, .0006])
        if follow:                                              # the white back stays behind the print where the corner rolls over too
            q_ = P.reshape(ny + 1, nx + 1, 3); nr = np.cross(np.gradient(q_, axis=1), np.gradient(q_, axis=0)); off = (nr / (np.linalg.norm(nr, axis=2, keepdims=True) + 1e-12) * .0009).reshape(-1, 3)
        g.add(P - off, F[:, ::-1], back, smooth=True, M=M)
def cased(g, w, h, d, M, mfront, mbody, uv):
    """box with a printed front (local +z), centred"""
    V = np.array([(x, y, z) for z in (-d/2, d/2) for y in (-h/2, h/2) for x in (-w/2, w/2)]); g.add(V, [(0, 2, 3, 1), (0, 1, 5, 4), (2, 6, 7, 3), (0, 4, 6, 2), (1, 3, 7, 5)], mbody, M=M); quad(g, w * .985, h * .985, M @ T((0, 0, d/2 + .0004)), mfront, uv)
def tess(cs):
    """triangulate outer contour with holes -> verts, tris"""
    P = [Vector((x, y, 0)) for c in cs for x, y in c]; t = geometry.tessellate_polygon([[Vector((x, y, 0)) for x, y in c] for c in cs]); F = np.array(t); V = np.array(P)
    a, b, c = V[F[:, 0]], V[F[:, 1]], V[F[:, 2]]; fl = np.cross(b - a, c - a)[:, 2] < 0; F[fl] = F[fl][:, ::-1]; return V, F
def groups(edges):
    """split contours into outer + its holes"""
    A = lambda c: .5 * sum(c[i][0] * c[(i + 1) % len(c)][1] - c[(i + 1) % len(c)][0] * c[i][1] for i in range(len(c)))
    def inside(p, c):
        r = False
        for i in range(len(c)):
            (x1, y1), (x2, y2) = c[i], c[i - 1]
            if (y1 > p[1]) != (y2 > p[1]) and p[0] < (x2 - x1) * (p[1] - y1) / (y2 - y1 + 1e-12) + x1: r = not r
        return r
    o = sorted(edges, key=lambda c: -abs(A(c))); out = []
    for c in o:
        for G in out:
            if inside(c[0], G[0]): G.append(c); break
        else: out.append([c])
    return out
def letter(g, L, h, depth, M, kind="solid", m_face=0, m_side=1, m_in=2, trim=None, z0=0.0, bevel=.004):
    """kind solid: metal or wood letter; face: plastic face in a can with a trim cap; pan: open can, painted inside"""
    for cs in groups(L["edge"]):
        cs = [np.array(c) * h for c in cs]; V, F = tess(cs);
        if kind == "pan": g.add(V + (0, 0, z0 + .004), F, m_in, M=M)
        else: g.add(V + (0, 0, z0 + depth), F, m_face, M=M, uv=(V[F].reshape(-1, 3)[:, :2]))
        for c in cs:
            n = len(c); i = np.arange(n); j = (i + 1) % n; P = np.c_[c, np.zeros(n)]
            g.add(np.vstack([P + (0, 0, z0), P + (0, 0, z0 + depth)]), np.stack([i, j, j + n, i + n], 1), m_side, smooth=False, M=M)
            if kind == "pan":
                q = np.roll(c, -1, 0) - np.roll(c, 1, 0); q /= np.linalg.norm(q, axis=1)[:, None] + 1e-9; nn = np.c_[-q[:, 1], q[:, 0]]; ar = .5 * np.sum(c[:, 0] * np.roll(c[:, 1], -1) - np.roll(c[:, 0], -1) * c[:, 1]); s = (1 if ar > 0 else -1) * (1 if c is cs[0] else -1); I = np.c_[c + nn * s * .002, np.zeros(n)]
                g.add(np.vstack([I + (0, 0, z0 + .004), I + (0, 0, z0 + depth)]), np.stack([i, i + n, j + n, j], 1), m_in, M=M)
            if trim is not None: sweep(g, np.vstack([P, P[:2]]) + (0, 0, z0 + depth), .0045, trim, 5, False, M=M)
def text_mesh(txt, fnt, size, extrude=.004, bevel=0.0, spacing=1.0):
    """font text as arrays (centred, facing +z)"""
    c = bpy.data.curves.new("t", "FONT"); c.body = txt; c.font = bpy.data.fonts.load("{{FONTS}}/" + fnt, check_existing=True); c.size = size; c.extrude = extrude; c.bevel_depth = bevel; c.align_x = "CENTER"; c.align_y = "CENTER"; c.space_character = spacing; c.resolution_u = 5
    o = bpy.data.objects.new("t", c); bpy.context.scene.collection.objects.link(o); dg = bpy.context.evaluated_depsgraph_get(); me = bpy.data.meshes.new_from_object(o.evaluated_get(dg)); V = np.empty(len(me.vertices) * 3); me.vertices.foreach_get("co", V); me.calc_loop_triangles(); F = np.empty(len(me.loop_triangles) * 3, int); me.loop_triangles.foreach_get("vertices", F); bpy.data.objects.remove(o); bpy.data.curves.remove(c); bpy.data.meshes.remove(me); return V.reshape(-1, 3), F.reshape(-1, 3)
def add_text(g, txt, fnt, size, M, mat, extrude=.003, spacing=1.0):
    V, F = text_mesh(txt, fnt, size, extrude, 0, spacing); g.add(V, F, mat, M=M)
def rod(g, a, b, r, mat, sides=8): sweep(g, [a, b], r, mat, sides, True, smooth=True)

# ============================================================ a room
def store(key):
    n, s, x0, x1 = ct.STORES[key]; return n, s, x0, x1
def room(key, coll, wall, floor, ceil="tiles", depth=6.6, h=3.0, missing=.12, lights=(), ev=None, seed=1, wall2=None, back=None):
    """inner shell of a ground-floor store with drop ceiling, T-bars, missing and sagging tiles, stock-room door, light troffers. lights = [(x, y, state)]"""
    name, s, x0, x1 = store(key); r = random.Random(f"{key}{seed}"); y0, y1 = s * 6.2, s * (6.2 + depth); g = Geo(); M = [wall, floor, mat("ceil_tile", LIN("cfc6b2"), .9, dust=0, var=.12, scale=3, rgb2=LIN("b9a789")), mat("tbar", LIN("c9c4b6"), .5, .2, .5), mat("void", (.012, .011, .010), .9, dust=0), wall2 or wall, mat("kick", LIN("2c2a29"), .6, 0, .8), mat("door", LIN("8f8574"), .5, 0, .6), mat("chrome", (.5, .49, .47), .3, 1, .5), back or wall]
    a, b = min(y0, y1), max(y0, y1)
    g.add([(x0, a, 0), (x1, a, 0), (x1, b, 0), (x0, b, 0)], [0, 1, 2, 3], 1, uv=[(x0, a), (x1, a), (x1, b), (x0, b)])
    g.add([(x0, y1, 0), (x1, y1, 0), (x1, y1, 3.6), (x0, y1, 3.6)], [0, 1, 2, 3], 9, uv=[(x0, 0), (x1, 0), (x1, 3.6), (x0, 3.6)])
    for x, k in ((x0, 0), (x1, 5)): g.add([(x, a, 0), (x, b, 0), (x, b, 3.6), (x, a, 3.6)], [0, 1, 2, 3], k, uv=[(a, 0), (b, 0), (b, 3.6), (a, 3.6)])
    g.add([(x0, a, 3.6), (x1, a, 3.6), (x1, b, 3.6), (x0, b, 3.6)], [0, 1, 2, 3], 4)
    for x in (x0 + .006, x1 - .006): add_box(g, (x, (a + b) / 2, .05), (.012, b - a, .1), 6, .002)
    add_box(g, ((x0 + x1) / 2, y1 - s * .006, .05), (x1 - x0, .012, .1), 6, .002)
    nx, ny = max(1, round((x1 - x0) / .61)), max(1, round((b - a) / 1.22)); tx, ty = (x1 - x0) / nx, (b - a) / ny; L = {(int((lx - x0) / tx), int((ly - a) / ty)): st for lx, ly, st in lights}
    for i in range(nx + 1): add_box(g, (x0 + i * tx, (a + b) / 2, h), (.024, b - a, .006), 3, .001)
    for j in range(ny + 1): add_box(g, ((x0 + x1) / 2, a + j * ty, h - .001), (x1 - x0, .024, .006), 3, .001)
    for i in range(nx):
        for j in range(ny):
            cx, cy = x0 + (i + .5) * tx, a + (j + .5) * ty
            if (i, j) in L: troffer(f"SHOPS_{key}_troffer_{i}_{j}", coll, cx, cy, h, tx - .03, ty - .03, ev or key, L[(i, j)], r); continue
            q = r.random()
            if q < missing: continue
            u = np.linspace(-.5, .5, 5); X, Y = np.meshgrid(u, u); sag_ = r.uniform(.0, .012) if q > .3 else r.uniform(.02, .07); Z = -sag_ * (1 - 4 * X**2) * (1 - 4 * Y**2); k = (np.arange(4)[:, None] * 5 + np.arange(4)).ravel(); dz = 0
            tl = R(r.uniform(4, 16), 0, r.uniform(-4, 4)) if q > .965 else R(0, 0, 0)
            g.add(np.stack([X * (tx - .028), Y * (ty - .028), Z], -1).reshape(-1, 3), np.stack([k, k + 5, k + 6, k + 1], 1), 2, smooth=True, M=T((cx, cy, h + .004)) @ tl)
    # stock-room door, ajar, in the back wall
    dx = x0 + (x1 - x0) * r.uniform(.68, .8); add_box(g, (dx, y1 - s * .02, 1.05), (1.0, .05, 2.1), 6, .004); g.add([(dx - .42, y1 - s * .05, 0), (dx + .42, y1 - s * .05, 0), (dx + .42, y1 - s * .05, 2.02), (dx - .42, y1 - s * .05, 2.02)], [0, 1, 2, 3], 4)
    D = T((dx + .42, y1 - s * .06, 0)) @ R(0, 0, s * 32); add_box(g, (-.42, 0, 1.01), (.84, .04, 2.0), 7, .003, M=D); lathe(g, [(.0001, 0), (.025, 0), (.03, .02), (.02, .045), (.0001, .05)], 8, 10, D @ T((-.78, -s * .02, 1.0)) @ R(s * 90, 0, 0))
    # sprinkler heads, a vent, an outlet
    for _ in range(3): x, y = r.uniform(x0 + .5, x1 - .5), r.uniform(a + 1, b - 1); lathe(g, [(.03, 0), (.03, -.004), (.008, -.006), (.008, -.03), (.02, -.034), (.0001, -.036)], 8, 10, T((x, y, h)))
    ob = g.obj(f"SHOPS_{key}_room", coll, M); return ob, (x0, x1, y0, y1, s, r)
def troffer(name, coll, cx, cy, h, w, l, ev, state, r):
    """2x4 light: white tray, two tubes, yellow prismatic cover that is sometimes hanging or gone. state: on | dead | bare | hang"""
    g = Geo(); W = mat("tray", LIN("d8d4c8"), .4, 0, .3); V = [(-w/2, -l/2, 0), (w/2, -l/2, 0), (w/2, l/2, 0), (-w/2, l/2, 0), (-w/2+.04, -l/2+.03, .09), (w/2-.04, -l/2+.03, .09), (w/2-.04, l/2-.03, .09), (-w/2+.04, l/2-.03, .09)]
    g.add(V, [(4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], 0, M=T((cx, cy, h))); g.obj(name + "_tray", coll, [W])
    import lampmat
    if state in ("bare", "hang", "dead"):
        t = Geo()
        for x in (-w * .2, w * .2): sweep(t, np.array([(x, y, .05) for y in np.linspace(-l * .46, l * .46, 6)]), .016, 0, 10)
        o = t.obj(name, coll, [lampmat.tube(axis="Y")], T((cx, cy, h))); ct.tag_lamp(o, ev, "tube", 1.9)
        if state == "dead": o["ct_fate"] = "dead"
    if state in ("on", "hang"):
        t = Geo(); u = np.linspace(-.5, .5, 7); X, Y = np.meshgrid(u, u); k = (np.arange(6)[:, None] * 7 + np.arange(6)).ravel(); t.add(np.stack([X * w * .97, Y * l * .97, -.012 * (1 - 4 * X**2)], -1).reshape(-1, 3), np.stack([k, k + 7, k + 8, k + 1], 1), 0, smooth=True)
        Mx = T((cx, cy, h + .004)) if state == "on" else T((cx - w * .48, cy, h)) @ R(0, 62, 0) @ T((w * .48, 0, 0)); o = t.obj(name + ("" if state == "on" else "_cover"), coll, [lampmat.diffuser(axis="Y")], Mx)
        if state == "on": ct.tag_lamp(o, ev, "tube", 1.9)
        else: o["lit"] = 0.0
    return o
