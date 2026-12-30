"""floor point under a pixel of the film camera: px.py z frame:px,py (in 960x540) ..."""
import json, sys, numpy as np
C = {c["f"]: c for c in json.load(open("common/camera.json"))["frames"]}
def R(q): w, x, y, z = q; return np.array([[1-2*(y*y+z*z), 2*(x*y-w*z), 2*(x*z+w*y)], [2*(x*y+w*z), 1-2*(x*x+z*z), 2*(y*z-w*x)], [2*(x*z-w*y), 2*(y*z+w*x), 1-2*(x*x+y*y)]])
Z = float(sys.argv[1])
for a in sys.argv[2:]:
    f, p = a.split(":"); f = int(f); px, py = map(float, p.split(",")); c = C[f]; k = 36 / c["lens"] / 960; d = R(c["quat"]) @ np.array([(px - 480) * k, -(py - 270) * k, -1.0]); o = np.array(c["pos"]); t = (Z - o[2]) / d[2]; q = o + t * d; print(a, "floor (%.2f, %.2f)" % (q[0], q[1]), "distance %.1f" % np.linalg.norm(q - o))
