# what the save would carry for R01, printed from inside a real build (no save)
import bpy, sys, os
sys.path.insert(0, "core"); import film
S = film.build([1, 120], (1, 120), {}, None if len(sys.argv) < 1 else ["B1", "B2", "POSE"]); um = bpy.data.user_map()
for i in bpy.data.images:
    if i.library or "hamon" in i.name: print("IMG", i.name, "|lib", i.library and i.library.name, i.library and i.library.filepath, "|src", i.source, "|packed", bool(i.packed_file), "|path", i.filepath, "|map", i in um, "|users", i.users, [x.name for x in um.get(i, ())][:3])
