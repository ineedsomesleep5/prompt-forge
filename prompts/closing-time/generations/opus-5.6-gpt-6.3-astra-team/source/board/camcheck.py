"""speeds, turn rates, clearances of common/camera.json"""
import sys; sys.path.insert(0, r"{{FOLDER}}/common")
import ct, numpy as np
R = ct.load("camera.json")["frames"]; P = np.array([r["pos"] for r in R]); Q = np.array([r["quat"] for r in R]); print(len(R), "frames", {k: R[0][k] for k in R[0]})
w, x, y, z = Q.T; fwd = -np.stack([2*(x*z + w*y), 2*(y*z - w*x), 1 - 2*(x*x + y*y)], 1); right = np.stack([1 - 2*(y*y + z*z), 2*(x*y + w*z), 2*(x*z - w*y)], 1)
v = np.linalg.norm(np.diff(P, axis=0), axis=1) * 24; a = np.degrees(np.arccos(np.clip((fwd[1:] * fwd[:-1]).sum(1), -1, 1))) * 24; roll = np.degrees(np.arcsin(np.clip(right[:, 2], -1, 1)))
print("max speed %.2f at f%d | max turn %.0f deg/s at f%d | max roll %.2f" % (v.max(), v.argmax() + 1, a.max(), a.argmax() + 1, abs(roll).max()))
for s in range(0, 60, 2):
    i = s * 24; yaw = np.degrees(np.arctan2(fwd[i, 1], fwd[i, 0])); print(f"{s:2d}s f{i+1:4d} pos {P[i,0]:6.2f} {P[i,1]:5.2f} {P[i,2]:4.2f} yaw {yaw:6.1f} pitch {np.degrees(np.arcsin(fwd[i,2])):5.1f} lens {R[i]['lens']:.0f} focus {R[i]['focus']:5.2f} f/{R[i].get('fstop',0)} v {v[i:i+48].mean():.2f}/{v[i:i+48].max():.2f} turn {a[i:i+48].mean():.0f}/{a[i:i+48].max():.0f}")
