"""LIGHT's test world from the newest real seat files, stand-ins (keys.py) only for what is missing. python tools/bl.py build LIGHT seats/LIGHT/world.py"""
import sys, os, re, time
sys.path.insert(0, r"{{FOLDER}}/common")
import bpy, numpy as np, math, random
from mathutils import Vector, Matrix
import ct, power, rig, lampmat, neon
t0 = time.time(); s = ct.reset(); have = set(); random.seed(4)
def add(seat, f, name):
    p = ct.out(seat, f)
    if os.path.exists(p):
        try: c = ct.append(p, name); have.add(name); print("ADD", name, len(c.all_objects), "%.1fs" % (time.time() - t0), flush=True); return c
        except Exception as e: print("SKIP", name, e)
SH = next((x[6:] for x in sys.argv if x.startswith("shell=")), "shell.blend")
for a in (("SHELL", SH, "SHELL"), ("SHOPS", "shops.blend", "SHOPS"), ("MACHINES", "clock.blend", "CLOCK"), ("MACHINES", "esc.blend", "ESC"), ("MACHINES", "screens.blend", "SCREENS"), ("MACHINES", "ride.blend", "RIDE"), ("MACHINES", "small.blend", "SMALL"), ("DECAY", "decay.blend", "DECAY"), ("TABLE", "table.blend", "TABLE"), ("TABLE", "food.blend", "FOOD"), ("LIGHT", "light.blend", "LIGHT")): add(*a)
src = open(r"{{FOLDER}}/seats/LIGHT/keys.py", encoding="utf8").read(); D = ct.coll("DRESS"); G = dict(globals())
add("SHELL", "grey.blend", "GREY"); hv = lambda p: any(o.name.startswith(p) for o in s.objects); lit = any(o.name.startswith("SHELL_") and o.get("ct_kind") == "tube" for o in s.objects); kept = []
for o in list(bpy.data.collections["GREY"].all_objects):
    n = o.name.removeprefix("GREY_")
    if n.startswith(("bar_", "barbody", "gallery", "soffit", "merc")): k = not lit
    elif n.startswith("exit_"): k = not hv("SHELL_exit")
    elif n.startswith(("store_", "banners")): k = "SHOPS" not in have
    elif n == "clock": k = "CLOCK" not in have
    elif n == "escalators": k = "ESC" not in have
    elif n == "small": k = "RIDE" not in have
    elif n.startswith("pendant"): k = "TABLE" not in have
    elif n == "tables": k = "FOOD" not in have
    elif n == "plants": k = "DECAY" not in have and not hv("SHELL_planter")
    elif n == "furniture": k = not hv("SHELL_bench")
    elif n == "fountain": k = not hv("SHELL_fountain")
    elif n == "railing": k = not hv("SHELL_rail")
    elif n == "skylight": k = not hv("SHELL_sky")
    elif n.startswith("food_"): k = not hv("SHELL_" + n)
    else: k = "SHELL" not in have
    if "SHELL" in have and "SHOPS" in have and "FOOD" in have: k = False      # everything real is there: a grey box would sit inside the real wall
    if k: kept.append(n)
    else: bpy.data.objects.remove(o)
print("GREY kept", kept)
exec(src[src.index("# ---------------------------------------------------------------- materials"):src.index("# ---------------------------------------------------------------- roof glass")], G)
if not hv("SHELL_sky"): exec(src[src.index("# ---------------------------------------------------------------- roof glass"):src.index("# ---------------------------------------------------------------- signs")], G)
if "SCREENS" not in have or "FOOD" not in have:
    exec(src[src.index("def screen("):src.index("pal = [")], G)
if "SCREENS" not in have: exec(src[src.index("pal = ["):src.index("def hal(")], G)
if "FOOD" not in have: i = src.index("M = neon.plane((ct.PALM"); exec(src[i:src.index("for i, (x, y, c) in enumerate(((3.4")], G)
ct.film_camera(s); power.apply(s)
from collections import Counter
tg = power.tagged(s); print("TAGS", Counter((o.name.split("_")[0], o["ct_kind"]) for o in tg)); print("LAMPS", len([o for o in s.objects if o.type == "LIGHT"]), Counter(o.name.split("_")[1] for o in s.objects if o.type == "LIGHT")); ex = [o.name for o in s.objects if o.type == "LIGHT" and not o.name.startswith("LIGHT_")]; print("FOREIGN LAMPS", ex[:20])
bpy.ops.wm.save_as_mainfile(filepath=ct.ROOT + "/seats/LIGHT/test/world.blend"); print("SAVED %.1fs" % (time.time() - t0))
