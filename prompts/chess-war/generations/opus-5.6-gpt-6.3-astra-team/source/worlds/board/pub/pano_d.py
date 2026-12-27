"""the night sky line as real volumes, round pictures from the lens places of bk_duskc.KEYS.  dusk_i.exr: R = light of the eclipse, G = light of the sky, B = glow from below, A;  dusk_i_d.npy = place of the cloud, A;  dusk_i_s.exr = R light of the low sun of the day
main_d("dusk k=1.0 spp=14 keys=0,1 day=1 night=1")"""
from pano import *
import bk_duskc as DC
def dscene(day):
    import cloudkit as CK, look, bk_sky; from army import N
    CK._VOL.clear(); bpy.ops.wm.read_factory_settings(use_empty=True); s = bpy.context.scene; c = bpy.data.collections.new("PN"); s.collection.children.link(c); sw = []
    if not s.world: s.world = bpy.data.worlds.new("w")
    s.world.use_nodes = True; l = bpy.data.lights.new("PN_sun", "SUN"); l.energy = pi; l.color = (1, 0, 0); lo = bpy.data.objects.new("PN_sun", l); s.collection.objects.link(lo); bpy.context.view_layer.update()
    d = bk_sky.sun_dir(math.radians(17)) if day else (.62, .30, .72); k = dict(sun=d, sky=(0., 1., 0.), under=(0., 0., 0.), collection=c); se = CK.sea("PN_sea", z=-19., radius=560., seed=1, tile=290., **k); T = []; g = np.random.default_rng(91); h = np.random.default_rng(92)
    for q in se.children: q.scale.x *= 641/640; q.scale.y *= 641/640
    for i in range(58):
        a, r = h.uniform(0, 2*pi), h.uniform(190, 520); s_ = h.uniform(26, 58)*(.7+r/420); z = min(-26-s_*h.uniform(.25, .55), -24-s_*(.9 if r < 150 else .3)); L = (r*cos(a), r*sin(a), z); T.append((CK.bank("PN_h%d" % i, loc=L, size=s_*1.7, seed=i, rot=0., **k) if i % 3 == 2 else CK.tower("PN_h%d" % i, loc=L, size=s_, seed=1 if i % 3 == 0 else 2, rot=0., **k), -1))
    for i in range(9): a = pi*(.02+.96*i/8)+g.normal(0, .05); r = g.uniform(300, 520); T.append((CK.tower("PN_t%d" % i, loc=(r*cos(a), r*sin(a), -42), size=r*g.uniform(.24, .44), seed=i+1, rot=0., **k), i))
    own = [(o, i, o.location.copy(), o.scale.copy()) for o, i in T]
    def arrange(kind, drop):
        for o, i, L, S in own:
            o.location, o.scale = L, S; o.hide_render = i in drop
            if kind == "new": tb = "tower_b" in o.data.name; w = 1.55 if tb else 1.32 if "tower_a" in o.data.name else 1.1; o.location.z -= S.z*(.30 if tb else .10 if "tower_a" in o.data.name else .02); o.scale.x *= w; o.scale.y *= w
    def sheet(name, V, F):
        me = bpy.data.meshes.new(name); me.from_pydata(V, [], F); o = bpy.data.objects.new(name, me); c.objects.link(o); m = bpy.data.materials.new(name); m.use_nodes = True; m.node_tree.nodes.clear(); me.materials.append(m); return o, m.node_tree, N(m.node_tree)
    def place(n): return n("ShaderNodeCombineXYZ", n.mul(n("ShaderNodeCameraData", out=2), .001), 1., 0.)          # distance and its weight: their quotient does not know the noise of the coverage
    def mode(nt, n, light): v = nt.nodes.new("ShaderNodeValue"); v.name = "mode"; v.outputs[0].default_value = 0.; sw.append(nt); return n.mix(v.outputs[0], light, place(n))
    f = 1500; fl, nt, n = sheet("PN_floor", [(-f, -f, -68), (f, -f, -68), (f, f, -68), (-f, f, -68)], [(0, 1, 2, 3)]); b = n.mr(n.noise(n("ShaderNodeNewGeometry", out=None).outputs["Position"], .05, 7., .68), .30, .72, .15, 1.2); n.put(n("ShaderNodeOutputMaterial", out=None).inputs[0], n("ShaderNodeEmission", Color=mode(nt, n, n("ShaderNodeCombineXYZ", .05, .50, 0. if day else b)), Strength=1.))
    ho, nt, n = sheet("PN_hold", [(x, y, z) for z in (-14, -1) for x, y in ((-38, -38), (38, -38), (38, 38), (-38, 38))], [(0, 1, 2, 3), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]); n.put(n("ShaderNodeOutputMaterial", out=None).inputs[0], n("ShaderNodeEmission", Color=(.1, .6, 0., 1), Strength=1.))          # behind the board no light has to march
    objs = list(se.children)+[o for o, _ in T]; m = bpy.data.materials.new("PN_cloud"); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); n = N(nt); P = n("ShaderNodeNewGeometry", out=None).outputs["Position"]; lt = n("ShaderNodeSeparateXYZ", n("ShaderNodeAttribute", attribute_name="lit", out=None).outputs[1], out=None).outputs; de = n("ShaderNodeAttribute", attribute_name="density", out=None).outputs[2]; oc = n("ShaderNodeSeparateColor", next(q for q in n("ShaderNodeObjectInfo", out=None).outputs if q.name == "Color"), out=None).outputs; th = oc[0]; c_ = n.v("DOT_PRODUCT", n("ShaderNodeNewGeometry", out=None).outputs["Incoming"], tuple(-np.array(d, float)/np.linalg.norm(d))).node.outputs[1]
    hg = lambda k_: n.mul(n.m("POWER", n.mx(n.add(n.mul(c_, -2*k_), 1+k_*k_), .02), -1.5), 1-k_*k_); ph = n.m("MINIMUM", n.add(n.mul(hg(.72), .5), n.mul(hg(-.12), .5)), 5.); s_ = n.add(n.mul(lt[0], ph, .98), n.mul(n.m("POWER", lt[1], 1.6), .60)); z_ = n("ShaderNodeSeparateXYZ", P, out=2)
    gl = 0. if day else n.mul(n.mr(z_, -24., -52.), n.add(n.mul(n.m("POWER", n.mx(n.sub(1., lt[2]), 0.), 1.5), .95), .05)); col = mode(nt, n, n("ShaderNodeCombineXYZ", s_, lt[2], gl)); a = n.noise(P, .42, 5., .66); cap = n.mul(oc[1], n.mr(n.add(z_, n.mul(n.sub(n.noise(P, .13, 3., .55), .5), 16.)), -13., -4., 0., 1.3)); er = n.mul(n.m("MAXIMUM", n.sub(de, n.add(n.mul(n.mr(a, .30, .70), .34), cap)), 0.), 1/(1-.17)); D = n.mul(er, th, 100.)          # the same frayed edges as in the day picture
    n.put(n("ShaderNodeOutputMaterial", out=None).inputs[1], n("ShaderNodeAddShader", n("ShaderNodeVolumeAbsorption", Color=(0, 0, 0, 1), Density=D), n("ShaderNodeEmission", Color=col, Strength=D))); m.cycles.emission_sampling = "NONE"
    for q in objs:                                                                 # the highest heads of the sea are cut off flat at the top of its block: "cap" gives them a round, bumpy top
        nm = q.data.name; vox = 640 if "sea" in nm else 512 if "bank" in nm else 400 if "tower_b" in nm else 336; q.color = (CK.KTAU*vox/q.scale.z/100, 1. if "sea" in nm else 0., 0, 1); q.data.materials[0] = m; q.material_slots[0].link = "DATA"
    print("CLOUDS", len(objs), "of", len({q.data.name for q in objs}), "volumes", "day" if day else "night", flush=True)
    look.gpu(s); r = s.render; r.use_persistent_data = True; y = s.cycles; r.engine = "CYCLES"; y.device = "GPU"; r.film_transparent = True; y.use_denoising = True; y.denoiser = "OPENIMAGEDENOISE"; y.denoising_input_passes = "RGB"; y.denoising_use_gpu = True; y.volume_bounces = 0; y.max_bounces = 0; y.volume_step_rate = 1.; y.volume_max_steps = 512; y.use_adaptive_sampling = False; y.sample_clamp_direct = 2.6; r.threads_mode = "FIXED"; r.threads = 8; y.pixel_filter_type = "BLACKMAN_HARRIS"; y.filter_width = 1.2
    if hasattr(y, "volume_biased"): y.volume_biased = False
    r.image_settings.file_format = "OPEN_EXR"; r.image_settings.color_mode = "RGBA"; r.image_settings.color_depth = "16"; r.image_settings.exr_codec = "ZIP"; r.resolution_percentage = 100
    cam = bpy.data.objects.new("PN_cam", bpy.data.cameras.new("PN_cam")); s.collection.objects.link(cam); s.camera = cam; cam.data.clip_end = 9000; cam.data.clip_start = .05; cam.data.sensor_width = 36; return s, cam, sw, ho, arrange
def main_d(arg):
    o = dict(q.split("=") for q in arg.split() if "=" in q); k, spp = float(o.get("k", 1.)), int(o.get("spp", 14)); ks = [int(x) for x in o["keys"].split(",")] if "keys" in o else range(len(DC.KEYS)); pose = DC.pose(); T0 = time.time()
    def stand(cam, i): q = DC.KEYS[i]; l, r, lo, hi = q["box"]; pano(cam, (lo, hi, l, r)); cam.location = pose(q["f"])[0]; arrange(q["set"], q["drop"]); print("KEY", i, q["f"], tuple(round(x, 1) for x in cam.location), DC.size(i, k), flush=True)
    if o.get("night", "1") == "1":
        s, cam, sw, ho, arrange = dscene(False); r = s.render
        if o.get("depth", "1") == "1":
            for nt in sw: nt.nodes["mode"].outputs[0].default_value = 1.
            ho.hide_render = True; s.cycles.samples = 16; r.image_settings.color_depth = "32"; s.cycles.use_denoising = False; s.cycles.sample_clamp_direct = 0.
            for i in ks: stand(cam, i); w, h = DC.size(i, .37); g = os.path.join(DC.DIR, "dusk_%d_d.exr" % i); r.resolution_x, r.resolution_y = w, h; r.filepath = g; t = time.time(); bpy.ops.render.render(write_still=True); im = bpy.data.images.load(g, check_existing=False); a = np.empty(w*h*4, np.float32); im.pixels.foreach_get(a); a = a.reshape(h, w, 4); bpy.data.images.remove(im); a[..., 0] = 1000*a[..., 0]/np.maximum(a[..., 1], 1e-4); np.save(os.path.join(DC.DIR, "dusk_%d_z.npy" % i), a[..., [0, 3]]); print("TIME depth %d %.1fs" % (i, time.time()-t), flush=True)
            r.image_settings.color_depth = "16"; s.cycles.use_denoising = True; s.cycles.sample_clamp_direct = 2.6
        for nt in sw: nt.nodes["mode"].outputs[0].default_value = 0.
        ho.hide_render = False
        for i in ks: stand(cam, i); shoot(s, os.path.join(DC.DIR, "dusk_%d.exr" % i), *DC.size(i, k), spp)
    if o.get("day", "1") == "1" and any(DC.KEYS[i]["day"] for i in ks):
        s, cam, sw, ho, arrange = dscene(True)
        for i in ks:
            if DC.KEYS[i]["day"]: stand(cam, i); shoot(s, os.path.join(DC.DIR, "dusk_%d_s.exr" % i), *DC.size(i, k), spp)
    print("DUSK PICTURES %.0fs" % (time.time()-T0), flush=True)
