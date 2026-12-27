"""sky of board and king: sunrise photo sky (Poly Haven, CC0) that can fade to a procedural starry night. setup(scene, day) -> dict of keyable things"""
import bpy, os, math
from army import N
P = r"{{FOLDER}}"; SRC = P+r"\worlds\board\cache\sky_top.exr"
SUN_U = .605                                                  # where the sun stands in the photo (0..1)
SUN_AZ = math.radians(float(os.environ.get("BK_AZ", 166))); SKY_AZ = math.radians(float(os.environ.get("BK_SKY", 112)))                                 # direction TO the sun seen from the board: 180 = -x (a-file side), towards +y = black's side
SUN_EL = math.radians(float(os.environ.get("BK_EL", 14)))
def sun_dir(el=SUN_EL): return (math.cos(SUN_AZ)*math.cos(el), math.sin(SUN_AZ)*math.cos(el), math.sin(el))
MOON_AZ, MOON_EL = math.radians(27), math.radians(21)        # the eclipse of the finale, behind the black army
MOON = (math.cos(MOON_AZ)*math.cos(MOON_EL), math.sin(MOON_AZ)*math.cos(MOON_EL), math.sin(MOON_EL))
def sky_group(lite=False):
    """input: direction. output: colour of the sky there (day photo and night, mixed by the node BD_DAY)"""
    NM = "BD_HAZE" if lite else "BD_SKY"; g = bpy.data.node_groups.get(NM)
    if g: return g
    g = bpy.data.node_groups.new(NM, "ShaderNodeTree"); g.interface.new_socket("Vector", in_out="INPUT", socket_type="NodeSocketVector"); g.interface.new_socket("Color", in_out="OUTPUT", socket_type="NodeSocketColor"); n = N(g); d = n("NodeGroupInput", out=0); t = g; day = 1.
    img = bpy.data.images.load(SRC, check_existing=True); img.colorspace_settings.name = "Linear Rec.709"
    sp = n("ShaderNodeSeparateXYZ", d, out=None); az = n.m("ARCTAN2", sp.outputs[1], sp.outputs[0]); el = n.mul(n.m("ABSOLUTE", n.m("ARCSINE", sp.outputs[2])), n.m("SUBTRACT", 1., n.mul(n.m("LESS_THAN", sp.outputs[2], 0.), .55)))
    u = n.m("FRACT", n.add(n.mul(n.sub(SKY_AZ, az), 1/(2*math.pi)), SUN_U+1.)); v = n.sub(1., n.mul(n.sub(.5, n.mul(el, 1/math.pi)), 4096/2200.))           # photo: u runs clockwise
    im = n("ShaderNodeTexImage", n("ShaderNodeCombineXYZ", u, n.mx(v, .002)), out=0, image=img, extension="EXTEND", interpolation="Cubic")
    im = n.mix(1., im, (9., 9., 9.), "DARKEN")
    # grade: deep blue-violet above, orange fire at the horizon round the sun
    hs = n("ShaderNodeHueSaturation", Hue=.5, Saturation=1.45, Value=1., Fac=1., Color=im); im = n("ShaderNodeGamma", hs, 1.32); e01 = n.m("MAXIMUM", sp.outputs[2], 0.); da = n.v("DOT_PRODUCT", d, (math.cos(SKY_AZ)*.999, math.sin(SKY_AZ)*.999, .045)).node.outputs[1]
    im = n.mix(1., im, n.ramp(e01, (0., (1.25, .62, .30)), (.10, (.92, .56, .42)), (.30, (.42, .42, .62)), (.75, (.16, .23, .46))), "MULTIPLY"); im = n.mix(1., im, n.mix(n.add(n.mul(n.mr(da, .55, 1.), n.mr(e01, .45, .0), .62), n.mul(n.m("POWER", n.m("MAXIMUM", da, 0.), 260.), 1.6)), (0, 0, 0), (1.7, .62, .13)), "ADD")
    # night: deep blue, stars in two sizes, a soft milky way
    up = n.m("ABSOLUTE", sp.outputs[2]); base = n.ramp(up, (0., (.050, .066, .125)), (.18, (.021, .031, .078)), (.7, (.006, .010, .032)))
    if lite: night = base                                                          # clouds in the haze: no stars
    else:
        band = n.m("ABSOLUTE", n.v("DOT_PRODUCT", d, (.55, -.38, .74)).node.outputs[1]); mw = n.mul(n.mr(band, .34, .0), n.mr(n.noise(d, 3.2, 7., .62, .4), .38, .75)); base = n.mix(n.mul(mw, .8), base, (.060, .055, .105))
        def stars(sc, r, k, st): vo = n("ShaderNodeTexVoronoi", d, Scale=sc, out=None); c = n("ShaderNodeSeparateColor", vo.outputs[1], out=None); return n.mul(n.mr(vo.outputs[0], r, r*.35), n.m("POWER", c.outputs[0], k), st)
        st = n.add(stars(260., .10, 5., 3.2), stars(90., .055, 7., 11.), n.mul(stars(420., .16, 2.5, 1.1), n.add(mw, .2)))
        st = n.mix(n.noise(d, 40., 0.), n.mix(st, (0, 0, 0), (.7, .82, 1.)), n.mix(st, (0, 0, 0), (1., .85, .68))); night = n.mix(1., base, st, "ADD")
    md = n.m("MAXIMUM", n.v("DOT_PRODUCT", d, MOON).node.outputs[1], 0.); ha = n.add(n.mul(n.m("POWER", md, 9.), .055), n.mul(n.m("POWER", md, 70.), .16)); night = n.mix(1., night, n.mix(ha, (0, 0, 0), (.42, .60, 1.)), "ADD")
    k = t.nodes.new("ShaderNodeValue"); k.name = "BD_DAY"; k.outputs[0].default_value = day; o = n("NodeGroupOutput", out=None); n.put(o.inputs[0], n.mix(k.outputs[0], night, n.mix(1., im, (.62, .62, .62), "MULTIPLY"))); return g
def setup(s, day=1.):
    g = sky_group(); w = bpy.data.worlds.new("BD_world"); s.world = w; w.use_nodes = True; t = w.node_tree; t.nodes.clear(); n = N(t); q = n("ShaderNodeGroup", out=None, node_tree=g); n.put(q.inputs[0], n("ShaderNodeTexCoord", out=0)); o = n("ShaderNodeOutputWorld", out=None); n.put(o.inputs[0], n("ShaderNodeBackground", Color=q.outputs[0], Strength=1.)); k = g.nodes["BD_DAY"]
    w.cycles.sampling_method = "MANUAL"; w.cycles.sample_map_resolution = 1024
    l = bpy.data.lights.new("BD_sun", "SUN"); l.energy = float(os.environ.get("BK_SUN", 13)); l.angle = math.radians(.7); l.color = (1., .60, .28); so = bpy.data.objects.new("BD_sun", l); s.collection.objects.link(so)
    from mathutils import Vector
    so.rotation_euler = Vector(sun_dir()).to_track_quat("Z", "Y").to_euler(); return dict(world=w, day=k, sun=so)
