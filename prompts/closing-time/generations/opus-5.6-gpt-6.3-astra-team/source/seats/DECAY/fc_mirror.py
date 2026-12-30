"""Where does the food court floor (z 4.8) mirror the neon palm and the menu boards, and is that point in the frame? Pure geometry, no occlusion."""
import json, numpy as np
C = {c["f"]: c for c in json.load(open("common/camera.json"))["frames"]}
def R(q):
    w, x, y, z = q; return np.array([[1-2*(y*y+z*z), 2*(x*y-w*z), 2*(x*z+w*y)], [2*(x*y+w*z), 1-2*(x*x+z*z), 2*(y*z-w*x)], [2*(x*z-w*y), 2*(y*z+w*x), 1-2*(x*x+y*y)]])
def proj(f, p):
    c = C[f]; v = R(c["quat"]).T @ (np.array(p) - c["pos"]);
    if v[2] > -.05: return None
    k = c["lens"] / 36 * 1920; return 960 + v[0] / -v[2] * k, 540 - v[1] / -v[2] * k
T = {"palm trunk": [(45.6, 2.84, z) for z in (5.2, 6.0, 6.4)], "palm fronds": [(45.6, 2.84, z) for z in (6.9, 7.2)]}
for i, y in enumerate((12.0, -12.0)): T["menu y%+d" % y] = [(x, y, 7.45) for x in (45.5, 50, 55, 60)]
T["pendant"] = [(51.28, -1.2, 6.83)]
Z = 4.8
for f in range(880, 1441, 20):
    c = C[f]; h = c["pos"][2] - Z; out = []
    for n, ps in T.items():
        for p in ps:
            t = h / (h + p[2] - Z); g = [c["pos"][0] + t * (p[0] - c["pos"][0]), c["pos"][1] + t * (p[1] - c["pos"][1]), Z]; s = proj(f, g)
            if s and 0 < s[0] < 1920 and 0 < s[1] < 1080: out.append(f"{n} z{p[2]} @({g[0]:.2f},{g[1]:.2f}) px({s[0]:.0f},{s[1]:.0f})")
    print(f, "cam", [round(v, 2) for v in c["pos"]], "yaw", round(c["yaw"]), "pitch", round(c["pitch"], 1), "|", "; ".join(out))
