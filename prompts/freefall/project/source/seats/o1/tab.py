"""python seats/o1/tab.py f0 f1 step   the camera in numbers"""
import sys; from pathlib import Path
import numpy as np
R = Path(__file__).resolve().parents[2]; sys.path[:0] = [str(R / "seats/o1"), str(R / "common")]
import camera as c, freefall_common as fc
s = c.sol(); C, P = s["C"], s["P"]; fw = -s["M"][np.arange(1, 721) * c.SUB][:, :, 2]; t = np.degrees(np.arccos(np.clip((fw[1:] * fw[:-1]).sum(1), -1, 1))) * 24
for f in range(*(int(x) for x in sys.argv[1:4])):
    i = f * c.SUB; print(f, "v in", round(float(np.linalg.norm(C[i + c.SUB] - C[i - c.SUB]) * 12), 2), "stage", round(float(np.linalg.norm(P[i + c.SUB] - P[i - c.SUB]) * 12), 2), "C", C[i].round(2), "up", round(float(s["up"][i])), "side", round(float(s["side"][i])), "turn", round(float(t[f - 1])), "lens", round(float(s["lens"][i])), "focus", round(float(s["focus"][i]), 2), "f/", round(float(s["fstop"][i]), 1), "shutter", c.shutter(f))
