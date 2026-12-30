"""mistcmp.py out.jpg dir amount f1 f2..: left = without, right = with distance mist from the alpha channel (EXR written by var.py mist=1)"""
import os, sys; os.environ["OPENCV_IO_ENABLE_OPENEXR"] = "1"; sys.path.insert(0, r"{{FOLDER}}/common")
import cv2, numpy as np, grade, power
R = []; A = float(sys.argv[3]); EV = power.exposure_curve()
for f in map(int, sys.argv[4:]):
    raw = cv2.imread(f"{sys.argv[2]}/base_f{f:04d}.exr", cv2.IMREAD_UNCHANGED); lin = cv2.cvtColor(raw[..., :3], cv2.COLOR_BGR2RGB).astype(np.float32); lin = grade.add_air(lin, f"{sys.argv[2]}/air/f{f:04d}.exr", f)
    d = 3 + 60 * np.clip(raw[..., 3], 0, 1); m = 1 - np.exp(-np.maximum(d - 4, 0) / 26); c = np.float32([.93, 1.0, 1.04]); add = (A / 2 ** EV[f - 1] * m)[..., None] * c
    a, b = (np.ascontiguousarray(grade.grade(x.astype(np.float32), f))[..., ::-1] for x in (lin, lin * (1 - .10 * m[..., None]) + add)); R.append(np.hstack([a, b])); print(f, "depth 5/50/95%%: %s" % np.percentile(d, (5, 50, 95)).round(1), "lift at far 10%%: %.1f of 255" % (b.astype(float).mean(2)[d > np.percentile(d, 90)].mean() - a.astype(float).mean(2)[d > np.percentile(d, 90)].mean()))
S = np.vstack(R); cv2.imwrite(sys.argv[1], S, [1, 90])
