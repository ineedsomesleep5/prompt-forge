"""render frames of grey.blend through the film camera: -- frames out"""
import sys, os; sys.path.insert(0, r"{{FOLDER}}/common")
import ct, bpy
a = sys.argv[sys.argv.index("--") + 1:]; s = bpy.context.scene
for o in list(s.objects):
    if o.type == "CAMERA": bpy.data.objects.remove(o)
ct.film_camera(s); s.render.engine = "CYCLES"; pf = bpy.context.preferences.addons["cycles"].preferences; pf.compute_device_type = "OPTIX"; pf.get_devices()
for d in pf.devices: d.use = d.type == "OPTIX"
s.cycles.device = "GPU"; s.cycles.samples = 16; s.cycles.use_denoising = True; s.render.resolution_x, s.render.resolution_y, s.render.resolution_percentage = 1920, 1080, 30; s.render.use_persistent_data = True; s.render.image_settings.file_format = "PNG"
os.makedirs(a[1], exist_ok=True)
for f in map(int, a[0].split(",")): s.frame_set(f); s.render.filepath = f"{a[1]}/f{f:04d}.png"; bpy.ops.render.render(write_still=True)
