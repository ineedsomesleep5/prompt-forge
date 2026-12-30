"""test stills through the film camera with LIGHT's power on SHOPS' lamps. args: frames=313,350 pct=50 samples=48 out=tag files=shops.blend,... shell=grey|shell"""
import sys, os; sys.path[:0] = [r"{{FOLDER}}/common", r"{{FOLDER}}/seats/SHOPS"]
import bpy, ct, time
a = dict(x.split("=", 1) for x in sys.argv[sys.argv.index("--") + 1:]); s = ct.reset(); S = ct.ROOT + "/seats"; t0 = time.time()
sh = a.get("shell", "shell" if os.path.exists(S + "/SHELL/out/shell.blend") else "grey")
for p, c in [(f"{S}/SHELL/out/{sh}.blend", "GREY" if sh == "grey" else "SHELL"), (f"{S}/SHOPS/out/{a.get('file', 'shops')}.blend", "SHOPS")] + [(f"{S}/{q}/out/{f}.blend", f.upper()) for q, f in [x.split("/") for x in a.get("with", "").split(",") if x]]:
    try: ct.append(p, c)
    except Exception as e: print("APPEND", p, e)
if "LIGHT" not in bpy.data.collections and os.path.exists(S + "/LIGHT/out/light.blend") and a.get("light", "1") == "1":
    try: ct.append(S + "/LIGHT/out/light.blend", "LIGHT")
    except Exception as e: print("no light", e)
for o in list(s.objects):
    if o.type == "CAMERA": bpy.data.objects.remove(o)
if not s.world: s.world = bpy.data.worlds.new("w"); s.world.node_tree.nodes["Background"].inputs[0].default_value = (.004, .006, .010, 1)
cam = ct.film_camera(s)
import importlib.util
for n in ("power", "rig"):
    sp = importlib.util.spec_from_file_location(n, f"{S}/SHOPS/snap/{n}.py"); m = importlib.util.module_from_spec(sp); sys.modules[n] = m; sp.loader.exec_module(m)
import power; power.apply(s)
if False:      # free camera: at=x,y,z,tx,ty,tz,lens
    from mathutils import Vector; v = list(map(float, a["at"].split(","))); cd = bpy.data.cameras.new("t"); c = bpy.data.objects.new("t", cd); s.collection.objects.link(c); c.location = v[:3]; c.rotation_euler = (Vector(v[3:6]) - Vector(v[:3])).to_track_quat("-Z", "Y").to_euler(); cd.lens = v[6]; cd.clip_start = .02; s.camera = c
p = bpy.context.preferences.addons["cycles"].preferences; p.compute_device_type = "OPTIX"; p.get_devices()
for d in p.devices: d.use = d.type == "OPTIX"
s.cycles.device = "GPU"; s.cycles.use_denoising = True; s.cycles.denoising_use_gpu = True; s.cycles.samples = int(a.get("samples", 48)); s.cycles.use_adaptive_sampling = True; s.render.use_persistent_data = True; s.render.resolution_percentage = int(a.get("pct", 50)); s.render.threads_mode = "FIXED"; s.render.threads = 8
if "border" in a: s.render.use_border = s.render.use_crop_to_border = True; s.render.border_min_x, s.render.border_max_x, s.render.border_min_y, s.render.border_max_y = map(float, a["border"].split(","))
if "ev" in a:
    for fc in []: pass
print("SETUP %.1fs  tris %d" % (time.time() - t0, sum(len(o.data.loop_triangles) if o.data.loop_triangles else sum(len(p.vertices) - 2 for p in o.data.polygons) for o in s.objects if o.type == "MESH" and o.name.startswith("SHOPS")) if a.get("count") else 0), flush=True)
from mathutils import Vector
def shot(name):
    s.render.image_settings.file_format = "PNG"; s.render.image_settings.color_mode = "RGB"; s.render.filepath = f"{S}/SHOPS/test/{a.get('out', 'v')}_{name}.png"; t0 = time.time()
    bpy.ops.render.render(write_still=True); print(f"FRAME {name} {time.time()-t0:.1f}s exposure {s.view_settings.exposure:.2f}", flush=True)
for f in [int(x) for x in a.get("frames", "").split(",") if x]: s.frame_set(f); shot(f"f{f:04d}")
# full-resolution windows of film frames: crops=name:frame:x0,x1,y0,y1;...  (fractions, y from the bottom)
for q in [x for x in a.get("crops", "").split(";") if x]:
    n, f, v = q.split(":"); v = list(map(float, v.split(","))); s.render.use_border = s.render.use_crop_to_border = True; s.render.border_min_x, s.render.border_max_x, s.render.border_min_y, s.render.border_max_y = v; pc = s.render.resolution_percentage; s.render.resolution_percentage = 100; s.camera = cam; s.frame_set(int(f)); shot(n); s.render.use_border = s.render.use_crop_to_border = False; s.render.resolution_percentage = pc
# still cameras: shots=name:frame:x,y,z,tx,ty,tz,lens;...
for q in [x for x in a.get("shots", "").split(";") if x]:
    n, f, v = q.split(":"); v = list(map(float, v.split(","))); cd = bpy.data.cameras.new("t"); c = bpy.data.objects.new("t", cd); s.collection.objects.link(c); c.location = v[:3]; c.rotation_euler = (Vector(v[3:6]) - Vector(v[:3])).to_track_quat("-Z", "Y").to_euler(); cd.lens = v[6]; cd.clip_start = .02; s.camera = c; s.frame_set(int(f)); shot(n)
