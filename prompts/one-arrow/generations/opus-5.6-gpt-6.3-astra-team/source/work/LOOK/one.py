"""python work/LOOK/one.py out.png in.exr frame [k=v,..] [x0,y0,x1,y1 of the picture 0..1] : one graded picture, crop scaled up; prints the linear peak and medians of the crop"""
import sys; sys.path.insert(0, "post"); import grade, cv2, numpy as np
out, src, f = sys.argv[1:4]; ex = {t.split("=")[0]: float(t.split("=")[1]) for t in (sys.argv[4] if len(sys.argv) > 4 else "").split(",") if t}
a, m = grade.read(src); i = grade.grade(a, m, int(f), ex); h, w = i.shape[:2]
if len(sys.argv) > 5:
    x0, y0, x1, y1 = (float(v) for v in sys.argv[5].split(",")); s = np.s_[int(y0*h):int(y1*h), int(x0*w):int(x1*w)]; c = a[s]; print("linear p50/p90/p99", [np.round(np.percentile(c[..., k], (50, 90, 99)), 3).tolist() for k in range(3)]); i = i[s]
k = min(3, 1600 / i.shape[1]); cv2.imwrite(out, cv2.resize(i, None, fx=k, fy=k, interpolation=cv2.INTER_CUBIC if k > 1 else cv2.INTER_AREA))
