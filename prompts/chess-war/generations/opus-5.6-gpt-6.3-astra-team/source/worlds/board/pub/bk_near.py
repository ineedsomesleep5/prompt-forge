"""the sea of clouds deep under the board, seen under the lens in 1703-1800 and 1-19, both worlds the same: the board floats high above it.
pano.py (mode "deep") renders the real volume ONCE from the lens place of frame 1; a flat plane down there carries the picture: no shell, no edges, right parallax"""
from bk_scene import *
from bk_nearc import *
ON = os.environ.get("BK_NEAR", "1") == "1"; SPAN = (-2, 19)                      # frames of the opening in which it can be seen
def front(P): return np.hypot(P[:, 0]-2.4, P[:, 1]+66.) < 112.                   # here no soft puff may lie: nothing carries it any more
def mask(T, n, nt, lat, P):
    """1 where the sea round the board opens onto the deep one"""
    v = nt.nodes.new("ShaderNodeValue"); v.name = "deep"; o = v.outputs[0]; o.default_value = 1.
    if T["world"] == "board":
        for f, x in ((SPAN[1], 1.), (SPAN[1]+1, 0.)): o.default_value = x; o.keyframe_insert("default_value", frame=f)
    return n.mul(o, n.mr(n.add(lat, n.mul(n.sub(n.noise(P, .06, 4., .62), .5), 14.)), LAT[1], LAT[0]))
def deep(T, name):
    """-> object, material"""
    import bk_clouds as C; m, n = army._begin(name+"_deep"); nt = m.node_tree; val = lambda nm, v: (lambda k: (setattr(k, "name", nm), setattr(k.outputs[0], "default_value", v), k.outputs[0])[2])(nt.nodes.new("ShaderNodeValue")); a = math.radians(DP); P = n("ShaderNodeNewGeometry", out=None).outputs["Position"]
    d = n.v("SUBTRACT", P, C.PC); dot = lambda w: n.v("DOT_PRODUCT", d, w).node.outputs[1]; k = n.m("DIVIDE", .5/math.tan(math.radians(DA/2)), n.mx(dot((0., cos(a), -sin(a))), 1.)); img = bpy.data.images.load(os.path.join(C.PCACHE, "pano_deep.exr"), check_existing=True); img.colorspace_settings.name = "Non-Color"; img.alpha_mode = "CHANNEL_PACKED"
    im = n("ShaderNodeTexImage", n("ShaderNodeCombineXYZ", n.add(n.mul(dot((1., 0., 0.)), k), .5), n.add(n.mul(dot((0., sin(a), cos(a))), k), .5)), out=None, image=img, extension="EXTEND", interpolation="Cubic"); c = n("ShaderNodeSeparateColor", im.outputs[0], out=None).outputs; e = 6.4/pi
    sc_ = nt.nodes.new("ShaderNodeRGB"); sc_.name = "skyc"; sc_.outputs[0].default_value = (*C.SKY_D, 1); val("hazeday", 1.); col = n.v("ADD", n.v("ADD", n.sc((e, .61*e, .37*e), n.mul(c[0], val("sun", 1.))), n.sc(sc_.outputs[0], n.mul(c[1], val("sky", 1.)))), n.sc((.56, .42, .42), n.mul(c[2], nt.nodes["sun"].outputs[0]))); army._end(n, n("ShaderNodeEmission", Color=n.sc(col, n.m("DIVIDE", 1., n.mx(im.outputs[1], .35))), Strength=1.))
    z = DZ-12.; me = bpy.data.meshes.new(name+"_deep"); me.from_pydata([(-420, -470, z), (420, -470, z), (420, 330, z), (-420, 330, z)], [], [(0, 1, 2, 3)]); me.materials.append(m); o = obj(name+"_deep", me, "BD_env"); o.visible_shadow = o.visible_diffuse = o.visible_transmission = o.visible_glossy = False
    if T["world"] == "board": hide(o, [SPAN], -2, 152)
    return o, m
