"""CHESS WAR: every render setting of the film lives here. Owner: director. Nobody else sets exposure, view transform, look, sampling, bounces.
Want a change? One line in team/requests.md ("[HH:MM] world -> director: ...").

Colour across the joins:
- ONE view transform (AgX), ONE look, NO white balance. Only exposure differs per world (EXPOSURE below, may be keyed by frame).
- A plate is saved twice: p_####.png (tone-mapped, for eyes) and p_####.exr (scene-linear, for the gate). gate.py shows the .exr with the right gain. Never show the PNG.
Emission sampling is switched OFF on every material (small bright things would flicker). A big emitter that really must light the scene: mat["cw_real_light"] = True.
"""
import bpy, os, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RES, FPS = (1080, 1350), 30
ORDER = ["board", "pawn", "knight", "rook", "bishop", "queen", "king"]
RANGE = {"board": (1, 150), "pawn": (151, 420), "knight": (421, 690), "rook": (691, 930), "bishop": (931, 1200), "queen": (1201, 1500), "king": (1501, 1800)}
PLATES = {w: None if w == "board" else (a-30, a-1) for w, (a, b) in RANGE.items()}
PREFIX = {"board": "BD_", "pawn": "PN_", "knight": "KN_", "rook": "RK_", "bishop": "BP_", "queen": "QN_", "king": "KG_"}
QUEUE = {"board": "chess-a", "king": "chess-a", "pawn": "chess-a", "knight": "chess-a", "rook": "chess-b", "bishop": "chess-b", "queen": "chess-b", "director": "chess-b"}

VIEW, LOOK = "AgX", "AgX - Medium High Contrast"
# exposure in stops: a number, or keys [(frame, ev), ...] (linear between keys). Light your world for its number. board and king must stay equal at 1800 / 1.
EXPOSURE = {"board": 0.0, "pawn": 0.0, "knight": 0.0, "rook": 0.0, "bishop": 0.0, "queen": 0.0, "king": 0.0}
SPP = dict.fromkeys(("board", "pawn", "knight", "rook", "bishop", "queen", "king"), 64)   # final samples per world at 1440x1800 (decided 00:30 by the director)
THRESHOLD = {}                             # final adaptive noise threshold per world, default .015
# bounces per world: total, diffuse, glossy, transmission, transparent; clamp = indirect clamp (0 = off). Lean on purpose: 14 s per frame is a hard limit.
BOUNCES = {"default": dict(max=6, diffuse=1, glossy=3, transmission=4, transparent=64, clamp=8.0),
           "pawn": dict(max=6, diffuse=1, glossy=3, transmission=4, transparent=64, clamp=8.0),   # dust cards overlap > 12 deep
           "knight": dict(max=6, diffuse=1, glossy=3, transmission=4, transparent=64, clamp=8.0), # powder cards overlap deeply
           "bishop": dict(max=12, diffuse=1, glossy=3, transmission=8, transparent=64, clamp=8.0),
           "queen": dict(max=6, diffuse=1, glossy=4, transmission=4, transparent=64, clamp=10.0)}
SHUTTER = []                               # [(first, last, shutter)]: the ONLY frames with motion blur, max 0.15

def final_size(root=None):
    """size of the finals, one truth for everything: final/size.txt ("1440x1800"); without that file 1080x1350"""
    try: w, h = open(os.path.join(root or os.path.join(ROOT, "final"), "size.txt")).read().strip().split("x"); return int(w), int(h)
    except (OSError, ValueError): return 1080, 1350
def png_size(p):
    with open(p, "rb") as f: b = f.read(24)
    return (int.from_bytes(b[16:20], "big"), int.from_bytes(b[20:24], "big")) if b[:4] == b"\x89PNG" else (0, 0)
def lerp_keys(v, f):
    if not isinstance(v, (list, tuple)): return float(v)
    if f <= v[0][0]: return float(v[0][1])
    for (a, x), (b, y) in zip(v, v[1:]):
        if f <= b: return x+(y-x)*(f-a)/(b-a)
    return float(v[-1][1])
def world_of_frame(f):
    f = (f-1) % 1800+1
    return next(w for w, (a, b) in RANGE.items() if a <= f <= b)
def exposure(world, frame): return lerp_keys(EXPOSURE[world], frame)
def plate_gain(old, new, frame):
    """emission strength that makes a linear plate of world `new` look identical inside world `old`"""
    return 2.0**(exposure(new, frame)-exposure(old, frame))

def gpu(scene):
    prefs = bpy.context.preferences.addons["cycles"].preferences
    for b in ("OPTIX", "CUDA"):
        try: prefs.compute_device_type = b
        except TypeError: continue
        prefs.refresh_devices() if hasattr(prefs, "refresh_devices") else prefs.get_devices()
        if any(d.type == b for d in prefs.devices): break
    for d in prefs.devices: d.use = d.type == prefs.compute_device_type
    scene.render.engine = "CYCLES"; scene.cycles.device = "GPU"
    print("RENDER DEVICE:", scene.cycles.device, prefs.compute_device_type, [d.name for d in prefs.devices if d.use], flush=True)
    if not any(d.use for d in prefs.devices): raise SystemExit("NO GPU")

def base(s, world):
    r = s.render; r.engine = "CYCLES"; r.resolution_x, r.resolution_y = RES; r.pixel_aspect_x = r.pixel_aspect_y = 1; r.fps = FPS; r.fps_base = 1
    a, b = RANGE[world]; s.frame_start, s.frame_end = a, b; s.unit_settings.system = "METRIC"; s.display_settings.display_device = "sRGB"
    v = s.view_settings; v.view_transform = VIEW; v.look = LOOK; v.gamma = 1; v.use_white_balance = False
    if hasattr(v, "use_curve_mapping"): v.use_curve_mapping = False
    png(s)
def png(s):
    i = s.render.image_settings; i.file_format = "PNG"; i.color_mode = "RGB"; i.color_depth = "8"; i.compression = 30
def exr(s):
    i = s.render.image_settings; i.file_format = "OPEN_EXR"; i.color_mode = "RGB"; i.color_depth = "16"; i.exr_codec = "ZIP"

def sampling(s, world, spp=None, final=True):
    c = s.cycles; c.samples = spp or (SPP.get(world, 96) if final else 32)
    c.use_adaptive_sampling = True; c.adaptive_threshold = THRESHOLD.get(world, .015) if final else .03; c.adaptive_min_samples = min(c.samples, 24 if final else 12)
    c.use_denoising = True; c.denoiser = "OPENIMAGEDENOISE"; c.denoising_prefilter = "ACCURATE"; c.denoising_quality = "HIGH"; c.denoising_input_passes = "RGB_ALBEDO_NORMAL"
    if hasattr(c, "denoising_use_gpu"): c.denoising_use_gpu = True

def quality(s, world):
    r, c, b = s.render, s.cycles, {**BOUNCES["default"], **BOUNCES.get(world, {})}
    c.max_bounces = b["max"]; c.diffuse_bounces = b["diffuse"]; c.glossy_bounces = b["glossy"]; c.transmission_bounces = b["transmission"]; c.transparent_max_bounces = b["transparent"]; c.volume_bounces = 0
    c.sample_clamp_direct = 0; c.sample_clamp_indirect = b["clamp"]; c.caustics_reflective = c.caustics_refractive = False; c.blur_glossy = .3
    c.use_light_tree = True; c.use_animated_seed = True; c.volume_step_rate = 2; c.volume_max_steps = 64
    c.use_auto_tile = False; c.film_exposure = 1; c.pixel_filter_type = "BLACKMAN_HARRIS"; c.filter_width = 1.1; c.texture_limit_render = "OFF"
    if s.get("cw_volume"):                      # a world with real volumes: scene["cw_volume"] = "bounces,max steps,step rate[,1 = ray marching]", capped here
        q = [float(x) for x in str(s["cw_volume"]).split(",")]+[0]*4; c.volume_bounces = int(min(2, max(0, q[0]))); c.volume_max_steps = int(min(256, q[1] or 128)); c.volume_step_rate = max(.5, q[2] or 1)
        if hasattr(c, "volume_biased"): c.volume_biased = bool(q[3])
        print("VOLUME bounces %d steps %d rate %.1f biased %s" % (c.volume_bounces, c.volume_max_steps, c.volume_step_rate, getattr(c, "volume_biased", None)))
    r.use_persistent_data = True; r.use_motion_blur = False; r.film_transparent = False; r.use_simplify = False; r.use_sequencer = False; r.use_compositing = False
    r.use_overwrite = True; r.use_placeholder = False; r.use_border = False; r.threads_mode = "FIXED"; r.threads = 8
    for cam in bpy.data.cameras: cam.dof.use_dof = False
    n = 0
    for m in bpy.data.materials:
        if m.get("cw_real_light"): continue
        if m.cycles.emission_sampling != "NONE": m.cycles.emission_sampling = "NONE"; n += 1
    if n: print("emission sampling off on", n, "materials")

def frame_look(s, world, f):
    """everything that depends on the frame; run.py calls it before every render"""
    s.view_settings.exposure = exposure(world, f)
    sh = next((x for a, b, x in SHUTTER if a <= f <= b), 0); s.render.use_motion_blur = sh > 0
    if sh: s.render.motion_blur_shutter = min(sh, .15)

def apply(s, world, spp=None, final=False):
    base(s, world); quality(s, world); sampling(s, world, spp, final); s["cw_world"] = world
    if s.camera and s.camera.data.sensor_width != 36: print("WARNING camera sensor is", s.camera.data.sensor_width, "(contract: 36)")

def pack():
    """self-contained file: everything local and packed; only the plates may stay external (relative path). Returns the list of problems."""
    ids = lambda: [i for c in (bpy.data.objects, bpy.data.meshes, bpy.data.materials, bpy.data.images, bpy.data.node_groups, bpy.data.collections, bpy.data.curves, bpy.data.lights, bpy.data.textures, bpy.data.actions) for i in c]
    for i in ids():
        if i.library: i.make_local()
    for i in ids(): i.use_fake_user = False
    print("PACK purged", bpy.data.orphans_purge(do_recursive=True)); bad = []
    for i in list(bpy.data.images):
        if i.source == "VIEWER" or i.type == "RENDER_RESULT": continue
        if "plates" in i.filepath.replace("\\", "/").split("/"):
            if bpy.data.filepath: i.filepath = bpy.path.relpath(bpy.path.abspath(i.filepath))
            print("PACK external plate:", i.source, i.filepath); continue
        if i.source == "SEQUENCE": bad.append((i.name, i.filepath, "SEQUENCE that is not a plate")); continue
        if i.source in {"FILE", "TILED"} and not i.packed_file:
            try: i.pack()
            except Exception as e: bad.append((i.name, i.filepath, str(e)[:80]))
        if i.source == "FILE" and not i.packed_file: bad.append((i.name, i.filepath, "NOT PACKED"))
    for l in list(bpy.data.libraries): bpy.data.libraries.remove(l)
    if bpy.data.cache_files: bad.append(("CACHEFILES", len(bpy.data.cache_files), ""))
    for f in bpy.data.fonts:
        if f.filepath != "<builtin>" and not f.packed_file: f.pack()
    print("PACK images", sum(bool(i.packed_file) for i in bpy.data.images), "problems", bad)
    return bad
