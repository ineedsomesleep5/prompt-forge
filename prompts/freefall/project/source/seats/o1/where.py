"""python seats/o1/where.py f0-f1xstep x,y,z [x,y,z ..] [w]   where points of the chandelier frame (w: of the world) are in the picture"""
import sys; from pathlib import Path
import numpy as np
R = Path(__file__).resolve().parents[2]; sys.path[:0] = [str(R / "seats/o1"), str(R / "common")]
import camera as c
a, _, s = sys.argv[1].partition("x"); a, _, b = a.partition("-"); pts = np.array([[float(v) for v in p.split(",")] for p in sys.argv[2:] if "," in p]); s0 = c.sol()
for f in range(int(a), int(b or a) + 1, int(s or 1)):
    Rm, p = c.body(np.array([float(f)])); q = pts if sys.argv[-1] == "w" else pts @ Rm[0].T + p[0]
    print(f, " ".join(f"({u:+.2f},{v:+.2f},{d:.2f})" for u, v, d in c.project(f, q)), f"lens {s0['lens'][f*c.SUB]:.0f} up {s0['up'][f*c.SUB]:.0f}")
