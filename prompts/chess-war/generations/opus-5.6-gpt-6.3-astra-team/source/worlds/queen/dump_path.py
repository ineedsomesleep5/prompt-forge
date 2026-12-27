import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from qn_boot import *
import numpy as np, qn_beats as B
p = B.camera(); F = np.arange(1165, 1502); P = np.array([[*p(f)[0]] for f in F]); np.savez(os.path.join(HERE, "geo", "cam.npz"), F=F, P=P, S=np.array([[B.size_at(n, f) for f in F] for n in ("gold_a", "gold_b", "gold_c")]), hit=B.HIT, gal=B.GALAXY)
v = np.linalg.norm(np.diff(P, axis=0), axis=1); print("INFO speed", [(int(f), round(float(x), 1)) for f, x in zip(F[::9], v[::9])])
