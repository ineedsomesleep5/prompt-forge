"""one launch, many variants. bl.py script LIGHT seats/LIGHT/test/world.blend seats/LIGHT/var.py -- out=DIR frames=190 pct=100 border=.. samples=48 retune=1 "v=name:python;python" ...   Code sees sc, bpy, ob(name), cy"""
import bpy, sys, os, time
sys.path.insert(0, r"{{FOLDER}}/common"); import ct, power, rig
A, V = {}, []
for x in sys.argv[sys.argv.index("--") + 1:]:
    k, v = x.split("=", 1)
    if k == "v": n, _, code = v.partition(":"); V.append((n, code))
    else: A[k] = v
sc = bpy.context.scene; cy = sc.cycles; r = sc.render; ob = lambda n: bpy.data.objects.get(n)
pf = bpy.context.preferences.addons["cycles"].preferences; pf.compute_device_type = "OPTIX"; pf.get_devices() if hasattr(pf, "get_devices") else pf.refresh_devices()
for d in pf.devices: d.use = d.type == "OPTIX"
if A.get("retune") == "1": exec(open(ct.ROOT + "/seats/LIGHT/tune.py", encoding="utf8").read())
cy.device = "GPU"; cy.use_denoising = True; cy.denoiser = "OPENIMAGEDENOISE"; cy.denoising_use_gpu = True; cy.samples = int(A.get("samples", 48)); r.resolution_percentage = int(A.get("pct", 100)); r.threads_mode = "FIXED"; r.threads = 8
if "border" in A: r.use_border = True; r.use_crop_to_border = A.get("crop", "1") == "1"; r.border_min_x, r.border_max_x, r.border_min_y, r.border_max_y = map(float, A["border"].split(","))
r.image_settings.file_format = "OPEN_EXR"; r.image_settings.color_mode = "RGB"; r.image_settings.color_depth = "16"; r.image_settings.exr_codec = "PIZ"
if A.get("rgba"): r.image_settings.color_mode = "RGBA"      # alpha = distance, see rig.mist
out = ct.ROOT + "/" + A["out"]; os.makedirs(out, exist_ok=True)
for n, code in V or [("base", "")]:
    exec(code.replace("|", "\n")); n, _, only = n.partition("@")                       # name@793+800:code = only these frames
    for f in map(int, only.split("+") if only else A["frames"].split(",")): t = time.time(); sc.frame_set(f); r.filepath = f"{out}/{n}_f{f:04d}.exr"; bpy.ops.render.render(write_still=True); print("VAR", n, f, "%.2f" % (time.time() - t), flush=True)

if A.get("chk"):                                   # one frame without compositor, saved as RGB: must equal the other one
    os.makedirs(out + "/chk", exist_ok=True); sc.render.use_compositing = False; r.image_settings.color_mode = "RGB"; f = int(A["chk"]); sc.frame_set(f); r.filepath = f"{out}/chk/f{f:04d}.exr"; bpy.ops.render.render(write_still=True); sc.render.use_compositing = True; print("VAR chk", f, flush=True)
if A.get("air"):                                   # the air pass in the same launch, last because it strips the scene
    exec(open((ct.ROOT + "/" + A["airpre"] if "airpre" in A else ct.COMMON + "/air_pre.py"), encoding="utf8").read()); cy.samples = 24; r.resolution_percentage = int(A.get("pct", 100)); os.makedirs(out + "/air", exist_ok=True)
    for f in map(int, A["air"].split(",")): t = time.time(); sc.frame_set(f); r.filepath = f"{out}/air/f{f:04d}.exr"; bpy.ops.render.render(write_still=True); print("AIR", f, "%.2f" % (time.time() - t), flush=True)
if A.get("air2"):                                  # the same frames once more with a draft of the air script, to compare picture and time
    exec(open(ct.ROOT + "/" + A["air2"], encoding="utf8").read()); cy.samples = 24; r.resolution_percentage = int(A.get("pct", 100)); os.makedirs(out + "/air2", exist_ok=True)
    for f in map(int, A["air"].split(",")): t = time.time(); sc.frame_set(f); r.filepath = f"{out}/air2/f{f:04d}.exr"; bpy.ops.render.render(write_still=True); print("AIR2", f, "%.2f" % (time.time() - t), flush=True)
