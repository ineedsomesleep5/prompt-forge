"""make the staged army live: blend, meta, layout and passes together"""
import os, shutil
S = "work/ARMY/stage/"
for a, b in (("ARMY.blend", "publish/ARMY.blend"), ("ARMY_late.blend", "publish/ARMY_late.blend"), ("army_meta.json", "core/army_meta.json"), ("army_layout.npz", "core/army_layout.npz"), ("army_actors.json", "core/army_actors.json"), ("passes.json", "work/ARMY/data/passes.json")): shutil.copy2(S + a, b + ".new")
for b in ("publish/ARMY_late.blend", "publish/ARMY.blend", "core/army_meta.json", "core/army_layout.npz", "core/army_actors.json", "work/ARMY/data/passes.json"): os.replace(b + ".new", b)
for a, b in (("work/ARMY/army_next.py", "core/army.py"), ("work/ARMY/B3_next.py", "beats/B3.py")): shutil.copy2(a, b + ".new"); os.replace(b + ".new", b)
print("live")
