# pre= script: re-read look.json and rebuild moon, haze and lamps without rebuilding the scene file
import sys; sys.path.insert(0, r"{{FOLDER}}/common"); import power, rig, bpy
for o in [o for o in bpy.data.objects if o.name.startswith("GREY_")]: print("LIGHT: stand-in removed", o.name); bpy.data.objects.remove(o)
for n in ("LIGHT_moon", "LIGHT_moon_air", "LIGHT_haze"):
    if n in bpy.data.objects: bpy.data.objects.remove(bpy.data.objects[n])
for w in list(bpy.data.worlds): bpy.data.worlds.remove(w)
for c in list(bpy.data.collections):
    if c.name.startswith("LIGHT_air_rec"): bpy.data.collections.remove(c)
bpy.context.scene.world = rig.build_static(bpy.data.collections["LIGHT"]); power.apply(bpy.context.scene)
