"""python seats/o1/gap.py f [f ..]   how much of each direction is covered by pieces, from the camera's place: rows nose up, columns nose right"""
import sys; from pathlib import Path
import numpy as np
R = Path(__file__).resolve().parents[2]; sys.path[:0] = [str(R / "seats/o1"), str(R / "seats/o2"), str(R / "common")]
import camera as c, motion, freefall_common as fc
T = motion.T; kd = np.asarray(T["kind"]); h = np.array([sorted(k["half"]) for k in T["kinds"]])[kd]; w = 4 * h[:, 1] * h[:, 2] * .7
S = np.arange(-90, 91, 12); U = np.arange(-30, 25, 9)
for f in map(int, sys.argv[1:]):
    p = motion.state(float(fc.phys(f)))[0] - c.sol()["P"][f * c.SUB]; d = np.linalg.norm(p, axis=1); up = np.degrees(np.arctan2(p[:, 2], np.hypot(p[:, 0], p[:, 1]))); si = np.degrees(np.arctan2(p[:, 0], p[:, 1]))
    near = np.zeros((len(U), len(S))); al = near.copy()
    for i, u in enumerate(U):
        for j, s in enumerate(S):
            m = (abs(up - u) < 5) & (abs((si - s + 180) % 360 - 180) < 9) & (d > .1); om = np.radians(10) * np.radians(18) * np.cos(np.radians(u)); al[i, j] = 1 - np.exp(-np.sum(np.minimum(w[m] / d[m] ** 2, om)) / om)
    print("frame", f, "covered share, nose right:", *[f"{s:4d}" for s in S]); [print(f"   up {u:4d}                   ", *[f"{x:4.2f}" for x in al[i]]) for i, u in reversed(list(enumerate(U)))]
