"""gcmp.py out.jpg new_grade.py dir f1 f2 ..: left = current common/grade.py, right = the draft, plus brightness percentiles"""
import os, sys, importlib.util, time
os.environ["OPENCV_IO_ENABLE_OPENEXR"] = "1"; sys.path.insert(0, r"{{FOLDER}}/common")
import cv2, numpy as np, grade
sp = importlib.util.spec_from_file_location("gn", sys.argv[2]); G = importlib.util.module_from_spec(sp); sp.loader.exec_module(G); R = []
for f in map(int, sys.argv[4:]):
    x = grade.add_air(grade.read(f"{sys.argv[3]}/base_f{f:04d}.exr"), f"{sys.argv[3]}/air/f{f:04d}.exr", f); row = []
    for n, m in (("old", grade), ("new", G)):
        t = time.time(); g = np.ascontiguousarray(m.grade(x.copy(), f))[..., ::-1]; t = time.time() - t; l = cv2.resize(g, (480, 270), interpolation=cv2.INTER_AREA).astype(float) @ [.0722, .7152, .2126]; row.append(g)
        print(f, n, "%.2fs" % t, [int(np.percentile(l, q)) for q in (50, 75, 90, 97, 99, 99.7)], ">220 %.1f%%" % (100 * (l > 220).mean()))
    R.append(np.hstack(row))
S = np.vstack(R); cv2.imwrite(sys.argv[1], cv2.resize(S, (1440, int(S.shape[0] * 1440 / S.shape[1])), interpolation=cv2.INTER_AREA), [1, 90])
