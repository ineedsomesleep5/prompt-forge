"""army_meta.json from the parts' json files (what merge.py writes), without Blender. meta.py [stage]"""
import json, glob, sys
J = lambda f: json.load(open(f)); D = "work/ARMY/data/"
m = dict(levels=4, spear_levels=3, soldiers=[J(f) for f in sorted(glob.glob(D + "sol_*.json"))], spears=J(D + "spears.json") + [J(f) for f in sorted(glob.glob(D + "sashi_*.json"))], flags=[J(f) for f in sorted(glob.glob(D + "flag_*.json"))])
json.dump(m, open("work/ARMY/stage/army_meta.json", "w"), indent=0); print({k: len(v) for k, v in m.items() if isinstance(v, list)})
