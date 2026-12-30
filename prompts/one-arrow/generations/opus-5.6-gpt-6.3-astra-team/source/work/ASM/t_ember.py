"""SCENE.blend --python work/ASM/t_ember.py -- R10 794,802 old|new [save]
only the ember of a SAVED section gets its new look (beats/B8.py ember_look); crops round it with the farm's settings -> work/ASM/ember/<sec>_<f>_<tag>.exr; save = render/scenes/<sec>.blend"""
import bpy, sys, os, json, types; ROOT = os.getcwd(); sys.path[:0] = [ROOT + "/render", ROOT + "/core", ROOT + "/beats"]
a = sys.argv[sys.argv.index("--") + 1:]; sec = a[0]; s = bpy.context.scene; SEC = json.load(open("core/sections.json"))[sec]
o = bpy.data.objects["CATCH_ember"]; print("EMBER", o.name, len(o.data.vertices), o.data.materials[0].name, "users", o.data.users, "libs", len(bpy.data.libraries))
if a[2] == "new":
    import B8; B8.ember_look(types.SimpleNamespace(span=lambda: range(SEC[0] - 2, SEC[1] + 3)), o.data, o.data.materials[0])
if "save" in a:
    out = f"render/scenes/{sec}.blend"; tmp = os.path.abspath(f"render/scenes/{sec}_tmp{os.getpid()}.blend"); bpy.ops.wm.save_as_mainfile(filepath=tmp, compress=True, copy=True, relative_remap=False); os.replace(tmp, out); print("SAVED", out, os.path.getsize(out)); 
if a[1] != "0":
    import finalset, farm; from bpy_extras.object_utils import world_to_camera_view as W
    finalset.apply(s, farm.table(sec, {})); r = s.render; r.use_persistent_data = False; SH = json.loads(s["shutter"]); os.makedirs("work/ASM/ember", exist_ok=True); r.use_border = True; r.use_crop_to_border = True
    for f in map(int, a[1].split(",")):
        s.frame_set(f); r.motion_blur_shutter = SH.get(str(f), .5); c = W(s, s.camera, o.matrix_world.translation); print("AT", f, c.x * 1920, (1 - c.y) * 1080, c.z, "shutter", r.motion_blur_shutter)
        r.border_min_x, r.border_max_x, r.border_min_y, r.border_max_y = c.x - 90 / 1920, c.x + 90 / 1920, c.y - 68 / 1080, c.y + 68 / 1080
        r.filepath = f"{ROOT}/work/ASM/ember/{sec}_{f:04d}_{a[2]}.exr"; bpy.ops.render.render(write_still=True); print("CROP", sec, f, flush=True)
