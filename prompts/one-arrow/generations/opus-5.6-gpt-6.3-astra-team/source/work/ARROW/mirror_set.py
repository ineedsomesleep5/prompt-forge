"""choose a mirror picture: mirror_set.py IMAGE.exr REFLMAP.json GAIN  -> merges u0 v0 zu zv uup vup of refl_map.py into work/ARROW/mirror.json (axes stay)"""
import sys, json
J = json.load(open('work/ARROW/mirror.json')); J.update(json.load(open(sys.argv[2])), image=sys.argv[1], gain=float(sys.argv[3])); json.dump(J, open('work/ARROW/mirror.json', 'w')); print({k: v for k, v in J.items() if k not in ('ed', 'ex', 'ey')})
