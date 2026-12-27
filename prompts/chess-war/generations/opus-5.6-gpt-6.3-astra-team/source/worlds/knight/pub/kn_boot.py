import os, sys, ctypes
if sys.platform == "win32":
    k = ctypes.windll.kernel32; k.SetPriorityClass(k.GetCurrentProcess(), 0x4000)
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE)); sys.path[:0] = [HERE, os.path.join(ROOT, "shared")]
import bpy, math
from mathutils import Vector, Matrix
def gpu(s):
    prefs = bpy.context.preferences.addons["cycles"].preferences; prefs.compute_device_type = "OPTIX"
    prefs.refresh_devices() if hasattr(prefs, "refresh_devices") else prefs.get_devices()
    for d in prefs.devices: d.use = d.type == "OPTIX"
    s.render.engine = "CYCLES"; s.cycles.device = "GPU"; print("RENDER DEVICE:", s.cycles.device, [d.name for d in prefs.devices if d.use], flush=True)
    if not any(d.use for d in prefs.devices): raise SystemExit("NO GPU")
def quick(s, w, h, spp=24):
    gpu(s); s.render.resolution_x, s.render.resolution_y, s.render.resolution_percentage = w, h, 100; c = s.cycles
    c.samples = spp; c.use_adaptive_sampling = True; c.adaptive_threshold = .03; c.use_denoising = True; c.denoiser = "OPENIMAGEDENOISE"
    if hasattr(c, "denoising_use_gpu"): c.denoising_use_gpu = True
    c.max_bounces = 4; s.view_settings.view_transform = "AgX"; s.render.image_settings.file_format = "PNG"; s.render.image_settings.color_mode = "RGB"; s.render.use_persistent_data = True; s.render.threads_mode = "FIXED"; s.render.threads = 8
def wipe():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    if not bpy.context.scene: bpy.data.scenes.new("S")
def imp(p):
    before = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=p); return [o for o in bpy.data.objects if o not in before]
def world_light(s, sky=(.35, .42, .55), st=1., sun=3.):
    w = bpy.data.worlds.new("W"); s.world = w; w.use_nodes = True; w.node_tree.nodes["Background"].inputs[0].default_value = (*sky, 1); w.node_tree.nodes["Background"].inputs[1].default_value = st
    l = bpy.data.lights.new("sun", "SUN"); l.energy = sun; l.angle = .05; o = bpy.data.objects.new("sun", l); o.rotation_euler = (math.radians(50), math.radians(10), math.radians(35)); s.collection.objects.link(o); return o
def cam(s, loc, at, lens=50, ortho=None):
    c = bpy.data.cameras.new("c"); o = bpy.data.objects.new("c", c); s.collection.objects.link(o); o.location = loc; o.rotation_euler = (Vector(at)-Vector(loc)).to_track_quat("-Z", "Y").to_euler(); c.lens = lens
    if ortho: c.type = "ORTHO"; c.ortho_scale = ortho
    s.camera = o; return o
def shoot(s, p): s.render.filepath = p; bpy.ops.render.render(write_still=True); print("OUT", p, flush=True)
