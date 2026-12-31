"""O3: cable close-ups through O1's camera. blender -b --factory-startup --python test_build.py -- frames=70,80 res=960x540 s=32 out=c1"""
import sys, os, time, json, importlib.util
from pathlib import Path
HERE = Path(__file__).resolve().parent; ROOT = HERE.parents[1]; sys.path[:0] = [str(ROOT / "common"), str(HERE), str(ROOT / "seats/a2"), str(ROOT / "seats/o1")]
import bpy, freefall_common as fc
opt = dict(a.split("=", 1) for a in sys.argv[sys.argv.index("--") + 1:]); S = bpy.context.scene
for o in list(bpy.data.objects): bpy.data.objects.remove(o)
fc.setup_render(S, int(opt.get("s", 32)), tuple(int(x) for x in opt.get("res", "960x540").split("x")), True)
if opt.get("stage", "1") == "1":                                  # my unpublished meshes instead of the live ones, for my own tests only
    _spec = importlib.util.spec_from_file_location

    def spec(name, path, *a, **k):
        sp = _spec(name, path, *a, **k)
        if str(path).replace("\\", "/").endswith("o2/build.py"):
            run = sp.loader.exec_module

            def ex(m):
                run(m); lib = m._library; m._library = lambda n, p, o: lib(n, HERE / "stage/parts.blend" if str(p).replace("\\", "/").endswith("o3/parts.blend") else p, o); print("VIEW uses the staged meshes", flush=True)
            sp.loader.exec_module = ex
        return sp
    importlib.util.spec_from_file_location = spec
import master
master.assemble(S, seats=opt.get("seats", "all"), skip=opt.get("skip", ""))
pass
out = HERE / "tests"; tag = opt.get("out", "c")
for f in opt["frames"].split(","):
    t = time.time(); S.frame_set(int(f)); S.render.filepath = str(out / f"{tag}_{int(f):04d}.exr"); bpy.ops.render.render(write_still=True)
    fc.save_look_png(out / f"{tag}_{int(f):04d}.exr", out / f"{tag}_{int(f):04d}.png", float(opt.get("exp", 1))); print("VIEW", f, round(time.time() - t, 1), "s", flush=True)
from bpy_extras.object_utils import world_to_camera_view
for f in [x for x in opt.get("zoom", "1,700" if tag == "m3" else "").split(",") if x]:             # 4K window round the middle of the picture (the hero crystal)
    S.frame_set(int(f)); R = S.render; R.resolution_x, R.resolution_y = 3840, 2160; R.use_border = True; R.use_crop_to_border = True; R.border_min_x, R.border_max_x, R.border_min_y, R.border_max_y = .30, .72, .12, .86
    t = time.time(); R.filepath = str(out / f"{tag}_zoom{f}.exr"); bpy.ops.render.render(write_still=True); fc.save_look_png(out / f"{tag}_zoom{f}.exr", out / f"{tag}_zoom{f}.png", 1.0); print("VIEW zoom", f, round(time.time() - t, 1), "s", flush=True)

if tag == "s5":                                                   # proof of the longer link: staged hero mesh in the film scene
    with bpy.data.libraries.load(str(HERE / "stage/parts.blend")) as (a, b): b.meshes = ["O3_hero_drop"]
    new = b.meshes[0]; R = S.render; R.use_border = False; R.resolution_x, R.resolution_y = 1920, 1080
    for ob in list(bpy.data.objects):
        if ob.name.endswith("O3_hero_drop") and ob.data and ob.data != new:
            mats = [m for m in ob.data.materials]; ob.data = new
            for i, m in enumerate(mats): new.materials[i] = m
            print("VIEW hero mesh swapped", ob.name, [m.name for m in mats], flush=True)
    for f in (1, 715):
        S.frame_set(f); R.filepath = str(out / f"link_{f}.exr"); bpy.ops.render.render(write_still=True); fc.save_look_png(out / f"link_{f}.exr", out / f"link_{f}.png", 1.0); print("VIEW link", f, flush=True)
