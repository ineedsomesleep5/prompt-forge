"""Inspection stills. bl.py script DECAY stage.blend look.py -- out=name pct=50 s=32 ev=0 "v=frame;x,y,z;tx,ty,tz;lens" ...   (v=frame alone = film camera)"""
import bpy, sys, os, time
from mathutils import Vector
sys.path.insert(0, r"{{FOLDER}}/common"); sys.path.insert(0, r"{{FOLDER}}/seats/DECAY")
A = sys.argv[sys.argv.index("--") + 1:]; a = dict(x.split("=", 1) for x in A if not x.startswith("v=")); V = [x[2:] for x in A if x.startswith("v=")]
s = bpy.context.scene; pf = bpy.context.preferences.addons["cycles"].preferences; pf.compute_device_type = "OPTIX"; pf.refresh_devices()
for d in pf.devices: d.use = d.type == "OPTIX"
s.render.engine = "CYCLES"; s.cycles.device = "GPU"; s.cycles.samples = int(a.get("s", 32)); s.cycles.use_denoising = True; s.cycles.denoiser = "OPENIMAGEDENOISE"; s.cycles.denoising_use_gpu = True; s.render.use_persistent_data = True; s.render.threads_mode = "FIXED"; s.render.threads = 8
s.render.resolution_percentage = int(a.get("pct", 50)); film = s.camera; c = bpy.data.objects.new("look", bpy.data.cameras.new("look")); s.collection.objects.link(c); c.data.clip_start = .01; D = r"{{FOLDER}}/seats/DECAY/test/" + a["out"]; os.makedirs(D, exist_ok=True)
if "ev" in a:
    s.view_settings.exposure = 0
    if s.animation_data: s.animation_data_clear()
    s.view_settings.exposure = float(a["ev"])
if a.get("floor", "1") == "1": import floor_patch; floor_patch.run()
for i, v in enumerate(V):
    p = v.split(";"); s.frame_set(int(p[0]))
    if len(p) > 1: q = [Vector(map(float, k.split(","))) for k in p[1:3]]; c.location = q[0]; c.rotation_euler = (q[1] - q[0]).to_track_quat("-Z", "Y").to_euler(); c.data.lens = float(p[3]) if len(p) > 3 else 35; s.camera = c
    else: s.camera = film
    t = time.time(); s.render.use_compositing = False; s.render.image_settings.file_format = "PNG"; s.render.image_settings.color_mode = "RGB"; s.render.filepath = f"{D}/{i:02d}.png"; bpy.ops.render.render(write_still=True); print(f"LOOK {i} frame {p[0]} {time.time()-t:.1f}s EV {s.view_settings.exposure:.2f}", flush=True)
