"""ROOK world: node helpers, mesh helpers, materials."""
import bpy, math, os, sys, numpy as np
from math import pi
sys.path[:0] = [r"{{FOLDER}}\shared", r"{{FOLDER}}\shared\pieces"]
import gate, army
import importlib.util as _iu
_sp = _iu.spec_from_file_location("knight", os.path.join(os.path.dirname(os.path.abspath(__file__)), "snap", "knight.py")); knight = _iu.module_from_spec(_sp); sys.modules["knight"] = knight; _sp.loader.exec_module(knight)      # own copy of the piece
from gate import E, put, node, out, xyz, vec, vm, keyed, set_interp, fcurves
from rk_time import *

def col(name):
    c = bpy.data.collections.get(name)
    if not c: c = bpy.data.collections.new(name); bpy.context.scene.collection.children.link(c)
    return c
def hidden(name):
    """a collection that is only a library for instances"""
    c = bpy.data.collections.get(name)
    if not c: c = bpy.data.collections.new(name)
    return c
def gtree(name):
    g = bpy.data.node_groups.new(name, "GeometryNodeTree"); g.is_modifier = True
    for io in ("INPUT", "OUTPUT"): g.interface.new_socket("Geometry", in_out=io, socket_type="NodeSocketGeometry")
    return g, node(g, "NodeGroupInput"), node(g, "NodeGroupOutput")
def frame(g): return out(node(g, "GeometryNodeInputSceneTime"), "Frame")
def att(g, name, t="FLOAT"): return out(node(g, "GeometryNodeInputNamedAttribute", {"Name": name}, data_type=t))
def store(g, geo, name, val, domain="POINT", t="FLOAT"):
    n = node(g, "GeometryNodeStoreNamedAttribute", {"Name": name}, data_type=t, domain=domain); put(g, geo, n.inputs["Geometry"]); put(g, val, n.inputs["Value"]); return n.outputs[0]
def fkeyed(g, name, keys, interp="BEZIER"): return keyed(g, name, keys, interp)
def cam_local(g, cam):
    n = node(g, "GeometryNodeObjectInfo", {"Object": cam}, transform_space="RELATIVE"); return E(g, n.outputs["Location"])
def attr(me, name, data, t="FLOAT", dom="POINT"):
    a = me.attributes.new(name, t, dom); k = {"FLOAT": "value", "INT": "value", "BOOLEAN": "value", "FLOAT_VECTOR": "vector", "FLOAT_COLOR": "color"}[t]
    a.data.foreach_set(k, np.asarray(data, np.int32 if t == "INT" else bool if t == "BOOLEAN" else np.float32).ravel()); return a
def points(name, P, **at):
    me = bpy.data.meshes.new(name); me.vertices.add(len(P)); me.vertices.foreach_set("co", np.asarray(P, np.float32).ravel())
    for k, v in at.items():
        v = np.asarray(v); attr(me, k, v, "FLOAT_VECTOR" if v.ndim == 2 else "INT" if v.dtype.kind in "iu" else "FLOAT")
    me.update(); return me
def obj(name, me, c=None, parent=None):
    o = bpy.data.objects.new(name, me); (c or bpy.context.scene.collection).objects.link(o)
    if parent: o.parent = parent
    return o
def vkey(idb, path, keys, interp="LINEAR", index=-1):
    for f, v in keys: setattr(idb, path, v) if not path.startswith("[") else idb.__setitem__(path[2:-2], v); idb.keyframe_insert(path, frame=f, index=index)
    for c in fcurves(idb):
        if c.data_path == path:
            for k in c.keyframe_points: k.interpolation = interp
def visible(o, a, b):
    """object is only there from frame a to b (saves time everywhere else)"""
    for f, h in ((a-1, True), (a, False), (b, False), (b+1, True)):
        o.hide_render = o.hide_viewport = h; o.keyframe_insert("hide_render", frame=f); o.keyframe_insert("hide_viewport", frame=f)
    for c in fcurves(o):
        if c.data_path.startswith("hide"):
            for k in c.keyframe_points: k.interpolation = "CONSTANT"

# ------------------------------------------------------------------ box with worn round edges
def rbox(hx, hy, hz, nx, ny, nz, b, seed=0, chips=3, csize=(.12, .5)):
    """rounded box, +Y = outer face. returns V, F(quads), tag (0 outer, 1 back, 2 sides), box coordinates U in -1..1"""
    def ax(h, n):
        c = np.linspace(-(h-b), h-b, n+1); return np.concatenate([[-h, -h+b*.35], c, [h-b*.35, h]])
    X, Y, Z = ax(hx, nx), ax(hy, ny), ax(hz, nz); VV, FF, TG = [], [], []; n0 = 0
    for tag, (A, B, fix, axis, flip) in enumerate(((X, Z, hy, 1, 1), (X, Z, -hy, 1, 0), (Y, Z, hx, 0, 0), (Y, Z, -hx, 0, 1), (X, Y, hz, 2, 0), (X, Y, -hz, 2, 1))):
        a, c = np.meshgrid(A, B, indexing="ij"); f = np.full_like(a, fix); p = [None]*3; o = [i for i in range(3) if i != axis]; p[axis] = f; p[o[0]] = a; p[o[1]] = c
        VV.append(np.stack(p, -1).reshape(-1, 3)); m, n = a.shape; i, j = np.meshgrid(np.arange(m-1), np.arange(n-1), indexing="ij"); q = (i*n+j).ravel(); f4 = np.stack([q, q+n, q+n+1, q+1], -1)+n0
        if flip: f4 = f4[:, ::-1]
        FF.append(f4); TG.append(np.full(len(q), min(tag, 2))); n0 += m*n
    V = np.concatenate(VV); F = np.concatenate(FF); T = np.concatenate(TG); key = np.round(V*2e4).astype(np.int64); _, idx, inv = np.unique(key, axis=0, return_index=True, return_inverse=True); V = V[idx]; F = inv.ravel()[F]
    U = V/np.array([hx, hy, hz]); h = np.array([hx, hy, hz])-b; q = np.clip(V, -h, h); d = V-q; l = np.linalg.norm(d, axis=1); V = q+d*(b/np.maximum(l, 1e-9))[:, None]
    g = np.random.default_rng(seed)
    for _ in range(chips):                                                        # broken corners and edges
        s = csize[0]+(csize[1]-csize[0])*g.random()**2.5; k = g.integers(3); c = np.array([hx, hy, hz])*np.sign(g.normal(size=3)+1e-6); c[k] *= g.uniform(-1, 1)
        nv = np.sign(c)*g.uniform(.5, 1, 3); nv[k] = g.normal(0, .35); nv /= np.linalg.norm(nv); D = V-c; near = (D*D).sum(1) < (s*4)**2; q = D[near]; hh = q@nv+s*.42+army._vnoise(q/s*1.7, seed)*s*.12; V[near] -= np.outer(np.maximum(hh, 0), nv)
    return V, F, T, U
def fnoise(p, sc, oct=3, seed=0, rough=.5):
    r = 0; a = 1; t = 0
    for i in range(oct): r = r+a*army._vnoise(np.asarray(p)*sc*2**i+17.3*i, seed+i); t += a; a *= rough
    return r/t

# ------------------------------------------------------------------ materials
SKY_H = (.36, .60, .74); HAZE = (.80, .60, .38)                                   # horizon colours (linear)
def mat(name):
    m = bpy.data.materials.get(name)
    if m: bpy.data.materials.remove(m)
    m = bpy.data.materials.new(name)
    if m.node_tree is None: m.use_nodes = True
    m.node_tree.nodes.clear(); m.cycles.emission_sampling = "NONE"; return m, m.node_tree
def sky_color(nt, D):
    """sky for a direction (also used for the haze, so everything melts into the right colour)"""
    x, y, z = xyz(nt, D); sd = vm(nt, "DOT_PRODUCT", D, tuple(SUN), o=1).max(0); up = z.max(0)
    a = (1-up).max(0)**2.6; b = (1-up).max(0)**7.; b2 = (1-up).max(0)**22.
    def lerp(k, c1, c2):
        n = nt.nodes.new("ShaderNodeMix"); n.data_type = "RGBA"; n.clamp_factor = True; put(nt, k, n.inputs[0])
        for i, c in ((6, c1), (7, c2)): put(nt, (*c, 1) if isinstance(c, tuple) and len(c) == 3 else c, n.inputs[i])
        return E(nt, n.outputs[2])
    c = lerp(a, (.030, .105, .235), (.150, .335, .480)); c = lerp(b*.85, c, (.50, .545, .545)); c = lerp(b2, c, (.86, .69, .49)); g1 = sd**4*.26; g2 = sd**22*.62; g3 = sd**160*1.5+sd**900*4
    w = vec(nt, 1.0, .74, .42); w2 = vec(nt, 1., .90, .72)
    c = vm(nt, "ADD", c, vm(nt, "ADD", vm(nt, "SCALE", w, g1*((1-up).max(0)**2*.8+.2)+g2*.55), vm(nt, "SCALE", w2, g3))); return c, sd
def world(scene):
    w = bpy.data.worlds.new("RK_world"); scene.world = w
    if w.node_tree is None: w.use_nodes = True
    nt = w.node_tree; nt.nodes.clear(); D = out(node(nt, "ShaderNodeTexCoord"), "Generated"); D = vm(nt, "NORMALIZE", D); c, sd = sky_color(nt, D); x, y, z = xyz(nt, D)
    pl = vec(nt, x/(z.max(.02)+.10), y/(z.max(.02)+.10), 0.); q = node(nt, "ShaderNodeVectorRotate", {"Vector": pl, "Axis": (0, 0, 1), "Angle": .5}, rotation_type="AXIS_ANGLE").outputs[0]
    ci = nz(nt, vm(nt, "MULTIPLY", q, (.45, 2.4, 1.)), 1.1, 7., .62, .8); pat = nz(nt, pl, .55, 2.); c2_ = nz(nt, vm(nt, "MULTIPLY", q, (.9, 9., 1.)), 1.3, 8., .68, .5); ci = ((ci.step(.46, .80)*pat.step(.40, .66)*.55).max(c2_.step(.50, .82)*nz(nt, pl, .9, 3.).step(.45, .70)*.38))*z.step(.04, .30)
    veil = nz(nt, vm(nt, "MULTIPLY", q, (.22, .60, 1.)), .7, 6., .58, 1.).step(.36, .72)*z.step(.42, .02)*.50; c = mixc(nt, veil, c, vec(nt, sd**3*.35+.60, sd**3*.24+.54, sd**3*.10+.46)); c = mixc(nt, ci, c, vec(nt, sd**4*.5+.62, sd**4*.36+.66, sd**4*.16+.70))
    lp = node(nt, "ShaderNodeLightPath"); disc = sd.step(math.cos(math.radians(.95)), math.cos(math.radians(.60)))*(out(lp, "Is Camera Ray")+out(lp, "Is Glossy Ray")*.4).min(1)
    c = vm(nt, "ADD", c, vm(nt, "SCALE", vec(nt, 1., .93, .78), disc*28)); up = z.max(0); gr = mixc(nt, up.step(0., .55), (.88, .69, .48), (.15, .155, .17)); c = mixc(nt, out(lp, "Is Glossy Ray")*.62, c, vm(nt, "ADD", gr, vm(nt, "SCALE", vec(nt, 1., .86, .62), sd**30*2.2)))
    amb = mixc(nt, up.step(0., .7), (.62, .53, .43), (.30, .37, .47)); c = mixc(nt, out(lp, "Is Diffuse Ray"), c, vm(nt, "SCALE", amb, 1.08)); b = node(nt, "ShaderNodeBackground", {0: c, 1: 1.0}); o = node(nt, "ShaderNodeOutputWorld"); nt.links.new(b.outputs[0], o.inputs[0])
    w.cycles.sampling_method = "MANUAL"; w.cycles.sample_map_resolution = 256; return w
def sun():
    l = bpy.data.lights.new("RK_sun", "SUN"); l.energy = 4.7; l.angle = math.radians(.9); l.color = (1., .86, .66); o = obj("RK_sun", l); o.rotation_mode = "QUATERNION"; o.rotation_quaternion = SUN.to_track_quat("Z", "Y"); return o
def finish(nt, shader, dens=1/2100., low=1.):
    """last step of every material: distance haze, no noise, no volume"""
    cd = node(nt, "ShaderNodeCameraData"); d = out(cd, "View Distance"); geo = node(nt, "ShaderNodeNewGeometry"); inc = vm(nt, "SCALE", geo.outputs["Incoming"], -1.); lp = node(nt, "ShaderNodeLightPath")
    z = xyz(nt, geo.outputs["Position"])[2]; k = (1-(-(d*dens*low)*((z.max(0)*-.006).exp()*.8+.35)).exp())*out(lp, "Is Camera Ray"); c, _ = sky_color(nt, vm(nt, "NORMALIZE", vm(nt, "MULTIPLY", inc, (1, 1, .3))))
    e = node(nt, "ShaderNodeEmission", {0: c, 1: .92}); m = node(nt, "ShaderNodeMixShader", {0: k}); nt.links.new(shader, m.inputs[1]); nt.links.new(e.outputs[0], m.inputs[2]); o = node(nt, "ShaderNodeOutputMaterial"); nt.links.new(m.outputs[0], o.inputs[0]); return o
def mixc(nt, k, a, b, bt="MIX"):
    n = nt.nodes.new("ShaderNodeMix"); n.data_type = "RGBA"; n.blend_type = bt; n.clamp_factor = True; put(nt, k, n.inputs[0])
    for i, c in ((6, a), (7, b)): put(nt, (*c, 1) if isinstance(c, tuple) and len(c) == 3 else c, n.inputs[i])
    return E(nt, n.outputs[2])
def nz(nt, v, sc, det=3., rough=.5, dist=0., col=False, dims=None, w=None):
    n = node(nt, "ShaderNodeTexNoise", {}, noise_dimensions=dims or "3D"); put(nt, v, n.inputs["Vector"]); n.inputs["Scale"].default_value = sc; n.inputs["Detail"].default_value = det; n.inputs["Roughness"].default_value = rough; n.inputs["Distortion"].default_value = dist
    if w is not None: put(nt, w, n.inputs["W"])
    return E(nt, n.outputs[1 if col else 0])
def inst(nt, name, o=2): return out(node(nt, "ShaderNodeAttribute", attribute_type="INSTANCER", attribute_name=name), o)
def geoat(nt, name, o=2): return out(node(nt, "ShaderNodeAttribute", attribute_type="GEOMETRY", attribute_name=name), o)
def bsdf(nt, **k):
    n = node(nt, "ShaderNodeBsdfPrincipled")
    for a, v in k.items(): put(nt, (*v, 1) if isinstance(v, tuple) and len(v) == 3 and ("Color" in a or "Tint" in a) else v, n.inputs[a.replace("_", " ")])
    return n.outputs[0]
def bump(nt, h, st, dist): n = node(nt, "ShaderNodeBump"); put(nt, h, n.inputs["Height"]); n.inputs["Strength"].default_value = st; n.inputs["Distance"].default_value = dist; return n.outputs[0]
def rest(nt):
    """where this point of the block sits in the whole castle (veins run on through the joints and fly apart with the blocks)"""
    P = out(node(nt, "ShaderNodeTexCoord"), "Object"); a = inst(nt, "rk_ang"); h = node(nt, "ShaderNodeAttribute", attribute_type="INSTANCER", attribute_name="rk_home").outputs["Vector"]
    r = node(nt, "ShaderNodeVectorRotate", {"Vector": P, "Axis": (0, 0, 1), "Angle": a}, rotation_type="AXIS_ANGLE"); return vm(nt, "ADD", r.outputs[0], h), P
GOLD = (1.0, .66, .24)
def m_marble(name="RK_marble", fort=True):
    m, nt = mat(name); geo = node(nt, "ShaderNodeNewGeometry")
    if fort: R, P = rest(nt); rn = inst(nt, "rk_rnd")
    else: P = out(node(nt, "ShaderNodeTexCoord"), "Object"); R = P; rn = E(nt, node(nt, "ShaderNodeObjectInfo").outputs["Random"])
    warp = vm(nt, "SCALE", vm(nt, "SUBTRACT", nz(nt, R, .011, 2., col=True), (.5, .5, .5)), 75.); W = vm(nt, "ADD", R, warp); r2n = (rn*37.7)._m("FRACT"); L = vm(nt, "ADD", P, vec(nt, rn*91, rn*37, rn*53))
    r1 = (nz(nt, vm(nt, "MULTIPLY", W, (1, 1, .55)), .019, 5., .58)-.5).abs(); vein = r1.step(.010, .0); r2 = (nz(nt, vm(nt, "ADD", W, (71, 13, 40)), .010, 5., .5)-.5).abs(); r2 = r2+(nz(nt, R, 1.1, 3., .7)-.5)*.0011; g = r2.step(.0021, .0014); core = r2.step(.0013, .0001)
    lv = (nz(nt, L, .22, 4., .60, .9)-.5).abs().step(.022, .0)*r2n.step(.35, .6); cloud = nz(nt, W, .045, 3., .6); fine = nz(nt, L, 1.3, 4., .66); pits = node(nt, "ShaderNodeTexVoronoi", {"Scale": 3.4}); put(nt, vm(nt, "ADD", L, vm(nt, "SCALE", nz(nt, L, 2., 2., col=True), .5)), pits.inputs["Vector"]); pit = out(pits).step(.20, .05)*fine.step(.45, .62)
    tool = nz(nt, vm(nt, "MULTIPLY", L, (5.5, 5.5, 1.1)), 1.1, 2., .6)
    c = mixc(nt, cloud.step(.36, .70), (.70, .685, .65), (.44, .46, .49)); c = mixc(nt, (vein*.75).max(lv*.6), c, (.20, .215, .24)); c = mixc(nt, fine.step(.50, .74)*.40, c, (.56, .52, .44)); c = mixc(nt, pit*.6, c, (.30, .27, .22))
    tone = mixc(nt, r2n, (1., .97, .91), (.90, .96, 1.)); c = mixc(nt, 1., c, vm(nt, "SCALE", tone, rn*.36+.70), "MULTIPLY")
    pt = E(nt, geo.outputs["Pointiness"]); edge = pt.step(.515, .57); cav = pt.step(.487, .45); c = mixc(nt, edge*.45, c, (.90, .88, .84)); up = xyz(nt, geo.outputs["Normal"])[2]
    stain = nz(nt, vm(nt, "MULTIPLY", R, (.32, .32, .035)), 1., 3., .6).step(.50, .72); c = mixc(nt, stain*.30, c, (.50, .40, .27)); dust = (up.step(.45, .85)*fine.step(.30, .55)*.75).max(cav*.55) if fort else cav*.4; g = g*(1-dust); c = mixc(nt, dust, c, (.66, .43, .21))
    glow = inst(nt, "rk_glow") if fort else 0.; c = mixc(nt, g, c, GOLD); ro = fine.step(.3, .75, .20, .46)*(1-g)+g*.2+dust*.4; h = fine*.55+tool*.30+nz(nt, L, 9., 2., .65)*.16-pit*.7
    finish(nt, bsdf(nt, Base_Color=c, Metallic=g, Roughness=ro.min(.9), Normal=bump(nt, h, .75, .11), Emission_Color=mixc(nt, core, (1., .13, .006), (1., .50, .13)), Emission_Strength=g*(glow*3).min(3.4)*(core*1.5+.35) if fort else 0.)); return m
def m_gold(name="RK_gold", fort=True, ro=.20, glow=1.):
    """the hidden faces of every block: beaten gold leaf, real metal, with a little light in it"""
    m, nt = mat(name); P = out(node(nt, "ShaderNodeTexCoord"), "Object"); rn = inst(nt, "rk_rnd") if fort else E(nt, node(nt, "ShaderNodeObjectInfo").outputs["Random"]); L = vm(nt, "ADD", P, vec(nt, rn*61, rn*17, rn*43)); a = nz(nt, L, .8, 4., .6); b = nz(nt, L, 5., 3., .5)
    v = node(nt, "ShaderNodeTexVoronoi", {"Scale": 1.5}, feature="SMOOTH_F1"); put(nt, vm(nt, "ADD", L, vm(nt, "SCALE", nz(nt, L, 1.5, 2., col=True), .35)), v.inputs["Vector"]); dent = out(v); worn = (a*.7+b*.3).step(.60, .67); gl = inst(nt, "rk_glow") if fort else 0.
    c = mixc(nt, a.step(.3, .7), (1., .83, .47), (.99, .78, .40)); c = mixc(nt, worn*.10, c, (.42, .22, .075)); finish(nt, bsdf(nt, Base_Color=c, Metallic=1., Roughness=(b.step(.3, .75, ro-.06, ro+.05)+worn*.08), Normal=bump(nt, dent*-.55+a*.10+b*.05, .13, .14), Emission_Color=(1., .36, .05), Emission_Strength=(gl*.30+.02)*glow if fort else .03)); return m
def toned(m, base=1., spec=1., tag="t", coat=None):
    """a copy of a shared material, darker and with a weaker mirror (one stop down = .5)"""
    nm = "RK_%s_%s" % (tag, m.name); q = bpy.data.materials.get(nm)
    if q: return q
    q = m.copy(); q.name = nm; nt = q.node_tree
    for nd in list(nt.nodes):
        if nd.type != "BSDF_PRINCIPLED": continue
        i = nd.inputs["Specular IOR Level"]
        if not i.is_linked: i.default_value *= spec
        if coat is not None: nd.inputs['Coat Weight'].default_value = coat; nd.inputs['Coat Roughness'].default_value = .06
        i = nd.inputs["Base Color"]
        if base == 1.: continue
        if i.is_linked: s_ = i.links[0].from_socket; v = nt.nodes.new("ShaderNodeVectorMath"); v.operation = "SCALE"; nt.links.new(s_, v.inputs[0]); v.inputs["Scale"].default_value = base; nt.links.new(v.outputs[0], i)
        else: i.default_value = [c*base for c in i.default_value[:3]]+[1.]
    return q
def tone_mesh(o, base=1., spec=1., tag="t", skip=("pupil",)):
    for i, m in enumerate(list(o.data.materials)):
        if m and not any(k in m.name for k in skip): o.data.materials[i] = toned(m, base, spec, tag)
    o["army_fine"] = 1.
def checker(nt, x, y, q):
    """0/1 squares and a thin seam"""
    sx, sy = x/q+.5, y/q+.5; par = (sx._m("FLOOR")+sy._m("FLOOR"))._m("FLOORED_MODULO", 2.); ed = .5-(sx._m("FRACT")-.5).abs().max((sy._m("FRACT")-.5).abs()); return par, 1-ed.step(.022, .034)
def m_petal(k=0):
    """the chessboard of the ceilings: white and black marble squares in a gold net, in the coordinates of the whole disc"""
    q, A_, B_, VA, VB, mt, ro = [(3.05, ((.80, .78, .74), (.62, .62, .62)), ((.012, .012, .015), (.035, .032, .032)), (.26, .27, .30), (.62, .43, .19), 0., .07), (2.25, ((1., .74, .32), (.92, .58, .20)), ((.012, .012, .015), (.03, .027, .027)), (.45, .22, .07), (.62, .43, .19), 1., .10), (4.6, ((.82, .80, .76), (.66, .66, .66)), ((.055, .16, .15), (.02, .07, .07)), (.26, .27, .30), (.72, .55, .28), 0., .06), (1.9, ((.80, .78, .74), (.62, .62, .62)), ((.012, .012, .015), (.035, .032, .032)), (.26, .27, .30), (.62, .43, .19), 0., .07)][k]
    m, nt = mat("RK_petal%d" % k); R, P = rest(nt); x, y, z = xyz(nt, R); par, seam = checker(nt, x, y, q); v = (nz(nt, R, .17, 8., .60, 1.4)-.5).abs().step(.014, .0); f = nz(nt, R, 1.6, 6., .68); v2 = (nz(nt, vm(nt, "ADD", R, (9, 4, 2)), .42, 8., .62, 1.)-.5).abs().step(.011, .0); gl = inst(nt, "rk_glow")
    w = mixc(nt, (v*.7).max(v2*.35), mixc(nt, f.step(.35, .7), *A_), VA); k = mixc(nt, (v*.9).max(v2*.4), mixc(nt, f.step(.4, .7), *B_), VB); c = mixc(nt, par, w, k); c = mixc(nt, seam, c, (1., .60, .17))
    finish(nt, bsdf(nt, Base_Color=c, Metallic=(seam*.8).max((1-par)*mt), Roughness=f.step(.3, .7, ro, ro+.15)+seam*.12, Normal=bump(nt, seam*-1+f*.08, .5, .08), Emission_Color=(1., .45, .09), Emission_Strength=seam*(gl*2.+.25))); return m
def m_black():
    m, nt = mat("RK_blackmarble"); R, P = rest(nt); v = (nz(nt, R, .13, 8., .60, 1.4)-.5).abs().step(.013, .0); finish(nt, bsdf(nt, Base_Color=mixc(nt, v, (.016, .016, .019), (.50, .36, .17)), Roughness=.14, Metallic=v*.5)); return m
def m_ember_inside():
    """broken face of the obsidian: black glass, shell ripples, ember only in the cracks and in some deep places"""
    m, nt = mat("RK_ember_inside"); P = out(node(nt, "ShaderNodeTexCoord"), "Object"); gl = inst(nt, "army_glow"); n1 = nz(nt, P, 5., 4., .6, .6)
    def ck(sc, w_, wa, o_=0.):
        v = node(nt, "ShaderNodeTexVoronoi", {"Scale": sc}, feature="DISTANCE_TO_EDGE"); put(nt, vm(nt, "ADD", vm(nt, "ADD", P, (o_, o_, o_)), vm(nt, "SCALE", vm(nt, "SUBTRACT", nz(nt, P, sc*2.6, 6., .72, col=True), (.5, .5, .5)), wa)), v.inputs["Vector"]); d = out(v); return d.step(w_, 0.)._m("POWER", 1.6), d.step(w_*7, 0.)._m("POWER", 3.)
    a1, h1 = ck(10., .026, .085); a2, h2 = ck(34., .030, .026, 3.1); live = nz(nt, P, 7., 3.).step(.38, .60); deep = n1.step(.60, .78); h = ((a1*(live*.75+.25)).max(a2*live*.62)+h1*.20*live+deep*.28).min(1); n = node(nt, "ShaderNodeValToRGB"); put(nt, h, n.inputs[0]); e = n.color_ramp
    while len(e.elements) < 5: e.elements.new(.5)
    for i, (p, c) in enumerate(army.FIRE): e.elements[i].position = p; e.elements[i].color = (*c, 1)
    rp = (nz(nt, P, 3.1, 1.)*150).sin()*.10+nz(nt, P, 90., 4., .7)*.10; finish(nt, bsdf(nt, Base_Color=(.012, .010, .011), Roughness=.09, IOR=1.6, Normal=bump(nt, rp+n1*.8-h*.6, .6, .012), Emission_Color=E(nt, n.outputs[0]), Emission_Strength=h**1.7*(gl*2.2+1.1))); return m

def m_turn():
    """every second tile of the well: white marble while we are inside, black marble once the castle is open: the tunnel becomes a chessboard"""
    m, nt = mat("RK_turn"); R, P = rest(nt); k = keyed(nt, "turn", [(HIT-1, 0), (HIT+6, 1), (SNAP+14, 1), (SNAP+20, 0)], "LINEAR"); f = nz(nt, P, 1.4, 6., .66); v = (nz(nt, R, .17, 8., .6, 1.4)-.5).abs().step(.014, .0)
    w = mixc(nt, v*.6, mixc(nt, f.step(.35, .7), (.78, .76, .72), (.60, .59, .56)), (.28, .29, .31)); b = mixc(nt, v*.9, mixc(nt, f.step(.4, .7), (.011, .011, .014), (.032, .030, .030)), (.62, .43, .19))
    finish(nt, bsdf(nt, Base_Color=mixc(nt, k, w, b), Roughness=f.step(.3, .7, .10, .30), Normal=bump(nt, f, .4, .06))); return m
