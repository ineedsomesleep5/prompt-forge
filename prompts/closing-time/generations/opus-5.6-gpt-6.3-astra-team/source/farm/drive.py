"""One render driver for BOTH the 4070 Ti and the L4s, so frames match.
blender -b --factory-startup file.blend --python drive.py -- frames=1-48x2,60 out=DIR [pct=100] [samples=N] [pre=script.py] [border=x0,x1,y0,y1] [exr=PIZ] [budget=180]
Skips frames that already exist. Prints FRAME <n> <seconds>."""
import bpy, sys, os, time
a = dict(x.split("=", 1) for x in sys.argv[sys.argv.index("--") + 1:])
if sys.platform == "win32":
    import ctypes; k = ctypes.windll.kernel32; k.SetPriorityClass(k.GetCurrentProcess(), 0x4000)
sc = bpy.context.scene; r = sc.render
pf = bpy.context.preferences.addons["cycles"].preferences
def use(kind):
    try: pf.compute_device_type = kind
    except TypeError: return []
    pf.refresh_devices() if hasattr(pf, "refresh_devices") else pf.get_devices()
    for d in pf.devices: d.use = d.type == kind
    return [d.name for d in pf.devices if d.use]
kinds = [a["device"]] if "device" in a else ["OPTIX", "CUDA"]
for kind in kinds:
    dev = use(kind)
    if dev: break
r.engine = "CYCLES"; sc.cycles.device = "GPU"
print("RENDER DEVICE:", kind, dev, flush=True)
assert dev, "no GPU"
sc.cycles.use_denoising = True; sc.cycles.denoiser = "OPENIMAGEDENOISE"
if hasattr(sc.cycles, "denoising_use_gpu"): sc.cycles.denoising_use_gpu = True
r.use_persistent_data = True
if sys.platform == "win32": r.threads_mode = "FIXED"; r.threads = 8
if "samples" in a: sc.cycles.samples = int(a["samples"])
r.resolution_percentage = int(a.get("pct", 100))
if "border" in a:
    x0, x1, y0, y1 = map(float, a["border"].split(",")); r.use_border = True; r.use_crop_to_border = False
    r.border_min_x, r.border_max_x, r.border_min_y, r.border_max_y = x0, x1, y0, y1
if a.get("pre"): exec(compile(open(a["pre"], encoding="utf8").read(), a["pre"], "exec"), {"__name__": "pre", "bpy": bpy, "ARGS": a})
exr = a.get('exr', '0').upper()
ext = 'png' if exr in ('0', '', 'FALSE', 'NO') else 'exr'
r.image_settings.file_format = 'OPEN_EXR' if ext == 'exr' else 'PNG'
r.image_settings.color_mode = 'RGBA' if ext == 'exr' and a.get('rgba') == '1' else 'RGB'
r.image_settings.color_depth = '16' if ext == 'exr' or a.get('deep', '0') != '0' else '8'
if ext == 'exr': r.image_settings.exr_codec = 'PIZ' if exr == '1' else exr
budget = float(a.get('budget', 0))
if a.get('final') == '1':
    assert not r.use_border and r.resolution_percentage == 100
    assert (r.resolution_x, r.resolution_y) == (1920,1080)
    assert r.use_motion_blur and r.motion_blur_shutter == .5
    assert sc.cycles.use_denoising and sc.cycles.denoiser == 'OPENIMAGEDENOISE'
    assert sc.cycles.denoising_input_passes == 'RGB_ALBEDO_NORMAL'
frames = []
for part in a["frames"].split(","):
    rng, _, st = part.partition("x"); lo, _, hi = rng.partition("-"); frames += range(int(lo), int(hi or lo) + 1, int(st or 1))
a["out"] = os.path.abspath(a["out"])
os.makedirs(a["out"], exist_ok=True); t00 = time.time(); n = 0
for f in frames:
    if n and budget and time.time()-t00 >= budget: break
    if n and a.get("rotate") == "1" and os.path.isfile(os.path.join(a["out"],"ROTATE")):
        print("ROTATE process after completed frame", flush=True)
        break
    path = os.path.join(a["out"], f"f{f:04d}.{ext}")
    if os.path.exists(path) and a.get("force") != "1": continue
    t0 = time.time(); sc.frame_set(f)
    if 'tree' in a: sc.cycles.use_light_tree = a['tree'] != '0'
    elif 'tree_from' in a: sc.cycles.use_light_tree = f < int(a['tree_from'])
    tmp = path + ".tmp." + ext; r.filepath = tmp
    bpy.ops.render.render(write_still=True)
    for attempt in range(8):
        try: os.replace(tmp, path); break
        except PermissionError:
            if attempt == 7: raise
            time.sleep(.15)
    n += 1; print(f"FRAME {f} {time.time()-t0:.2f}", flush=True)
print(f"DONE {n} frames in {time.time()-t00:.1f}s", flush=True)
