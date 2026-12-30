"""Rebuilds seats/DECAY/out/decay.blend. args after --: module names to build (default all)"""
import sys, time, importlib, traceback
sys.path[:0] = [r"{{FOLDER}}/common", r"{{FOLDER}}/seats/DECAY"]
import bpy, ct
ct.reset(); top = ct.coll("DECAY"); Z = {k: ct.coll("DECAY." + k, top) for k in ("COURT", "CONC", "UPPER", "ESC", "FOOD", "WEST", "OUT")}
A = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
MODS = A or ["litter", "plants", "props", "finds", "air", "fset"]; t = time.time()
for m in MODS:
    try: importlib.import_module(m).build(Z); print("built", m, f"{time.time()-t:.1f}s")
    except ModuleNotFoundError as e: print("no module", e)
    except Exception: traceback.print_exc(); print("FAILED", m)
tri = sum(len(p.vertices) - 2 for me in bpy.data.meshes for p in me.polygons); print("objects", len(top.all_objects), "unique tris", tri)
ct.save("DECAY", "decay.blend" if not A else "part_" + "_".join(A) + ".blend")
