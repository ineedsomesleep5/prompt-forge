"""ADAM: small tools for the build (node language from shared/gate.py), and the one switch for colour: STATE"""
import bpy, os, sys, math, random
import numpy as np
from mathutils import Vector, Matrix, Quaternion
HERE = os.path.dirname(os.path.abspath(__file__)); HERE = os.path.dirname(HERE) if os.path.basename(HERE) in ("pub", "pieces_src") else HERE; ROOT = os.path.dirname(os.path.dirname(HERE)); SH = os.path.join(ROOT, "shared")
if SH not in sys.path: sys.path.insert(0, SH)
import gate, look
from gate import E, put, node, out, xyz, vec, vm, keyed, set_interp, fcurves
from ad_time import *
DATA = os.path.join(HERE, "data"); TEX = os.path.join(HERE, "tex")
SUN = Vector((-.78, -.24, .55)).normalized()                                     # direction TO the sun: from the left, 34 degrees high, a little behind the lens
SUN_E, SUN_C = 4.6, (1., .84, .62)
SUN_LOW, GOLD_E, GOLD_C = Vector((-.79, -.40, .37)).normalized(), 6.6, (1., .69, .37)   # until the touch: a low golden sun from the side
STORM = [(1280, 0.), (1297, .50), (1312, .88), (1328, 1.), (1388, 1.), (1432, .80), (1476, .80), (1482, 0.)]      # the thunderstorm: what the ring has not painted yet stays blue-black
SHEET = [(1304, 676, 1450), (1312, -676, 1450), (1321, 430, 900), (1329, -40, 640), (1337, 330, 420), (1345, 60, 380), (1352, 280, 640), (1360, -40, 330), (1367, 250, 420), (1376, 60, 600), (1383, 230, 330)]   # lightning inside the clouds: frame, x, y
SHEET_ENV = ((-1, 0.), (0, 1.), (1, .30), (2, .85), (3, .48), (4, .20), (6, 0.))
SPARK = [(1316, 0.), (1326, .35), (1332, .7), (1336, .55), (1341, 1.), (1346, .75), (1350, 1.1), (1355, .8), (1360, 1.2), (1364, .9), (1368, 1.15), (1372, .80), (1376, 1.05), (1379, .75), (1382, 1.0), (1385, .45), (1387, .08), (1388, .05), (1389, 0.)]
SKY_AMB = (.40, .42, .43)                                                        # mean radiance of the sky

def col(name):
    c = bpy.data.collections.get("AD_"+name)
    if not c: c = bpy.data.collections.new("AD_"+name); bpy.context.scene.collection.children.link(c)
    return c
def obj(name, data, c="misc", loc=(0, 0, 0)):
    o = bpy.data.objects.new("AD_"+name, data); col(c).objects.link(o); o.location = loc; return o
def mesh_np(name, V, F, mats=(), smooth=True, attrs=None):
    """V (n,3); F (m,3) or (m,4) or list of both; attrs {name: (n,) | (n,3)} on the points"""
    me = bpy.data.meshes.new("AD_"+name); V = np.asarray(V, np.float32); L = F if isinstance(F, (list, tuple)) else [F]; L = [np.asarray(f, np.int32) for f in L if len(f)]
    me.vertices.add(len(V)); me.vertices.foreach_set("co", V.ravel()); lv = np.concatenate([f.ravel() for f in L]); tot = np.concatenate([np.full(len(f), f.shape[1], np.int32) for f in L]); st = np.concatenate([[0], np.cumsum(tot)[:-1]]).astype(np.int32)
    me.loops.add(len(lv)); me.loops.foreach_set("vertex_index", lv); me.polygons.add(len(tot)); me.polygons.foreach_set("loop_start", st); me.update(calc_edges=True)
    if smooth: me.shade_smooth()
    for k, a in (attrs or {}).items():
        a = np.asarray(a, np.float32)
        if a.ndim == 1: me.attributes.new(k, "FLOAT", "POINT").data.foreach_set("value", a)
        else: me.attributes.new(k, "FLOAT_VECTOR", "POINT").data.foreach_set("vector", a.ravel())
    for m in mats: me.materials.append(m)
    return me
def points_np(name, P, attrs=None):
    me = bpy.data.meshes.new("AD_"+name); P = np.asarray(P, np.float32); me.vertices.add(len(P)); me.vertices.foreach_set("co", P.ravel())
    for k, a in (attrs or {}).items():
        a = np.asarray(a, np.float32)
        if a.ndim == 1: me.attributes.new(k, "FLOAT", "POINT").data.foreach_set("value", a)
        else: me.attributes.new(k, "FLOAT_VECTOR", "POINT").data.foreach_set("vector", a.ravel())
    return me
def mat(name):
    m = bpy.data.materials.new("AD_"+name)
    if m.node_tree is None: m.use_nodes = True
    m.node_tree.nodes.clear(); m.cycles.emission_sampling = "NONE"; return m, m.node_tree
def finish(nt, sh, vol=None, disp=None):
    o = node(nt, "ShaderNodeOutputMaterial")
    for k, v in ((0, sh), (1, vol), (2, disp)):
        if v is not None: put(nt, v.outputs[0] if isinstance(v, bpy.types.Node) else v, o.inputs[k])
def attr(nt, name, k=2): return out(node(nt, "ShaderNodeAttribute", attribute_name=name), k)      # 0 colour, 1 vector, 2 value
def geom(nt, k): return out(node(nt, "ShaderNodeNewGeometry"), k)                                    # 0 position 1 normal 3 true normal 4 incoming 5 parametric 6 backfacing 7 pointiness
def noise(nt, v, sc, det=3., rough=.5, color=False, lac=2., ty=None):
    n = node(nt, "ShaderNodeTexNoise", {"Vector": v, "Scale": sc, "Detail": det, "Roughness": rough, "Lacunarity": lac}); return out(n, 1 if color else 0)
def voro(nt, v, sc, feature="F1", rnd=1.): return node(nt, "ShaderNodeTexVoronoi", {"Vector": v, "Scale": sc, "Randomness": rnd}, feature=feature)
def mixc(nt, f, a, b):
    n = nt.nodes.new("ShaderNodeMix"); n.data_type = "RGBA"; put(nt, f, n.inputs[0]); [put(nt, (*v, 1.) if isinstance(v, tuple) and len(v) == 3 else v, n.inputs[6+i]) for i, v in enumerate((a, b))]; return out(n, 2)
def ramp(nt, f, *st):
    n = node(nt, "ShaderNodeValToRGB", {0: f}); r = n.color_ramp
    while len(r.elements) < len(st): r.elements.new(.5)
    for e, (p, c) in zip(r.elements, st): e.position = p; e.color = (*c, 1)
    return out(n, 0)
def bump(nt, h, st=1., dist=1., nrm=None):
    n = node(nt, "ShaderNodeBump", {"Height": h, "Strength": st, "Distance": dist})
    if nrm is not None: put(nt, nrm, n.inputs["Normal"])
    return out(n)
def mixs(nt, f, a, b):
    n = node(nt, "ShaderNodeMixShader", {0: f}); s = lambda x: x.outputs[0] if isinstance(x, bpy.types.Node) else x; put(nt, s(a), n.inputs[1]); put(nt, s(b), n.inputs[2]); return n
def lin(h): return tuple(((int(h[i:i+2], 16)/255)/12.92 if int(h[i:i+2], 16)/255 <= .04045 else ((int(h[i:i+2], 16)/255+.055)/1.055)**2.4) for i in (0, 2, 4))
PIG = [lin(h) for h in ("1F2FBF", "D93A1E", "F2B31A", "1E9E5A", "7A2FA8", "19A7B8", "E0457B", "F07A12")]                  # ultramarine, vermilion, gold, emerald, violet, turquoise, rose, orange
def key(o, path, keys, interp="BEZIER", idx=-1):
    for f, v in keys:
        if idx >= 0: getattr(o, path)[idx] = v
        else: setattr(o, path, v)
        o.keyframe_insert(path, frame=f, index=idx)
    set_interp(o, interp, path)
def show(o, a, b):
    """visible only in frames a..b"""
    for f, v in ((a-1, True), (a, False), (b, False), (b+1, True)): o.hide_render = o.hide_viewport = v; o.keyframe_insert("hide_render", frame=f); o.keyframe_insert("hide_viewport", frame=f)
    set_interp(o, "CONSTANT", "hide_")
def geo_tree(name):
    g = bpy.data.node_groups.new("AD_"+name, "GeometryNodeTree"); g.is_modifier = True; g.interface.new_socket("Geometry", in_out="INPUT", socket_type="NodeSocketGeometry"); g.interface.new_socket("Geometry", in_out="OUTPUT", socket_type="NodeSocketGeometry"); return g, node(g, "NodeGroupInput"), node(g, "NodeGroupOutput")
def gattr(g, name, ty="FLOAT"): return out(node(g, "GeometryNodeInputNamedAttribute", {"Name": name}, data_type=ty))
def frame_value(g): return out(node(g, "GeometryNodeInputSceneTime"), "Frame")

# ------------------------------------------------------------------ THE COLOUR OF THE WORLD: every material sends its colour through this
# 1322-1366 the colour runs out, from the horizon into the gap; at 1389 the gap has it all; from 1428 the ring gives it back
def state_group():
    g = bpy.data.node_groups.get("AD_STATE")
    if g: return g
    g = bpy.data.node_groups.new("AD_STATE", "ShaderNodeTree")
    for n, t, d in (("Color", "NodeSocketColor", "INPUT"), ("Position", "NodeSocketVector", "INPUT"), ("Color", "NodeSocketColor", "OUTPUT"), ("Sat", "NodeSocketFloat", "OUTPUT"), ("Front", "NodeSocketFloat", "OUTPUT"), ("Paint", "NodeSocketFloat", "OUTPUT")): g.interface.new_socket(n, in_out=d, socket_type=t)
    i, o = node(g, "NodeGroupInput"), node(g, "NodeGroupOutput"); C, P = E(g, i.outputs[0]), E(g, i.outputs[1])
    d = vm(g, "LENGTH", vm(g, "SUBTRACT", P, tuple(G)), o=1).min(4200.); wob = noise(g, P, .012, 3., .55); wob2 = noise(g, P, .09, 2.)
    # drain: everything outside radius D is grey. D is keyed as log2 so that the front moves evenly for the eye
    D = keyed(g, "drain", [(F_DRAIN0-5, 19.), (F_DRAIN0, 13.0), (1336, 9.2), (1350, 6.6), (F_DRAIN1, 2.2), (F_DRAIN1+8, -3.)], "BEZIER"); ld = d.max(.05)._m("LOGARITHM", 2.)+(wob-.5)*1.5+(wob2-.5)*.35
    keep = (ld-D).step(-.55, .35, 1., 0.)
    # ring: horizontal distance from the touch, painted inside
    x, y, z = xyz(g, P); r = ((x*x+y*y).sqrt()+z.abs()*.35)*(1+(wob-.5)*.35); R = keyed(g, "ring", list(RING)+[(1500, 16000.)], "LINEAR")
    back = (r-R)/(R*.05+6); paint = back.step(-1., 0., 1., 0.); front = back.step(-2.6, -.2, 0., 1.)*back.step(-.2, .5, 1., 0.)*R.step(100, 260)
    sat = keep.max(paint); lum = vm(g, "DOT_PRODUCT", C, (.30, .52, .18), o=1); grey = vm(g, "SCALE", (.98, .99, 1.02), (lum+.02)*1.02)
    put(g, mixc(g, sat, grey, C), o.inputs[0]); put(g, sat, o.inputs[1]); put(g, front, o.inputs[2]); put(g, paint, o.inputs[3]); return g
def wide(nt, P):
    """0..1: how strongly the ring still glows on what it has just painted: 1 at its front, 0 at a third of its radius and outside"""
    x, y, z = xyz(nt, P); R = keyed(nt, "ring2", list(RING)+[(1500, 16000.)], "LINEAR"); r = (x*x+y*y).sqrt()+z.abs()*.35; q = r/R.max(1.); return q.step(.38, .92)*q.step(.97, 1.01, 1., 0.)*R.step(130, 230)
def state(nt, c, P=None):
    """colour -> colour in this frame. returns colour, saturation 0..1, front of the ring 0..1"""
    n = nt.nodes.new("ShaderNodeGroup"); n.node_tree = state_group(); put(nt, (*c, 1.) if isinstance(c, tuple) and len(c) == 3 else c, n.inputs[0]); put(nt, geom(nt, 0) if P is None else P, n.inputs[1]); state.paint = out(n, 3); return out(n, 0), out(n, 1), out(n, 2)
def storm(nt):
    """0 day .. 1 thunderstorm, for the thing whose state() was asked last: what the ring has painted is out of the storm"""
    return keyed(nt, "storm", STORM, "LINEAR")*(1-state.paint)
def sheet(nt, P, rad=230.):
    """lightning inside the clouds, 0 .. 1 at P (three slots, each jumps to its next place while it is dark)"""
    x, y, z = xyz(nt, P); L = None
    for k in range(3):
        ev = SHEET[k::3]; X = keyed(nt, "shx%d" % k, [(f-2, float(a)) for f, a, b in ev], "CONSTANT"); Y_ = keyed(nt, "shy%d" % k, [(f-2, float(b)) for f, a, b in ev], "CONSTANT"); I = keyed(nt, "shi%d" % k, [(f+d, v) for f, a, b in ev for d, v in SHEET_ENV], "LINEAR")
        e = (((x-X)**2.+(y-Y_)**2.)*(-1./rad**2)).exp()*I; L = e if L is None else L+e
    return L
def spark_col(nt):
    """gold while the last colours run into the gap, blue-white for the last arcs"""
    return mixc(nt, keyed(nt, "sparkblue", [(1360, 0.), (1370, 1.), (1388, 1.), (1389, 0.)], "LINEAR"), (1., .68, .34), (.58, .78, 1.08))
def gloom(nt, c, P=None, lo=.13, near=26.):
    """water, threads and rags that shine by themselves: in the storm they are dark blue, and gold round the spark"""
    P = geom(nt, 0) if P is None else P; lum = vm(nt, "DOT_PRODUCT", c, (.3, .5, .2), o=1); d = vm(nt, "LENGTH", vm(nt, "SUBTRACT", P, tuple(G)), o=1); g = (d*(-1/near)).exp()*keyed(nt, "spark", SPARK, "LINEAR")
    return mixc(nt, storm(nt), c, vm(nt, "ADD", vm(nt, "SCALE", (.48, .68, 1.), lum*(lo+sheet(nt, P)*.5)), vm(nt, "SCALE", spark_col(nt), lum*g*2.4)))
def soft_light(l, smooth):
    """a lamp whose light falls off with the distance, not with its square"""
    if l.node_tree is None: l.use_nodes = True
    lt = l.node_tree; lt.nodes.clear(); fo = node(lt, "ShaderNodeLightFalloff", {"Strength": 1., "Smooth": smooth}); em = node(lt, "ShaderNodeEmission", {0: (1, 1, 1, 1)}); lt.links.new(fo.outputs["Linear"], em.inputs[1]); lt.links.new(em.outputs[0], node(lt, "ShaderNodeOutputLight").inputs[0])
