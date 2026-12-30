"""big.py dir frame x0,y0,x1,y1 zoom : graded frame full size + enlarged crop"""
import os, sys; os.environ["OPENCV_IO_ENABLE_OPENEXR"] = "1"; sys.path.insert(0, "{{FOLDER}}/common"); import cv2, numpy as np, grade
d, f = sys.argv[1], int(sys.argv[2]); n = sys.argv[5] if len(sys.argv) > 5 else "base"; l = grade.read(f"{d}/{n}_f{f:04d}.exr"); g = np.ascontiguousarray(grade.grade(grade.add_air(l, f"{d}/air/f{f:04d}.exr", f), f))
cv2.imwrite(d + f"_{f:04d}.png", g[..., ::-1]); x0, y0, x1, y1 = map(int, sys.argv[3].split(",")); z = float(sys.argv[4]); cv2.imwrite(d + f"_{f:04d}c.png", cv2.resize(g[y0:y1, x0:x1], None, fx=z, fy=z, interpolation=cv2.INTER_CUBIC)[..., ::-1])
