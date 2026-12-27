"""World queen: helpers and materials. Units: queen 100 high, foot at the origin, clouds around z = 0, moon in +Y"""
import bpy, math, os, sys, random
import numpy as np
from mathutils import Vector, Matrix, Quaternion
import army, gate, look
from gate import E, put, node, out, xyz, vec, vm, keyed, fcurves, set_interp
def geo_tree(name):
    g = bpy.data.node_groups.new(name, "GeometryNodeTree"); g.is_modifier = True
    g.interface.new_socket("Geometry", in_out="INPUT", socket_type="NodeSocketGeometry"); g.interface.new_socket("Geometry", in_out="OUTPUT", socket_type="NodeSocketGeometry"); return g, node(g, "NodeGroupInput"), node(g, "NodeGroupOutput")
def frame_value(g): return out(node(g, "GeometryNodeInputSceneTime"), "Frame")
HERE = os.path.dirname(os.path.abspath(__file__)); GEO = os.path.join(HERE, "geo"); TAU = 2*math.pi
S = 100/.9; SQ = .56*S                                                       # scale of the pieces, edge of a board square (62.2)
MOON = Vector((0, math.cos(math.radians(16)), math.sin(math.radians(16))))
COL = {}; ANSWER_ = 1328
DENS = .22
def col(name):
    if name not in COL: c = bpy.data.collections.new("QN_"+name); bpy.context.scene.collection.children.link(c); COL[name] = c
    return COL[name]
def obj(name, data, c="misc", loc=(0, 0, 0)): o = bpy.data.objects.new("QN_"+name, data); col(c).objects.link(o); o.location = loc; return o
def show(o, a, b, first=1100, last=1600):
    """visible in frames a..b only"""
    for f, h in ((first, a > first), (a, False), (b+1, True)):
        if f <= last: o.hide_render = o.hide_viewport = h; o.keyframe_insert("hide_render", frame=f); o.keyframe_insert("hide_viewport", frame=f)
    set_interp(o, "CONSTANT", "hide_")
def key(o, path, keys, interp="BEZIER", idx=-1):
    for f, v in keys:
        if idx >= 0: getattr(o, path)[idx] = v; o.keyframe_insert(path, index=idx, frame=f)
        else: setattr(o, path, v); o.keyframe_insert(path, frame=f)
    set_interp(o, interp, path)
def mesh_np(name, V, F, mats=(), mi=None, smooth=True, sharp=None):
    F = np.asarray(F, np.int32); me = bpy.data.meshes.new("QN_"+name); me.vertices.add(len(V)); me.vertices.foreach_set("co", np.asarray(V, np.float32).ravel()); k = F.shape[1]
    me.loops.add(F.size); me.loops.foreach_set("vertex_index", F.ravel()); me.polygons.add(len(F)); me.polygons.foreach_set("loop_start", np.arange(0, F.size, k, dtype=np.int32))
    for m in mats: me.materials.append(m)
    if mi is not None: me.polygons.foreach_set("material_index", np.asarray(mi, np.int32))
    me.update(calc_edges=True)
    if smooth: me.shade_smooth()
    if sharp: me.set_sharp_from_angle(angle=math.radians(sharp))
    return me
def quads_tris(Q):
    """quads with a repeated corner -> clean quads and triangles"""
    a, b, c, d = Q.T; e = (a == b).astype(int)+(b == c)+(c == d)+(d == a); q = Q[e == 0]; t = Q[e == 1]; r = np.empty((len(t), 3), np.int32)
    for i, m in enumerate((t[:, 0] == t[:, 1], t[:, 1] == t[:, 2], t[:, 2] == t[:, 3], t[:, 3] == t[:, 0])): keep = [k for k in range(4) if k != (i+1) % 4]; r[m] = t[m][:, keep]
    return q, r
def points(name, P, R, mat, c="misc", attrs=None):
    """a real point cloud (perfect spheres, very cheap): mesh of loose vertices + geometry nodes"""
    me = bpy.data.meshes.new("QN_"+name); me.vertices.add(len(P)); me.vertices.foreach_set("co", np.asarray(P, np.float32).ravel()); me.attributes.new("rad", "FLOAT", "POINT").data.foreach_set("value", np.asarray(R, np.float32))
    for k, v in (attrs or {}).items():
        v = np.asarray(v, np.float32)
        if v.ndim == 1: me.attributes.new(k, "FLOAT", "POINT").data.foreach_set("value", v)
        else: me.attributes.new(k, "FLOAT_VECTOR", "POINT").data.foreach_set("vector", v.ravel())
    me.materials.append(mat); o = obj(name, me, c); return o
def attr(g, name, ty="FLOAT"): return out(node(g, "GeometryNodeInputNamedAttribute", {"Name": name}, data_type=ty))
def points_mod(o, build=None):
    """build(g, pos, rad) -> (pos, rad) expressions; ends in Points + material"""
    g, gi, go = geo_tree(o.name+"_gn"); pos = out(node(g, "GeometryNodeInputPosition")); rad = attr(g, "rad")
    if build: pos, rad = build(g, pos, rad)
    p = node(g, "GeometryNodeMeshToPoints"); g.links.new(gi.outputs[0], p.inputs["Mesh"]); put(g, pos, p.inputs["Position"]); put(g, rad, p.inputs["Radius"])
    m = node(g, "GeometryNodeSetMaterial"); m.inputs["Material"].default_value = o.data.materials[0]; g.links.new(p.outputs[0], m.inputs["Geometry"]); g.links.new(m.outputs[0], go.inputs[0]); o.modifiers.new("pts", "NODES").node_group = g; return g
def core_glow(nt, keys):
    """metal that looks at the blast is hot: white gold near the heart, amber further out"""
    P, N = geom(nt, 0), geom(nt, 1); d = vm(nt, "SUBTRACT", (0, 0, 66), P); L = vm(nt, "LENGTH", d, o=1); c = vm(nt, "DOT_PRODUCT", N, vm(nt, "NORMALIZE", d), o=1).step(-.15, 1., 0., 1., "LINEAR"); k = keyed(nt, "hot", keys, "LINEAR"); return (c*c*c*(L*-.0095).exp()*1.25+(L*-.030).exp()*.38)*k
def _acos(s): return s._m('ARCCOSINE')
E.acos_ = _acos
def smst(x, a, b): t = min(1., max(0., (x-a)/(b-a))); return t*t*(3-2*t)

# ------------------------------------------------------------------ materials
def mat(name):
    m = bpy.data.materials.new("QN_"+name)
    if m.node_tree is None: m.use_nodes = True
    m.node_tree.nodes.clear(); m.cycles.emission_sampling = "NONE"; return m, m.node_tree
def finish(nt, sh, vol=None):
    o = node(nt, "ShaderNodeOutputMaterial")
    if sh is not None: nt.links.new(sh.outputs[0], o.inputs[0])
    if vol is not None: nt.links.new(vol.outputs[0], o.inputs[1])
def noise(nt, v, sc, det=3., rough=.5, w=None, color=False):
    n = node(nt, "ShaderNodeTexNoise", noise_dimensions="4D" if w is not None else "3D"); put(nt, v, n.inputs["Vector"]); n.inputs["Scale"].default_value = sc; n.inputs["Detail"].default_value = det; n.inputs["Roughness"].default_value = rough
    if w is not None: put(nt, w, n.inputs["W"])
    return out(n, 1 if color else 0)
def ramp(nt, f, *st):
    n = node(nt, "ShaderNodeValToRGB"); put(nt, f, n.inputs[0]); e = n.color_ramp
    while len(e.elements) < len(st): e.elements.new(.5)
    for i, (p, c) in enumerate(st): e.elements[i].position = p; e.elements[i].color = (*c, 1) if len(c) == 3 else c
    return out(n)
def mixc(nt, f, a, b):
    n = node(nt, "ShaderNodeMix", data_type="RGBA")
    for v, i in ((f, 0), ((*a, 1) if isinstance(a, tuple) and len(a) == 3 else a, 6), ((*b, 1) if isinstance(b, tuple) and len(b) == 3 else b, 7)): put(nt, v, n.inputs[i])
    return out(n, 2)
def bump(nt, h, st, dist): return out(node(nt, "ShaderNodeBump", {"Height": h, "Strength": st, "Distance": dist}))
def geom(nt, k): return out(node(nt, "ShaderNodeNewGeometry"), k)
def liquid(name="liquid", ripple=.35, scale=.07, glow=None, rough=.045, flow=0.):
    """liquid gold: mirror, warm, small capillary waves that creep with time"""
    m, nt = mat(name); P = out(node(nt, "ShaderNodeTexCoord"), 3); t = keyed(nt, "creep", [(1150, 0), (1520, 7)], "LINEAR")
    if flow: x, y, z = xyz(nt, out(node(nt, "ShaderNodeAttribute", attribute_name="flow"), 1)); P = vec(nt, x, y, (z-keyed(nt, "run", [(1150, 0), (1520, 370*flow)], "LINEAR"))*.42)
    h = noise(nt, P, scale, 2.5, .5, t)
    f = out(node(nt, "ShaderNodeLayerWeight", {"Blend": .4}), 1); c = mixc(nt, f, (1., .60, .18), (1., .83, .46))
    b = node(nt, "ShaderNodeBsdfPrincipled", {"Base Color": c, "Metallic": 1., "Roughness": rough, "Normal": bump(nt, h, ripple, 1/scale*.12), "Emission Color": (1., .56, .11, 1)})
    if glow is not None: put(nt, glow(nt), b.inputs["Emission Strength"])
    finish(nt, b); return m

# ------------------------------------------------------------------ sky, stars, moon, clouds
def sky(scene):
    w = bpy.data.worlds.new("QN_world"); scene.world = w; w.use_nodes = True; nt = w.node_tree; nt.nodes.clear(); d = vm(nt, "NORMALIZE", out(node(nt, "ShaderNodeTexCoord"), 0)); x, y, z = xyz(nt, d); lp = node(nt, "ShaderNodeLightPath")
    base = ramp(nt, z*.5+.5, (.0, (.010, .016, .040)), (.49, (.045, .085, .19)), (.56, (.016, .036, .105)), (.72, (.0045, .011, .042)), (1., (.0018, .0045, .020)))
    n1 = noise(nt, d, 2.6, 6., .62); band = (x*.62+z*.70-y*.28); b = ((band*2.4)*(band*2.4)*-1).exp()                                  # the milky way: a soft arch with dark lanes
    n2 = noise(nt, d, 5.5, 7., .62); dust = n2.step(.40, .62); mw = b*n1.step(.30, .75)*(.25+dust*.9)
    c = vm(nt, "ADD", base, vm(nt, "SCALE", mixc(nt, n2.step(.35, .7), (.10, .13, .33), (.42, .30, .26)), mw*.42))
    ca = vm(nt, "DOT_PRODUCT", d, tuple(MOON), o=1).min(1.).acos_(); hz = ((ca-.297).max(0)*-13.).exp(); veil = noise(nt, vm(nt, "MULTIPLY", d, (1., 1., 3.2)), 4.5, 6., .62).step(.36, .70); hal = hz*(.30+veil*.95)+((ca-.297).max(0)*-3.4).exp()*(.05+veil*.16)
    c = vm(nt, "ADD", c, vm(nt, "SCALE", mixc(nt, hz, (.20, .34, .75), (.95, .88, .78)), hal*.62*z.step(-.08, .10)))
    # what the metal sees: the same night with broad soft lights in it, so gold has shape
    s1 = noise(nt, vm(nt, "MULTIPLY", d, (1.6, 1.6, 3.4)), 1.15, 2., .5); card = s1.step(.50, .66)*z.step(-.15, .25); warm = noise(nt, vm(nt, "ADD", vm(nt, "MULTIPLY", d, (2., 2., 4.)), (7, 3, 1)), 1., 2., .5).step(.55, .68)
    gl = vm(nt, "ADD", vm(nt, "ADD", vm(nt, "SCALE", base, 1.6), vm(nt, "ADD", vm(nt, "SCALE", vec(nt, .055, .085, .17), z.step(-.05, .3)), vm(nt, "SCALE", vec(nt, .36, .46, .72), z.step(.55, 1.)*keyed(nt, "zenith", [(1300, .22), (1390, .35), (1425, 1.)], "LINEAR")))), vm(nt, "ADD", vm(nt, "SCALE", vec(nt, .50, .68, 1.), card*1.9), vm(nt, "ADD", vm(nt, "SCALE", vec(nt, 1., .62, .28), warm*2.1), vm(nt, "SCALE", mixc(nt, s1.step(.3, .6), (.36, .52, 1.), (1., .74, .42)), ((z-.10)*(z-.10)*-26).exp()*.95))))
    dim = keyed(nt, "mirror", [(ANSWER_, 1.), (ANSWER_+14, .34), (1362, .30), (1386, .9), (1390, 1.15), (1440, 1.), (1500, .8)]); gl = vm(nt, "SCALE", gl, dim)
    isg = out(lp, 3)*1.; bg = node(nt, "ShaderNodeBackground", {0: mixc(nt, isg, c, gl), 1: 1.}); o = node(nt, "ShaderNodeOutputWorld"); nt.links.new(bg.outputs[0], o.inputs[0]); w.cycles.sampling_method = "MANUAL"; w.cycles.sample_map_resolution = 512
def stars(n=16000, R=12000, seed=4):
    g = np.random.default_rng(seed); z = g.uniform(-.12, 1, n); a = g.uniform(0, TAU, n); r = np.sqrt(1-z*z); D = np.stack([r*np.cos(a), r*np.sin(a), z], 1); b = np.abs(D@np.array([.62, -.28, .70])); keep = (g.random(n) < .45+.55*np.exp(-(b*2.4)**2)) & (D@np.array(MOON) < .952); D = D[keep]; n = len(D)
    mag = g.pareto(1.25, n)*.55+.16; mag = np.minimum(mag, 14); rad = R*.00111*(.36+.13*np.log1p(mag)); m, nt = mat("star"); k = node(nt, "ShaderNodeAttribute", attribute_name="mag"); t = node(nt, "ShaderNodeAttribute", attribute_name="tint")
    c = ramp(nt, out(t, 2), (0., (.55, .72, 1.)), (.6, (1., .97, .92)), (1., (1., .72, .42))); e = node(nt, "ShaderNodeEmission", {0: c, 1: out(k, 2)*1.35}); finish(nt, e); o = points("stars", D*R, rad, m, "sky", dict(mag=mag, tint=g.random(n))); points_mod(o)
    for v in ("visible_shadow", "visible_diffuse"): setattr(o, v, False)
    return o
def moon(R=10500, ang=17.):
    """baked photograph of the near side (moon_bake.py), projected on a ball"""
    r = R*math.tan(math.radians(ang)); bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=6, radius=1); o = bpy.context.object; me = o.data; me.shade_smooth(); o.name = "QN_moon"
    for c in list(o.users_collection): c.objects.unlink(o)
    col("sky").objects.link(o); o.location = MOON*R; o.scale = (r,)*3; m, nt = mat("moon"); P = out(node(nt, "ShaderNodeTexCoord"), 3); rt = Vector((1, 0, 0)); up = MOON.cross(rt)*-1; im = bpy.data.images.load(os.path.join(GEO, "moon.png")); im.colorspace_settings.name = "sRGB"; im.pack()
    t = node(nt, "ShaderNodeTexImage", interpolation="Cubic", extension="EXTEND"); t.image = im; put(nt, vec(nt, vm(nt, "DOT_PRODUCT", P, tuple(rt), o=1)*.4995+.5, vm(nt, "DOT_PRODUCT", P, tuple(up), o=1)*.4995+.5), t.inputs[0]); finish(nt, node(nt, "ShaderNodeEmission", {0: vm(nt, "ADD", vm(nt, "SCALE", out(t), 3.1), (.006, .011, .026)), 1: 1.})); me.materials.clear(); me.materials.append(m); o.visible_shadow = False; o.visible_diffuse = False; return o
def cloud_mat(kind="surf"):
    m, nt = mat("cloud_"+kind); P = geom(nt, 0); x, y, z = xyz(nt, P)
    if kind == "vol":
        amb = keyed(nt, "ambient", [(1320, .62), (1350, .40), (1388, .40), (1392, .62), (1430, .55), (1455, .34), (1500, .32)])                       # a silver edge towards the moon, soft from above, blue in the depth
        a, b = (node(nt, "ShaderNodeVolumeScatter", {"Color": (.94, .96, 1., 1), "Density": DENS*d, "Anisotropy": g}) for d, g in ((.55, .72), (.45, -.05))); e = node(nt, "ShaderNodeEmission", {0: (.085, .17, .50, 1), 1: amb*.095*DENS}); s1, s2 = node(nt, "ShaderNodeAddShader"), node(nt, "ShaderNodeAddShader")
        nt.links.new(a.outputs[0], s1.inputs[0]); nt.links.new(b.outputs[0], s1.inputs[1]); nt.links.new(s1.outputs[0], s2.inputs[0]); nt.links.new(e.outputs[0], s2.inputs[1]); finish(nt, None, s2); return m
    f = out(node(nt, "ShaderNodeLayerWeight", {"Blend": .5}), 1); n = noise(nt, P, .16, 5., .62); h = noise(nt, P, .5, 5., .65); nn = bump(nt, h, .55, 1.6)
    d = node(nt, "ShaderNodeBsdfDiffuse", {"Color": (.86, .90, 1., 1), "Roughness": 1., "Normal": nn}); t = node(nt, "ShaderNodeBsdfTranslucent", {"Color": (.75, .84, 1., 1), "Normal": nn}); mx = node(nt, "ShaderNodeMixShader", {0: .38}); nt.links.new(d.outputs[0], mx.inputs[1]); nt.links.new(t.outputs[0], mx.inputs[2])
    tr = node(nt, "ShaderNodeBsdfTransparent"); far = vm(nt, "LENGTH", P, o=1).step(700, 1300); edge = f.step(.55, .97)*(.35+n)*(1-far); m2 = node(nt, "ShaderNodeMixShader", {0: edge.clamp()*.9}); nt.links.new(mx.outputs[0], m2.inputs[1]); nt.links.new(tr.outputs[0], m2.inputs[2]); finish(nt, m2); return m
def clouds(kind="surf"):
    d = np.load(os.path.join(GEO, "clouds.npz")); n = int(d["n"]); i, j = np.meshgrid(np.arange(n-1), np.arange(n-1), indexing="ij"); a = (i*n+j).ravel(); F = np.stack([a, a+n, a+n+1, a+1], 1); V = d["P"]
    if kind == "vol":                                                               # closed: a skirt and a floor far below, so the inside is a real body
        rim = np.concatenate([np.arange(n), np.arange(1, n)*n+n-1, (n-1)*n+np.arange(n-2, -1, -1), np.arange(n-2, 0, -1)*n]); L = len(rim); fl = V[rim].copy(); fl[:, 2] = -900; c = len(V); V = np.concatenate([V, fl, [[0, 0, -900]]]); q = np.arange(L); p = (q+1) % L
        F = np.concatenate([F, np.stack([rim[q], c+q, c+p, rim[p]], 1)]); T = np.stack([np.full(L, c+L), c+p, c+q], 1); me = army.mesh("QN_clouds", V, [F, T], [cloud_mat(kind)], sharp=None); return obj("clouds", me, "sky")
    return obj("clouds", mesh_np("clouds", V, F, [cloud_mat(kind)]), "sky")
def sun(name, d, e, colr, ang): l = bpy.data.lights.new("QN_"+name, "SUN"); l.energy = e; l.color = colr; l.angle = math.radians(ang); o = obj(name, l, "light"); o.rotation_euler = (-Vector(d)).to_track_quat("-Z", "Y").to_euler(); return o
def lamp(name, loc, e, colr, size=4., c="light"): l = bpy.data.lights.new("QN_"+name, "POINT"); l.energy = e; l.color = colr; l.shadow_soft_size = size; return obj(name, l, c, loc)
def gold_mesh(name, m):
    d = np.load(os.path.join(GEO, name+".npz")); q, t = quads_tris(d["Q"]); me = army.mesh("QN_"+name, d["V"], [q, t], [m], sharp=None); return me, d["B"], d["R"]

# ------------------------------------------------------------------ the sea of clouds: the skin of real density volumes (shared/cloudkit.py), with the scattered moonlight stored on it (idea and ck_mesh.py: board)
_SK = {}
def skin(shape, m):
    if (shape, m.name) not in _SK:
        d = np.load(os.path.join(GEO, "sk_%s.npz" % shape)); P, F = d["P"], d["T"]; me = bpy.data.meshes.new("QN_sk_"+shape); me.vertices.add(len(P)); me.vertices.foreach_set("co", P.ravel()); me.loops.add(F.size); me.loops.foreach_set("vertex_index", F.ravel()); me.polygons.add(len(F)); me.polygons.foreach_set("loop_start", np.arange(len(F), dtype=np.int32)*3); me.update(calc_edges=True); me.shade_smooth()
        for a in ("l_sun", "l_ms", "l_sky", "l_ao"): me.attributes.new(a, "FLOAT", "POINT").data.foreach_set("value", d[a])
        if shape == "sea": me.normals_split_custom_set_from_vertices(d["N"])          # the true normals of the density, equal on both sides of a seam
        me.materials.append(m); _SK[shape, m.name] = me
    return _SK[shape, m.name]
# the sea takes its fine noise from world coordinates: nothing may start anew at the edge of a tile
def skin_mat(name, soft, is_sea=False, haze=(.88, .86), hole=False, stored=False, E0=4.6, sun_=(.70, .82, 1.), sky_=(.018, .043, .128)):
    m, nt = mat(name); at = lambda a: out(node(nt, "ShaderNodeAttribute", attribute_name=a), 2); P = geom(nt, 0); x, y, z = xyz(nt, P); inc = geom(nt, 4); c = vm(nt, "DOT_PRODUCT", inc, tuple(-MOON), o=1); hg = lambda k: ((c*(-2*k)+1+k*k).max(.02)**-1.5)*(1-k*k); ph = (hg(.72)*.5+hg(-.12)*.5).min(3.2)
    Pl = out(node(nt, "ShaderNodeTexCoord"), 3); Pn = vm(nt, "SCALE", P, .20 if soft else .11) if is_sea else vm(nt, "SCALE", Pl, 95.); n1 = noise(nt, Pn, 1., 4., .62); n2 = noise(nt, vm(nt, "ADD", Pn, tuple(MOON*.55)), 1., 4., .62); rel = 1+(n1-n2).step(-.13, .13, -.24, .24, "LINEAR"); ao = at("l_ao"); pit = ao.step(0, 1, .55, 1.08)*(n1*.24+.88); R_ = vm(nt, "LENGTH", P, o=1); floor_ = keyed(nt, "floor", [(1370, 0.), (1385, 1.)])*(1-R_.step(650, 1900))
    s = keyed(nt, "sun", [(1200, .85), (1246, .85), (1262, .34), (1284, .42), (1322, .50), (1344, .26), (1360, .30), (1388, .30), (1394, .27), (1420, .24), (1438, .12), (1456, .05), (1500, .045)]); k = keyed(nt, "sky", [(1246, 1.), (1264, .70), (1322, .75), (1344, .50), (1388, .50), (1394, .55), (1436, .42), (1455, .30), (1500, .28)]); ms = at("l_ms"); sk = at("l_sky"); col_ = vm(nt, "ADD", vm(nt, "SCALE", tuple(q*E0/math.pi*1.2 for q in sun_), rel*pit*s*(1-floor_*.80)*(at("l_sun")*ph*.55+(ms**1.75)*.80)), vm(nt, "SCALE", tuple(sky_), sk*pit*k*(1-floor_*.35)))
    w = keyed(nt, "warm", [(1240, 0.), (1247, 1.), (1262, .55), (1322, .5), (1342, 0.), (1387, 0.), (1389, 1.1), (1393, .40), (1400, .10), (1430, .05), (1446, .03), (1500, .02)], "LINEAR"); col_ = vm(nt, "ADD", col_, vm(nt, "SCALE", vec(nt, 1., .55, .16), ((x*x+y*y+z*z*.5).sqrt()*-.0062).exp()*sk*pit*w*.75))       # gold light of the roads and of the blast
    lx, ly, lz = xyz(nt, Pl); lz = at("lz") if stored else lz; big = noise(nt, vm(nt, "SCALE", P, .0045), 1., 3., .55); mist = (1-(lz+(big-.5)*.07).step(.035, .105))*.86 if is_sea else (1-(lz+(big-.5)*.10).step(.02, .22))*.92      # moonlit mist lies in the valleys and at the foot of every tower: no dark cracks
    col_ = mixc(nt, mist, col_, vm(nt, "ADD", vm(nt, "SCALE", tuple(q*E0/math.pi*1.2 for q in sun_), s*(1-floor_*.86)*(big.step(.3, .7, .10, .26))), vm(nt, "SCALE", tuple(sky_), k*(1-floor_*.35)*.9)))
    deep = (z*-1-20).step(0, 34); col_ = mixc(nt, deep*(1-vm(nt, "LENGTH", P, o=1).step(700, 1500))*haze[0], col_, vm(nt, "SCALE", vec(nt, .010, .026, .088), k))
    cd = out(node(nt, "ShaderNodeCameraData"), 2); near = (1-cd.step(90, 460))*(big*.4+.72).min(1.); col_ = mixc(nt, near*haze[1], col_, vm(nt, "SCALE", vec(nt, .016, .036, .100), k*(1-floor_*.5)*(big.step(.25, .75, .45, 1.25))))      # close to the lens a cloud is only dark mist
    fog = (1-((vm(nt, "LENGTH", P, o=1)-900)*-.00022).exp()).clamp()*.85; col_ = mixc(nt, fog, col_, vm(nt, "SCALE", vec(nt, .050, .092, .205), k*.6+.4)); em = node(nt, "ShaderNodeEmission", {0: col_, 1: 1.})
    if hole: al = R_.step(850, 880).max(1-keyed(nt, "hole", [(1100, 1.), (1246, 1.), (1247, 0.), (EYE[0]-1, 0.), (EYE[0], 1.), (EYE[1], 1.), (EYE[1]+1, 0.)], "LINEAR")); mx = node(nt, "ShaderNodeMixShader", {0: al}); nt.links.new(node(nt, "ShaderNodeBsdfTransparent").outputs[0], mx.inputs[1]); nt.links.new(em.outputs[0], mx.inputs[2]); finish(nt, mx); return m
    if not soft: finish(nt, em); return m
    f = out(node(nt, "ShaderNodeLayerWeight", {"Blend": .5}), 1); al = (f+(n1-.5)*(.8-near*.25)).step(.99-near*.07, .58-near*.56)*(1-geom(nt, 6)); mx = node(nt, "ShaderNodeMixShader", {0: al}); nt.links.new(node(nt, "ShaderNodeBsdfTransparent").outputs[0], mx.inputs[1]); nt.links.new(em.outputs[0], mx.inputs[2]); finish(nt, mx); return m
EYE = (1326, 1388)                                                              # while the board sinks and the queen stands alone, the fine sea lies deep below her again
def hidden(o, K):
    for f, h in K: o.hide_render = o.hide_viewport = bool(h); o.keyframe_insert("hide_render", frame=f); o.keyframe_insert("hide_viewport", frame=f)
    set_interp(o, "CONSTANT", "hide_")
def eye(m):
    """one closed mesh: the fine cloud sea with a real hollow under the lens"""
    d = np.load(os.path.join(GEO, "sk_sea4.npz")); P0, F0 = d["P"], d["T"]; t = 215.; A = {a: [] for a in ("l_sun", "l_ms", "l_sky", "l_ao", "lz")}; P, F, n = [], [], 0
    for i in range(6):
        for j in range(1, 6):
            Q = P0*t+np.array([-477.5+i*t, -577.5+j*t, 0], np.float32); r = np.clip((np.hypot(Q[:, 0]-15, Q[:, 1]+90)-170)/260, 0, 1); Q[:, 2] += -58-105*(1-r*r*(3-2*r)); P.append(Q); F.append(F0+n); n += len(Q)
            for a in A: A[a].append(d[a] if a != "lz" else P0[:, 2])
    P = np.concatenate(P).astype(np.float32); F = np.concatenate(F).astype(np.int32); me = bpy.data.meshes.new("QN_eye"); me.vertices.add(len(P)); me.vertices.foreach_set("co", P.ravel()); me.loops.add(F.size); me.loops.foreach_set("vertex_index", F.ravel()); me.polygons.add(len(F)); me.polygons.foreach_set("loop_start", np.arange(len(F), dtype=np.int32)*3); me.update(calc_edges=True); me.shade_smooth()
    for a in A: me.attributes.new(a, "FLOAT", "POINT").data.foreach_set("value", np.concatenate(A[a]).astype(np.float32))
    me.materials.append(m); o = obj("eye", me, "sky"); o.visible_shadow = o.visible_diffuse = o.visible_transmission = False; show(o, *EYE); print("EYE", len(P), "points"); return o
def cloudsea():
    hard, soft, close = skin_mat("sk_sea", False, True), skin_mat("sk_soft", True), skin_mat("sk_near", True, True); O = []; drop = lambda x, y: -(math.hypot(x, y)/7600)**2*520; g = random.Random(4)
    def put_(nm, shape, m, x, y, z, s, mirror=False, sz=1.): o = obj(nm, skin(shape, m), "sky", (x, y, z)); o.scale = (-s if mirror else s, s, s*sz); o.visible_shadow = o.visible_diffuse = o.visible_transmission = False; O.append(o); return o
    t = 430.
    for i in range(-3, 4):
        for j in range(-3, 4):
            x, y = i*t+60, j*t-40
            if math.hypot(x, y) < 1330: o_ = put_("sea", "sea", close if math.hypot(x, y) < 700 else hard, x, y, -27-t*.105, t); (hidden(o_, [(1100, 1), (1247, 0), (EYE[0], 1), (EYE[1]+1, 0)]) if math.hypot(x, y) < 700 else None)              # no top may reach the tiles at z -2.45
    # up to the hit at 1246 the lens flies over the open sea: there the same sea lies deep below her, half as large, in a smooth bowl (sheared tiles), so that its lumps are fine
    t = 215.; deep_ = skin_mat("sk_deep", False, True, (.42, .25)); far0 = skin_mat("sk_far0", False, True, hole=True); e = obj("bowl", None, "sky"); C0 = Vector((0, -150, 0)); base = lambda p: -58-88*(1-smst((Vector((p[0], p[1]*.8, 0))-C0).length, 330, 780))
    for low in (0, 1):                                                                  # the lower layer lies behind the gaps between the tilted tiles
        for i in range(-5, 6):
            for j in range(-6, 6):
                x, y = i*t+60+low*t/2, j*t-40+low*t/2
                if math.hypot(x, y+100) > 1000: continue
                h = 60.; gx = (base((x+h, y))-base((x-h, y)))/(2*h); gy = (base((x, y+h))-base((x, y-h)))/(2*h); o = put_("deep", "sea", deep_, x, y, base((x, y))-low*13, t); o.parent = e
                o.matrix_parent_inverse = Matrix(((1, 0, 0, 0), (0, 1, 0, 0), (gx, gy, 1, -gx*x-gy*y), (0, 0, 0, 1))); show(o, 1100, 1246)
    eye(skin_mat("sk_eye", False, True, (.42, .25), stored=True)); t = 1500.
    for i in range(-4, 5):
        for j in range(-4, 5):
            x, y = i*t+500, j*t+300; r = math.hypot(x, y)
            if r < 6400: put_("far", "sea", far0 if max(abs(x), abs(y)) < 1600 else hard, x, y, -95-t*.105+max(0, (r-1500)*.018)+drop(x, y), t)
    for q, (x, y, s, sd) in enumerate([(-1500, 1750, 760, 1), (1750, 1500, 900, 2), (2700, 2500, 1300, 1), (-2900, 2300, 1400, 2), (-1900, -300, 800, 1), (1700, -900, 900, 2), (400, -2300, 1000, 1), (-1300, -1900, 900, 2)]): put_("tower", ("tower_a", "tower_b")[sd-1], soft, x, y, -90+drop(x, y), s, q % 3 == 0)
    for q in range(44):                                                               # heads of every size grow out of the sea, never on the roads and never in front of the moon
        while True:
            a = g.uniform(0, TAU); r = g.uniform(330, 1500); d8 = abs((math.degrees(a) % 45)-22.5)
            if d8 < 13.5 and abs(((math.degrees(a)-90+180) % 360)-180) > 26: break
        s = g.uniform(90, 230)*(.55+r/1100); r = r*1.35 if q == 24 else r; put_("head", ("bank", "tower_b", "bank", "tower_a")[q % 4], soft, r*math.cos(a), r*math.sin(a), -44-s*g.uniform(.10, .26), s*(1.5 if q % 2 == 0 else .8), g.random() < .5, g.uniform(.6, .95) if q % 2 == 0 else .75)
    print("CLOUDS", len(O), "objects"); return O
