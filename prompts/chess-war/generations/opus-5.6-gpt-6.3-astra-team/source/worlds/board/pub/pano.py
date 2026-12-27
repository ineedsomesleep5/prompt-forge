"""renders the whole cloud world ONCE from the lens place of frame 1 as real volumes.  R = light of the sun, G = light of the sky, B = haze (all premultiplied), A = alpha
python: -- mode   test = two small pictures through the lens of frame 1 and a small panorama,  full = the big panorama -> cache/pano.exr"""
import bpy, os, sys, math, time
import numpy as np
HERE = r"{{FOLDER}}\worlds\board"; sys.path[:0] = [p for p in (HERE, r"{{FOLDER}}\shared") if p not in sys.path]
from mathutils import Vector
from math import pi, cos, sin
C0 = (2.4, -66., 34.5); LAST = [0.]
def scene(night=False, amt=.34, near=False):
    import cloudkit as CK, bk_sky, look, bk_nearc as BN; from army import N
    CK._VOL.clear(); bpy.ops.wm.read_factory_settings(use_empty=True); s = bpy.context.scene; c = bpy.data.collections.new("PN"); s.collection.children.link(c)
    if not s.world: s.world = bpy.data.worlds.new("w")
    s.world.use_nodes = True
    l = bpy.data.lights.new("PN_sun", "SUN"); l.energy = pi; l.color = (1, 0, 0); lo = bpy.data.objects.new("PN_sun", l); s.collection.objects.link(lo); bpy.context.view_layer.update()
    d = (.62, .30, .72) if night else bk_sky.sun_dir(math.radians(17)); k = dict(sun=d, sky=(0., 1., 0.), under=(0., 0., 0.), collection=c); out = [CK.sea("PN_sea", z=-19., radius=560., seed=1, tile=290., **k)] if not near else [CK.sea("PN_sea", z=BN.DZ, radius=300., seed=1, tile=128., **k), CK.sea("PN_sea2", z=BN.DZ+3., radius=300., seed=2, tile=181., **k)]; g = np.random.default_rng(91); h = np.random.default_rng(92)
    me = bpy.data.meshes.new("PN_floor"); me.from_pydata([(-1500, -1500, 0), (1500, -1500, 0), (1500, 1500, 0), (-1500, 1500, 0)], [], [(0, 1, 2, 3)]); fl = bpy.data.objects.new("PN_floor", me); c.objects.link(fl); fl.location.z = -68.; fm = bpy.data.materials.new("PN_floor"); fm.use_nodes = True; fm.node_tree.nodes.clear(); me.materials.append(fm); n = N(fm.node_tree)          # quiet mist deep under the holes of the sea
    P = n("ShaderNodeNewGeometry", out=None).outputs["Position"]; hz = n.m("MINIMUM", n.mul(n.mr(n.v("LENGTH", n.v("SUBTRACT", P, C0)).node.outputs[1], 180., 780., 0., .95, "LINEAR"), 1.12), .96); n.put(n("ShaderNodeOutputMaterial", out=None).inputs[0], n("ShaderNodeEmission", Color=n("ShaderNodeCombineXYZ", n.mul(.05, n.sub(1., hz)), n.mul(.50, n.sub(1., hz)), hz), Strength=1.))
    hb = bpy.data.meshes.new("PN_hold"); hb.from_pydata([(x, y, z) for z in (-14, 0) for x, y in ((-28, -33), (30, -33), (30, 24), (-28, 24))], [], [(0, 1, 2, 3), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]); ho = bpy.data.objects.new("PN_hold", hb); c.objects.link(ho); hm = bpy.data.materials.new("PN_hold"); hm.use_nodes = True; hm.node_tree.nodes.clear(); hb.materials.append(hm); n = N(hm.node_tree); n.put(n("ShaderNodeOutputMaterial", out=None).inputs[0], n("ShaderNodeEmission", Color=(.1, .6, 0., 1), Strength=1.))          # where the board stands no light has to march
    for e in out:
        for q in e.children: q.scale.x *= 641/640; q.scale.y *= 641/640
    g = np.random.default_rng(91); h = np.random.default_rng(92)
    for i in range(0 if near else 58):
        a, r = h.uniform(0, 2*pi), h.uniform(190, 520); s_ = h.uniform(26, 58)*(.7+r/420); z = min(-26-s_*h.uniform(.25, .55), -24-s_*(.9 if r < 150 else .3)); L = (r*cos(a), r*sin(a), z); out.append(CK.bank("PN_h%d" % i, loc=L, size=s_*1.7, seed=i, rot=0., **k) if i % 3 == 2 else CK.tower("PN_h%d" % i, loc=L, size=s_, seed=1 if i % 3 == 0 else 2, rot=0., **k))
    for i in range(0 if near else 9): a = pi*(.02+.96*i/8)+g.normal(0, .05); r = g.uniform(300, 520); out.append(CK.tower("PN_t%d" % i, loc=(r*cos(a), r*sin(a), -42), size=r*g.uniform(.24, .44), seed=i+1, rot=0., **k))
    for i in range(44 if near else 0):                                             # the same heads, small, in the deep sea
        a, r = h.uniform(0, 2*pi), 300*h.random()**.5; s_ = h.uniform(16, 36); L = (2.4+r*cos(a), -30+r*sin(a), BN.DZ-3-s_*h.uniform(.3, .6)); out.append(CK.bank("PN_h%d" % i, loc=L, size=s_*1.7, seed=i, rot=0., **k) if i % 3 == 2 else CK.tower("PN_h%d" % i, loc=L, size=s_, seed=1 if i % 3 == 0 else 2, rot=0., **k))
    for o in out[2 if near else 1:]:                                                              # broad heads that sit deep in the sea, no balls and no thin spires
        tb = "tower_b" in o.data.name; w = 1.55 if tb else 1.32 if "tower_a" in o.data.name else 1.1; o.location.z -= o.scale.z*(.30 if tb else .10 if "tower_a" in o.data.name else .02); o.scale.x *= w; o.scale.y *= w
    mats = {o["cloudkit_mat"] if "cloudkit_mat" in o else o.material_slots[0].material.name for o in out}
    for mn in mats:
        nt = bpy.data.materials[mn].node_tree; n = N(nt); em = next(q for q in nt.nodes if q.type == "EMISSION"); src = em.inputs[0].links[0].from_socket; P = n("ShaderNodeNewGeometry", out=None).outputs["Position"]
        dist = n.v("LENGTH", n.v("SUBTRACT", P, C0)).node.outputs[1]; hz = n.mul(n.mr(dist, 180., 780., 0., .95, "LINEAR"), n.mr(n("ShaderNodeSeparateXYZ", P, out=2), -10., 110., 1.12, .80)); hz = n.m("MINIMUM", hz, .96)
        nt.links.remove(em.inputs[0].links[0]); lt = n("ShaderNodeSeparateXYZ", next(q for q in nt.nodes if q.type == "ATTRIBUTE" and q.attribute_name == "lit").outputs[1], out=None).outputs; c_ = n.v("DOT_PRODUCT", n("ShaderNodeNewGeometry", out=None).outputs["Incoming"], tuple(-np.array(d, float)/np.linalg.norm(d))).node.outputs[1]
        hg = lambda k_: n.mul(n.m("POWER", n.mx(n.add(n.mul(c_, -2*k_), 1+k_*k_), .02), -1.5), 1-k_*k_); ph = n.m("MINIMUM", n.add(n.mul(hg(.72), .5), n.mul(hg(-.12), .5)), 5.); s_ = n.add(n.mul(lt[0], ph, .98), n.mul(n.m("POWER", lt[1], 1.6), .60)); n.put(em.inputs[0], n("ShaderNodeCombineXYZ", n.mul(s_, n.sub(1., hz)), n.mul(lt[2], n.sub(1., hz)), hz))
        if amt:                                                                    # frayed edges: fine noise eats into the thin rim of the cloud
            at = next(q for q in nt.nodes if q.type == "ATTRIBUTE" and q.attribute_name == "density"); use = [x.to_socket for x in at.outputs[2].links]; a = n.noise(P, 1.1 if near else .42, 5., .66); er = n.m("MAXIMUM", n.sub(at.outputs[2], n.mul(n.mr(a, *((.34, .66) if near else (.30, .70))), amt)), 0.); er = n.m("MINIMUM", n.mul(er, 2.4), 1.) if near else n.mul(er, 1/(1-amt*.5))
            for u in use: nt.links.new(er, u)
    look.gpu(s); r = s.render; y = s.cycles; r.engine = "CYCLES"; y.device = "GPU"; r.film_transparent = True; y.use_denoising = True; y.denoiser = "OPENIMAGEDENOISE"; y.denoising_input_passes = "RGB"; y.denoising_use_gpu = True; y.volume_bounces = 0; y.max_bounces = 0; y.volume_step_rate = 1.; y.volume_max_steps = 512; y.use_adaptive_sampling = False; y.sample_clamp_direct = 2.6; r.threads_mode = "FIXED"; r.threads = 8; y.pixel_filter_type = "BLACKMAN_HARRIS"; y.filter_width = 1.2
    if hasattr(y, "volume_biased"): y.volume_biased = False
    r.image_settings.file_format = "OPEN_EXR"; r.image_settings.color_mode = "RGBA"; r.image_settings.color_depth = "16"; r.image_settings.exr_codec = "ZIP"; r.resolution_percentage = 100
    cam = bpy.data.objects.new("PN_cam", bpy.data.cameras.new("PN_cam")); s.collection.objects.link(cam); s.camera = cam; cam.location = C0; cam.data.clip_end = 9000; cam.data.clip_start = .05; cam.data.sensor_width = 36; return s, cam
def shoot(s, f, w, h, spp):
    r = s.render; r.resolution_x, r.resolution_y = w, h; s.cycles.samples = spp; r.filepath = f; t = time.time(); bpy.ops.render.render(write_still=True); LAST[0] = time.time()-t; print("TIME pano %s %dx%d %dspp %.1fs" % (os.path.basename(f), w, h, spp, time.time()-t), flush=True)
    im = bpy.data.images.load(f, check_existing=False); a = np.empty(w*h*4, np.float32); im.pixels.foreach_get(a); a = a.reshape(h, w, 4); R = np.stack([np.roll(a, (i, j), (0, 1)) for i, j in ((0, 1), (0, -1), (1, 0), (-1, 0), (1, 1), (-1, -1), (1, -1), (-1, 1))]); md = np.sort(R, 0)[3:5].mean(0); del R; bad = np.abs(a-md) > .05+.22*md; bad = bad.any(-1, keepdims=True); a = np.where(bad, md, a).astype(np.float32); print("single bright pixels cleaned: %d" % bad.sum(), flush=True)
    im.pixels.foreach_set(a.ravel()); im.update(); g = f[:-4]+"_c.exr"; im.filepath_raw = g; im.file_format = "OPEN_EXR"; im.save(); bpy.data.images.remove(im); im = bpy.data.images.load(g, check_existing=False); b = np.empty(w*h*4, np.float32); im.pixels.foreach_get(b); b = b.reshape(h, w, 4); e = float(np.abs(a-b).mean()) if b.shape == a.shape else 9.; print("written again, difference %.5f" % e, flush=True); bpy.data.images.remove(im)
    if e < .002: os.replace(g, f)
    np.save(f[:-4]+".npy", a[::-1].astype(np.float16))
BIG, FINE = (-66., 24., -180., 180.), (-22., 24., -40., 40.)                      # lowest, highest, left, right: everything / the horizon in front of the lens
def pano(cam, a=BIG):
    """longitude: the middle of the picture looks along +y; u = 0 .. 1 runs clockwise seen from above"""
    d = cam.data; d.type = "PANO"; q = d if hasattr(d, "panorama_type") else d.cycles; q.panorama_type = "EQUIRECTANGULAR"; q.latitude_min, q.latitude_max, q.longitude_min, q.longitude_max = (math.radians(k) for k in a); cam.rotation_mode = "XYZ"; cam.rotation_euler = (pi/2, 0, 0)
def persp(cam, look_at=(.5, -3, 1.2), lens=24.):
    cam.data.type = "PERSP"; cam.data.sensor_fit = "AUTO"; cam.data.lens = lens; cam.rotation_mode = "QUATERNION"; cam.rotation_quaternion = (Vector(look_at)-Vector(C0)).to_track_quat("-Z", "Y")
def main(mode):
    if mode == "deep":                                                             # the deep sea alone, one big picture from the lens place of frame 1
        import bk_nearc as BN; s, cam = scene(near=True, amt=.52); [bpy.data.objects.remove(bpy.data.objects[q]) for q in ("PN_floor", "PN_hold")]; w = int(os.environ.get("PN_W", 4096)); cam.data.type = "PERSP"; cam.data.sensor_fit = "AUTO"; cam.data.angle = math.radians(BN.DA); cam.rotation_mode = "XYZ"; cam.rotation_euler = (math.radians(90-BN.DP), 0, 0); shoot(s, os.path.join(HERE, "cache", "pano_deep.exr"), w, w, int(os.environ.get("PN_SPP", 24))); return
    s, cam = scene(); o = os.path.join(HERE, "cache"); k = float(os.environ.get("PN_K", 1.)); spp = int(os.environ.get("PN_SPP", 24))
    if mode == "down":                                                             # straight down: 84 degrees, top of the picture = +y
        cam.data.type = "PERSP"; cam.data.sensor_fit = "AUTO"; cam.data.angle = math.radians(84.); cam.rotation_mode = "XYZ"; cam.rotation_euler = (0, 0, 0); shoot(s, os.path.join(o, "pano_down.exr"), 1536, 1536, spp); return
    pano(cam, FINE); shoot(s, os.path.join(o, "pano_fine.exr"), int(2240*k), int(1288*k), spp); t = LAST[0]; spp = int(max(10, min(spp, spp*280/(t*2.9)))); print("fine %.0fs, so the round one gets %d samples" % (t, spp), flush=True); pano(cam, BIG); shoot(s, os.path.join(o, "pano_big.exr"), int(5760*k), int(1440*k), spp)
if __name__ == "__main__":
    import ramgate; ramgate.enter(); main(([x for x in sys.argv[sys.argv.index("--")+1:] if x != "--"]+["test"])[0]); print("PANO DONE", flush=True)
