r"""CLOUDS as real volumes (owner: queen). Densities are baked (shared\tex\clouds\*.npy), the light is baked here for YOUR sun, so the picture has no noise.

    import cloudkit
    cloudkit.tower("CK_t1", loc=(0, 300, -46), size=120, seed=1)          a cumulus tower. loc = middle of its flat base, size = its WIDTH in your units (it is about 1.0 to 1.2 x as tall)
    cloudkit.bank("CK_b1", loc=(40, 90, -40), size=60, seed=2)            a low, wide cumulus
    cloudkit.sea("CK_sea", z=-46, radius=600, seed=1, tile=300)           a closed sea of clouds, tops reach about z, seamless tiles of `tile` units
    options for all three: sun=(x,y,z) direction TO the light (default: the strongest SUN lamp of the scene, its colour and energy are used), sun_gain=1.,
        sky=(r,g,b) light from above into the shadows, under=(r,g,b) light from below (lava, city), dens=1. (thicker / thinner), albedo=(1,1,1) tint
    Returns the object (sea: the empty that carries the tiles). Its material holds Value nodes "sun", "sky", "under", "dens": key them to fade the light:
        cloudkit.key(obj, "sun", [(1512, 1.), (1540, .2)])
Turn volumes on in your build:  scene["cw_volume"] = "0,256,1"        NOT ray marching (a 4th value 1): it costs 4 to 6 times as much and looks the same.
MEASURED (1080x1350, 96 spp, card shared, sea to the horizon + 2 towers + 1 bank filling 60 % of the picture): 3.4 s per frame, the same picture without clouds 0.3 s. The first frame takes about 30 s (loading).
WARNING: that was an almost EMPTY test scene. In real worlds, with many lit objects in and in front of the clouds, the same volumes cost far more: board measured 14 to 47 s per full frame.
    For a finished world use the SKIN of these densities instead (surface + stored light, costs about as much as a wall): worlds\queen\qn_skin.py (bake) + skin() / skin_mat() / cloudsea() in worlds\queen\qn_kit.py.
Building: 3 to 10 s per shape and direction of light the first time, then it comes from the cache in shared\tex\clouds.
The clouds do NOT react to your lamps, only to the baked sun, sky and under light (key the Value nodes for lightning, lava, eclipse). They throw no light and only a soft shadow on your objects.
The baked light belongs to one direction of the sun and to one rotation of the cloud: towers are turned with rot= (degrees), never afterwards. Moving and scaling is free.
Towers: let the lowest quarter stand in the sea (loc z = a little under it), the foot frays out. The wind blows towards the cloud's own +x (veils trail off there). Close to the lens a sea tile needs tile <= about 640 x (size of a pixel at that distance).
Keep the first and last clouds away from the lens path (a lens inside a cloud sees grey)."""
import bpy, os, math, hashlib
import numpy as np
from mathutils import Vector, Matrix
from gate import E, put, node, out, xyz, vec, vm, keyed, set_interp
TEX = os.path.join(os.path.dirname(os.path.abspath(__file__)), "tex", "clouds")
KTAU = .20                                                                    # optical depth of one full voxel
def _slide(a, s, ax, wrap):
    """shift a slice by s voxels (|s| <= 1). Nothing comes in from outside unless this axis is a seamless one"""
    if abs(s) < 1e-4: return a
    r = np.roll(a, -1 if s > 0 else 1, ax)
    if not wrap:
        if ax == 0: r[-1 if s > 0 else 0] = 0
        else: r[:, -1 if s > 0 else 0] = 0
    return a*(1-abs(s))+r*abs(s)
def _depth(D, d, wrap=False):
    """optical depth from every voxel to the light in direction d: one sweep through the slices (seamless tiles: more, so that the shadow of the neighbours is in it)"""
    a = int(np.argmax(np.abs(d))); A = np.moveaxis(D, a, 0); b = [i for i in range(3) if i != a]; s = [d[i]/abs(d[a]) for i in b]; L = 1/abs(d[a]); T = np.empty_like(A); n = len(A); w = [wrap and i < 2 for i in b]; p = np.zeros(A.shape[1:], np.float32); q = p
    for t in range((2 if abs(d[2]) > .17 else 3) if wrap and a < 2 else 1):
        for i in (range(n-1, -1, -1) if d[a] > 0 else range(n)): p = _slide(_slide(p+q*.5*L*KTAU, s[0], 0, w[0]), s[1], 1, w[1])+A[i]*.5*L*KTAU; T[i] = p; q = A[i]
    return np.moveaxis(T, 0, a)
def _blur(a, n):
    for _ in range(n):
        for ax in (0, 1, 2): a = (np.roll(a, 1, ax)+a*2+np.roll(a, -1, ax))*.25
    return a
def _lit(shape, d):
    """vdb with density and light for the light direction d in the space of the cloud; cached on disk"""
    d = np.array(d, float); d /= np.linalg.norm(d); src = os.path.join(TEX, shape+".npy"); h = hashlib.md5((shape+"%.2f %.2f %.2f %d v6" % (*d, os.path.getmtime(src))).encode()).hexdigest()[:10]; f = os.path.join(TEX, "%s_%s.vdb" % (shape, h))
    if os.path.exists(f): return f
    import openvdb; D = np.load(src).astype(np.float32)/255; n = D.shape; wr = shape == "sea"; t = _depth(D, d, wr); up = _depth(D, np.array([0, 0, 1.]), wr); s0 = np.exp(-t); ms = .50*np.exp(-t*.30)+.32*np.exp(-t*.085)+.18*np.exp(-t*.022); ms = _blur(ms, 2)**2; sk = _blur(.55*np.exp(-up*.16)+.45*np.exp(-up*.035), 3); m = D > 0
    for _ in (0, 1):
        for ax in (0, 1, 2): m = m | np.roll(m, 1, ax) | np.roll(m, -1, ax)
    lit = np.stack([s0*m, ms*m, sk*m], -1).astype(np.float32); o = 0
    if wr: o = 2; lit = np.pad(lit, ((2, 2), (2, 2), (0, 0), (0, 0)), mode="wrap")                 # the light reaches over the seam, the density fades across it
    tr = lambda o: openvdb.createLinearTransform([[1/n[0], 0, 0, 0], [0, 1/n[0], 0, 0], [0, 0, 1/n[0], 0], [-.5-o/n[0], -.5*n[1]/n[0]-o/n[0], 0, 1]])
    g = openvdb.FloatGrid(); g.copyFromArray(D, tolerance=.002); g.name = "density"; g.transform = tr(0); h_ = openvdb.Vec3SGrid(); h_.copyFromArray(lit, tolerance=(.004, .004, .004)); h_.name = "lit"; h_.transform = tr(o)
    for q in (g, h_): q.gridClass = openvdb.GridClass.FOG_VOLUME; q.saveFloatAsHalf = True
    openvdb.write(f, grids=[g, h_]); print("CLOUDKIT", shape, "lit for", [round(x, 2) for x in d], "%.0f MB" % (os.path.getsize(f)/2**20), flush=True); return f
def _sun():
    L = [o for o in bpy.context.scene.objects if o.type == "LIGHT" and o.data.type == "SUN"]
    if not L: return Vector((.3, .8, .3)), (1., .9, .8), 3.
    o = max(L, key=lambda o: o.data.energy); return o.matrix_world.to_quaternion() @ Vector((0, 0, 1)), tuple(o.data.color), o.data.energy
def _value(nt, name, v): n = node(nt, "ShaderNodeValue"); n.name = n.label = name; n.outputs[0].default_value = v; return out(n)
def _mat(name, size, vox, sd, sc, se, sky, under, dens, albedo, breakup):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); L = xyz(nt, out(node(nt, "ShaderNodeAttribute", attribute_name="lit"), 1)); g = dict(density=out(node(nt, "ShaderNodeAttribute", attribute_name="density"), 2), l_sun=L[0], l_ms=L[1], l_sky=L[2])
    D = g["density"]*_value(nt, "dens", dens)*(KTAU*vox/size); inc = out(node(nt, "ShaderNodeNewGeometry"), 4); c = vm(nt, "DOT_PRODUCT", vm(nt, "SCALE", inc, -1.), tuple(sd), o=1)
    if breakup: P = out(node(nt, "ShaderNodeNewGeometry"), 0); n = node(nt, "ShaderNodeTexNoise", {"Scale": 1/breakup, "Detail": 2.}); put(nt, P, n.inputs["Vector"]); D = D*out(n, 0).step(.30, .42)
    hg = lambda k: ((c*(-2*k)+1+k*k).max(.02)**-1.5)*(1-k*k); ph = (hg(.72)*.5+hg(-.12)*.5).min(7.); e = se/math.pi
    s = _value(nt, "sun", 1.)*e; sun = vm(nt, "SCALE", tuple(sc), (g["l_sun"]*ph*.50+g["l_ms"]*.72)*s); sk = vm(nt, "SCALE", tuple(sky), g["l_sky"]*_value(nt, "sky", 1.)); lo = vm(nt, "SCALE", tuple(under), (1-g["l_sky"])*(1-g["l_sky"])*_value(nt, "under", 1.)); col = vm(nt, "MULTIPLY", vm(nt, "ADD", vm(nt, "ADD", sun, sk), lo), tuple(albedo))
    a = node(nt, "ShaderNodeVolumeAbsorption", {0: (0, 0, 0, 1), 1: D}); em = node(nt, "ShaderNodeEmission", {0: col, 1: D}); ad = node(nt, "ShaderNodeAddShader"); nt.links.new(a.outputs[0], ad.inputs[0]); nt.links.new(em.outputs[0], ad.inputs[1]); o = node(nt, "ShaderNodeOutputMaterial"); nt.links.new(ad.outputs[0], o.inputs[1]); m.cycles.emission_sampling = "NONE"; return m
_VOL = {}
def _cloud(name, shape, loc, size, rot, sun, sun_gain, sky, under, dens, albedo, coll, breakup=0., parent=None, mat=None, scale=(1, 1, 1)):
    d, c, e = _sun()
    if sun is not None: d = Vector(sun)
    d = d.normalized(); R = Matrix.Rotation(math.radians(rot), 3, "Z"); dl = R.transposed() @ d; f = _lit(shape, dl)
    if sky is None: sky = tuple(e/math.pi*k for k in (.080, .135, .25))
    key_ = f
    if key_ not in _VOL or _VOL[key_].name not in bpy.data.volumes: v = bpy.data.volumes.new("CK_"+shape); v.filepath = f; v.render.space = "WORLD"; _VOL[key_] = v
    v = _VOL[key_]; o = bpy.data.objects.new(name, v); (coll or bpy.context.scene.collection).objects.link(o); o.location = loc; o.scale = (size*scale[0], size*scale[1], size*scale[2]); o.rotation_euler.z = math.radians(rot); vox = {"sea": 640, "bank": 512, "tower_b": 400}.get(shape, 336)
    m = mat or _mat(name, size, vox, d, c, e*sun_gain, sky, under, dens, albedo, breakup)
    if not v.materials: v.materials.append(None)
    o.material_slots[0].link = "OBJECT"; o.material_slots[0].material = m; return o
def tower(name, loc=(0, 0, 0), size=100., seed=1, rot=None, sun=None, sun_gain=1., sky=None, under=(0, 0, 0), dens=1., albedo=(1, 1, 1), collection=None): return _cloud(name, "tower_a" if seed % 2 else "tower_b", loc, size, (seed*77) % 360 if rot is None else rot, sun, sun_gain, sky, under, dens, albedo, collection)
def bank(name, loc=(0, 0, 0), size=60., seed=1, rot=None, sun=None, sun_gain=1., sky=None, under=(0, 0, 0), dens=1., albedo=(1, 1, 1), collection=None): return _cloud(name, "bank", loc, size, (seed*77) % 360 if rot is None else rot, sun, sun_gain, sky, under, dens, albedo, collection)
def sea(name, z=0., radius=600., seed=1, tile=None, sun=None, sun_gain=1., sky=None, under=(0, 0, 0), dens=1., albedo=(1, 1, 1), collection=None, hole=0.):
    tile = tile or radius*.5; e = bpy.data.objects.new(name, None); (collection or bpy.context.scene.collection).objects.link(e); r = (seed % 4)*90; ox, oy = (seed*.37 % 1)*tile, (seed*.61 % 1)*tile; k = int(radius/tile)+2; m = None
    for i in range(-k, k+1):
        for j in range(-k, k+1):
            x, y = i*tile+ox, j*tile+oy
            if math.hypot(max(0, abs(x)-tile/2), max(0, abs(y)-tile/2)) > radius or (hole and math.hypot(abs(x)+tile/2, abs(y)+tile/2) < hole): continue
            o = _cloud("%s_%d_%d" % (name, i, j), "sea", (x, y, z-tile*.105), tile, r, sun, sun_gain, sky, under, dens, albedo, collection, 0., mat=m); m = o.material_slots[0].material; o.parent = e
    e["cloudkit_mat"] = m.name; return e
def key(o, what, keys, interp="BEZIER"):
    m = bpy.data.materials[o["cloudkit_mat"]] if "cloudkit_mat" in o else o.material_slots[0].material; n = m.node_tree.nodes[what]; b = n.outputs[0].default_value
    for f, v in keys: n.outputs[0].default_value = v; n.outputs[0].keyframe_insert("default_value", frame=f)
    set_interp(m.node_tree, interp)
