"""renders the night sea as real volumes from the lens places of bk_nightc.KEYS.  night_i.npy: R = light of the eclipse, G = light of the sky, B = glow from below, A;  night_i_d.npy = distance from the lens
python: main("k=1.0 spp=24 keys=0,1,2")"""
from pano import *
import bk_nightc as NC
def gaps(n, P, fine):
    """0 = cloud, 1 = open: winding channels between the heads (gapmap.py), their walls lean a little and are frayed by the fine noise"""
    x, y, z = n("ShaderNodeSeparateXYZ", P, out=None).outputs; im = bpy.data.images.get("gap") or bpy.data.images.new("gap", 1024, 1024, alpha=False, float_buffer=True, is_data=True)
    if "ok" not in im: G = np.load(os.path.join(NC.DIR, "gap.npy")); im.pixels.foreach_set(np.repeat(G[..., None], 4, 2).astype(np.float32).ravel()); im.update(); im.pack(); im["ok"] = 1
    f = n.mul(n.sub(fine, .5), 9.); u = lambda q, k, j_: n.add(n.mul(n.add(q, n.mul(z, k), n.mul(f, j_)), 1/820.), .5); return n("ShaderNodeTexImage", n("ShaderNodeCombineXYZ", u(x, .10, 1.), u(y, -.06, .6)), out=0, image=im, extension="EXTEND", interpolation="Linear")
def nscene(amt=.52):
    import cloudkit as CK, look; from army import N
    CK._VOL.clear(); bpy.ops.wm.read_factory_settings(use_empty=True); s = bpy.context.scene; c = bpy.data.collections.new("PN"); s.collection.children.link(c)
    if not s.world: s.world = bpy.data.worlds.new("w")
    s.world.use_nodes = True; l = bpy.data.lights.new("PN_sun", "SUN"); l.energy = pi; l.color = (1, 0, 0); lo = bpy.data.objects.new("PN_sun", l); s.collection.objects.link(lo); bpy.context.view_layer.update()
    d = (.62, .30, .72); k = dict(sun=d, sky=(0., 1., 0.), under=(0., 0., 0.), collection=c); Z = NC.NZ; out = [CK.sea("PN_sea", z=Z-6., radius=380., seed=1, tile=170., **k)]; sw = []
    for e in out:
        for q in e.children: q.scale.x *= 641/640; q.scale.y *= 641/640
    h = np.random.default_rng(92)
    for i in range(185):                                                            # small heads of every size
        a, r = h.uniform(0, 2*pi), 385*h.random()**.5; s_ = 15+46*h.random()**1.45; r = r+62 if s_ > 32 and r < 82 else r; L = (r*cos(a), r*sin(a), Z-4-s_*h.uniform(.30, .55)); o = CK.bank("PN_h%d" % i, loc=L, size=s_*1.7, seed=i, rot=0., **k) if i % 3 == 2 else CK.tower("PN_h%d" % i, loc=L, size=s_, seed=1 if i % 3 == 0 else 2, rot=0., **k); tb = "tower_b" in o.data.name; w = 1.55 if tb else 1.32 if "tower_a" in o.data.name else 1.1; o.location.z -= o.scale.z*(.30 if tb else .10 if "tower_a" in o.data.name else .02); o.scale.x *= w; o.scale.y *= w; out.append(o)
    def sheet(name, V, F):
        me = bpy.data.meshes.new(name); me.from_pydata(V, [], F); o = bpy.data.objects.new(name, me); c.objects.link(o); m = bpy.data.materials.new(name); m.use_nodes = True; m.node_tree.nodes.clear(); me.materials.append(m); return o, m.node_tree, N(m.node_tree)

    def dist(nt, n): return n("ShaderNodeVectorMath", n("ShaderNodeNewGeometry", out=None).outputs["Position"], (.001, .001, .001), (.5, .5, .5), operation="MULTIPLY_ADD")          # the place itself, 0 .. 1
    def mode(nt, n, light, dd): v = nt.nodes.new("ShaderNodeValue"); v.name = "mode"; v.outputs[0].default_value = 0.; sw.append(nt); return n.mix(v.outputs[0], light, dd)
    f = 1600; fl, nt, n = sheet("PN_floor", [(-f, -f, Z-30), (f, -f, Z-30), (f, f, Z-30), (-f, f, Z-30)], [(0, 1, 2, 3)]); P = n("ShaderNodeNewGeometry", out=None).outputs["Position"]; b = n.noise(P, .11, 7., .68); b = n.mr(b, .30, .72, .25, 1.35); n.put(n("ShaderNodeOutputMaterial", out=None).inputs[0], n("ShaderNodeEmission", Color=mode(nt, n, n("ShaderNodeCombineXYZ", 0., .05, b), dist(nt, n)), Strength=1.))
    ho, nt, n = sheet("PN_hold", [(x, y, z) for z in (-4, 0) for x, y in ((-29, -29), (29, -29), (29, 27), (-29, 27))], [(0, 1, 2, 3), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]); n.put(n("ShaderNodeOutputMaterial", out=None).inputs[0], n("ShaderNodeEmission", Color=(.1, .6, 0., 1), Strength=1.))          # behind the board no light has to march
    objs = [q for o in out for q in ([o] if o.type == "VOLUME" else o.children)]; m = bpy.data.materials.new("PN_cloud"); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); n = N(nt); P = n("ShaderNodeNewGeometry", out=None).outputs["Position"]; lt = n("ShaderNodeSeparateXYZ", n("ShaderNodeAttribute", attribute_name="lit", out=None).outputs[1], out=None).outputs; de = n("ShaderNodeAttribute", attribute_name="density", out=None).outputs[2]; oi = n("ShaderNodeObjectInfo", out=None); th = n("ShaderNodeSeparateColor", next(q for q in oi.outputs if q.name == "Color"), out=0); c_ = n.v("DOT_PRODUCT", n("ShaderNodeNewGeometry", out=None).outputs["Incoming"], tuple(-np.array(d, float)/np.linalg.norm(d))).node.outputs[1]
    hg = lambda k_: n.mul(n.m("POWER", n.mx(n.add(n.mul(c_, -2*k_), 1+k_*k_), .02), -1.5), 1-k_*k_); ph = n.m("MINIMUM", n.add(n.mul(hg(.72), .5), n.mul(hg(-.12), .5)), 5.); s_ = n.add(n.mul(lt[0], ph, .98), n.mul(n.m("POWER", lt[1], 1.6), .60)); z_ = n("ShaderNodeSeparateXYZ", P, out=2); a = n.noise(P, 1.1, 5., .66); gap = gaps(n, P, a)
    gl = n.mul(n.mr(z_, Z-3., Z-21.), n.add(n.mr(gap, .02, .8), n.mul(n.m("POWER", n.mx(n.sub(1., lt[2]), 0.), 1.5), .8))); col = mode(nt, n, n("ShaderNodeCombineXYZ", s_, lt[2], gl), dist(nt, n))
    er = n.m("MAXIMUM", n.sub(de, n.add(n.mul(n.mr(a, .34, .66), amt), n.mul(gap, 1.25, n.mr(z_, Z+14., Z-2., .15, 1.)))), 0.); D = n.mul(n.m("MINIMUM", n.mul(er, 2.4), 1.), th, 100.)          # fine noise eats into the thin rim of the cloud: frayed edges
    n.put(n("ShaderNodeOutputMaterial", out=None).inputs[1], n("ShaderNodeAddShader", n("ShaderNodeVolumeAbsorption", Color=(0, 0, 0, 1), Density=D), n("ShaderNodeEmission", Color=col, Strength=D))); m.cycles.emission_sampling = "NONE"
    for q in objs:
        nm = q.data.name; vox = 640 if "sea" in nm else 512 if "bank" in nm else 400 if "tower_b" in nm else 336; q.color = (CK.KTAU*vox/q.scale.z/100, 0, 0, 1); q.data.materials[0] = m; q.material_slots[0].link = "DATA"
    print("CLOUDS", len(objs), "of", len({q.data.name for q in objs}), "volumes", flush=True)
    look.gpu(s); r = s.render; r.use_persistent_data = True; y = s.cycles; r.engine = "CYCLES"; y.device = "GPU"; r.film_transparent = True; y.use_denoising = True; y.denoiser = "OPENIMAGEDENOISE"; y.denoising_input_passes = "RGB"; y.denoising_use_gpu = True; y.volume_bounces = 0; y.max_bounces = 0; y.volume_step_rate = 1.; y.volume_max_steps = 512; y.use_adaptive_sampling = False; y.sample_clamp_direct = 2.6; r.threads_mode = "FIXED"; r.threads = 8; y.pixel_filter_type = "BLACKMAN_HARRIS"; y.filter_width = 1.2
    if hasattr(y, "volume_biased"): y.volume_biased = False
    r.image_settings.file_format = "OPEN_EXR"; r.image_settings.color_mode = "RGBA"; r.image_settings.color_depth = "16"; r.image_settings.exr_codec = "ZIP"; r.resolution_percentage = 100
    cam = bpy.data.objects.new("PN_cam", bpy.data.cameras.new("PN_cam")); s.collection.objects.link(cam); s.camera = cam; cam.data.clip_end = 9000; cam.data.clip_start = .05; cam.data.sensor_width = 36; cam.data.sensor_fit = "VERTICAL"; cam.data.sensor_height = 36; cam.rotation_mode = "QUATERNION"; return s, cam, sw, ho
def main_n(arg):
    o = dict(q.split("=") for q in arg.split() if "=" in q); k, spp = float(o.get("k", 1.)), int(o.get("spp", 24)); ks = [int(x) for x in o["keys"].split(",")] if "keys" in o else range(len(NC.KEYS)); pose = NC.pose(); s, cam, sw, ho = nscene(); r = s.render; T0 = time.time()
    def place(i, k):
        C, R, U, W, Q = pose(NC.KEYS[i][0]); tx, ty, w, h = NC.tans(i); cam.location = C; cam.rotation_quaternion = Q; cam.data.lens = 18./ty; pitch = math.degrees(math.asin(W.z)); v = min(1., .5+.5*(math.tan(math.radians(NC.TOP-pitch))+.06)/ty) if NC.TOP-pitch < 80 else 1.; r.use_border = v < 1; r.use_crop_to_border = False; r.border_min_x, r.border_max_x, r.border_min_y, r.border_max_y = 0., 1., 0., max(v, .05); print("KEY", NC.KEYS[i][0], "lens", tuple(round(x, 1) for x in C), "pitch %.0f, rows used %.0f%%" % (pitch, 100*v), flush=True); return C, R, U, W, tx, ty, int(w*k), int(h*k)
    for nt in sw: nt.nodes["mode"].outputs[0].default_value = 1.
    ho.hide_render = True; s.cycles.samples = 16
    for i in ks if o.get("depth", "1") == "1" else []:                                # first the depth of every place, then the light: a change of the material loads all clouds again
        C, R, U, W, tx, ty, w, h = place(i, .36); g = os.path.join(NC.DIR, "night_%d_d.exr" % i); r.resolution_x, r.resolution_y = w, h; r.filepath = g; t = time.time(); bpy.ops.render.render(write_still=True); im = bpy.data.images.load(g, check_existing=False); a = np.empty(w*h*4, np.float32); im.pixels.foreach_get(a); a = a.reshape(h, w, 4); bpy.data.images.remove(im); P = (a[..., :3]/np.maximum(a[..., 3:], .05)-.5)*1000
        X, Y = np.meshgrid(((np.arange(w)+.5)/w*2-1)*tx, ((np.arange(h)+.5)/h*2-1)*ty); q = X[..., None]*np.array(R)+Y[..., None]*np.array(U)+np.array(W); q /= np.linalg.norm(q, axis=-1, keepdims=True); np.save(g[:-4]+".npy", np.stack([((P-np.array(C))*q).sum(-1), a[..., 3]], -1).astype(np.float32)); print("TIME depth %d %.1fs, off the line of sight %.2f" % (i, time.time()-t, float(np.median(np.linalg.norm(np.cross(P-np.array(C), q), axis=-1)[a[..., 3] > .9]))), flush=True)
    for nt in sw: nt.nodes["mode"].outputs[0].default_value = 0.
    ho.hide_render = False
    for i in ks: C, R, U, W, tx, ty, w, h = place(i, k); shoot(s, os.path.join(NC.DIR, "night_%d.exr" % i), w, h, spp)
    print("NIGHT PICTURES %.0fs" % (time.time()-T0), flush=True)
