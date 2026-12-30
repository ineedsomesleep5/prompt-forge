"""only the layout (men, spears, flags, passes) goes live; the men themselves stay"""
import os, shutil
S = "work/ARMY/stage/"; L = (("army_layout.npz", "core/army_layout.npz"), ("army_actors.json", "core/army_actors.json"), ("passes.json", "work/ARMY/data/passes.json"))
for a, b in L: shutil.copy2(b, "work/ARMY/tl/prev_" + a); shutil.copy2(S + a, b + ".new")
for a, b in L: os.replace(b + ".new", b)
print("layout live")
