"""my own stage: final/wave.blend without its water. Kept: camera, suns, sky, Fuji, boats, birds, mountain, glass drops, gate, paint flakes, lens drops"""
import bpy, sys, os
sys.path.insert(0, r"D:\Blender Videos\museum\shared"); import ramgate; ramgate.enter(heavy=False)
bpy.ops.wm.open_mainfile(filepath=r"D:\Blender Videos\museum\final\wave.blend", load_ui=False); s = bpy.context.scene
OLD = ("WV_W1", "WV_W2", "WV_claws", "WV_hand", "WV_seaA", "WV_seafar", "WV_fuzz", "WV_fall", "WV_plume", "WV_barrel", "WV_curtainobj", "WV_lipfall", "WV_bub", "WV_seaC", "WV_Lstill", "WV_Rstill", "WV_stillfuzz", "WV_spitB", "WV_wavemount", "WV_powderD", "WV_burstD", "WV_pool", "WV_swirl", "WV_well")
for o in list(bpy.data.objects):
    if o.name.startswith(OLD): print("OUT", o.name); bpy.data.objects.remove(o, do_unlink=True)
bpy.data.orphans_purge(do_recursive=True)
for im in bpy.data.images: print("IMG", im.name, im.source, im.filepath, bool(im.packed_file))
for o in bpy.data.objects:
    if o.parent is None and not o.name.startswith("WV_drop"): print("KEEP", o.name, o.hide_render)
p = r"D:\Blender Videos\museum\worlds\water_wave\base.blend"; bpy.context.preferences.filepaths.save_version = 0; bpy.ops.wm.save_as_mainfile(filepath=p, compress=True); print("SAVED %.0f MB" % (os.path.getsize(p)/1e6))
