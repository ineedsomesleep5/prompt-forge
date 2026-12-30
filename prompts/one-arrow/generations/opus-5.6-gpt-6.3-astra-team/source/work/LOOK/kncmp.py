import sys, os; new = sys.argv[1] == "new"; sys.path[:0] = (["tmp/LOOK/kn"] if new else []) + ["post", "work/LOOK"]
import numpy as np; 
if new:
    import importlib.util as iu; q = iu.spec_from_file_location("kernels", "tmp/LOOK/kn/kernels.py"); m = iu.module_from_spec(q); sys.modules["kernels"] = m; q.loader.exec_module(m)
import grade; from lg import load
for t, f in (x.split(":") for x in sys.argv[2:]):
    G, m = load(f"stills/LOOK/F_{t}_{int(f):04d}.exr"); np.save(f"tmp/LOOK/kn/{sys.argv[1]}_{f}.npy", grade.grade(np.ascontiguousarray(G[""]), m, int(f), {}))
