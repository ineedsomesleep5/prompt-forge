"""python seats/o1/clear_map.py z [z ..]   distance to the nearest metal in mm at height z, chandelier frame: rows radius, columns azimuth"""
import sys; sys.argv, zs = [sys.argv[0], "0", "0", "1"], [float(x) for x in sys.argv[1:]]
from pathlib import Path; sys.path.insert(0, str(Path(__file__).resolve().parent))
from lane_search import *
AZ = np.arange(-108, -59, 6); RR = np.arange(.3, 1.05, .1)
for z in zs:
    print("z", z, "az", *[f"{a:4d}" for a in AZ])
    for r in RR: x = np.radians(AZ); print(f"  r {r:.1f}  ", *[f"{int(1000 * d):4d}" for d in tree.query(np.stack([r * np.cos(x), r * np.sin(x), np.full(len(x), z)], 1))[0]])
