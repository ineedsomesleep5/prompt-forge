"""the backdrop flames of core/backdrop.py in plain numpy: four moments, sharp on top and out of focus below"""
import sys, types, numpy as np, cv2; from unittest.mock import MagicMock
for m in ("bpy", "mathutils", "bmesh"): sys.modules[m] = MagicMock()
sys.path.insert(0, "core"); sys.modules.setdefault("common", MagicMock()); from ground import fbm
import re; src = open("core/backdrop.py", encoding="utf8").read(); T = eval(re.search(r"^TONGUES = (.*)$", src, re.M).group(1))
nz = lambda a, b, c, o: .5 + .30 * fbm(a + 17.3 * c, b - 9.1 * c, 400, o)
ss = lambda x, a, b, c=0., d=1.: c + (d - c) * (lambda q: q * q * (3 - 2 * q))(np.clip((x - a) / (b - a), 0, 1))
def fire(sd, tw, asp=.52, H=300):
    W = int(H * asp * 1.6); v, u = np.meshgrid(np.linspace(1.1, 0, H), np.linspace(-1.5, 1.5, W), indexing="ij"); t = tw * 1.5; dry = 0 * u
    for j, (c, h, w) in enumerate(T):
        Hh = h * ss(nz(0 * u + t * .9, 0 * u + sd * 1.7, j * 3.7, 2), .32, .68, .55, 1.12); y = v / Hh; wob = (nz(v * 2.1 - t + j * 3.1, 0 * u + sd, j * 1.9, 2) - .5) * (y * 1.05 + .10); fine = (nz(v * 6.5 - 2.2 * t + j * 5.3, u * 2 + sd, j * 2.3, 2) - .5) * (y * .42 + .10); x = np.abs(u - c + wob + fine)
        k = ss(w * np.maximum(1 - y, 0) ** .85 * ss(y, 0, .28, .7, 1.) - x, -.03, .15) * ss(y, .8, 1., 1., 0.); dry = 1 - (1 - dry) * (1 - .85 * k) if j else k
    k = dry * ss(nz(1.6 * (2.6 * u + sd), 1.6 * (3.4 * v - 1.4 * t), sd, 4), .32, .68, .16, 1.) * ss(v, 0, .05); col = np.array((.02, .19, 1.)) * (1 - k[..., None]) + np.array((.17, .55, 1.)) * k[..., None]; return .10 + 6.2 * k[..., None] * col
R = [np.hstack([fire(sd, tw) for tw in (0., .12, .24, .36)]) for sd in (1., 5.)]; im = np.vstack([np.hstack(R), cv2.GaussianBlur(np.hstack(R).astype(np.float32), (0, 0), 9)]); cv2.imwrite("stills/WORLD/flame.jpg", (255 * (1 - np.exp(-im * .9)) ** .55).clip(0, 255).astype(np.uint8), [1, 90])
