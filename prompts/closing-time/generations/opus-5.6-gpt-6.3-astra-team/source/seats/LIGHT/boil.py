"""boil.py dir f0 f1 : does the denoiser crawl? Grades neighbours WITHOUT grain, takes the camera move out with optical flow, and looks at what is left in slow blotches (blur 6 px) and in fine detail. Code values of 255"""
import os, sys; os.environ["OPENCV_IO_ENABLE_OPENEXR"] = "1"; sys.path.insert(0, "{{FOLDER}}/common"); import cv2, numpy as np, grade; cv2.setNumThreads(3)
d, a, b = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]); P = None; w = []; worst = (0, None)
def load(f):
    p = f"{d}/f{f:04d}.exr"
    if not os.path.exists(p): return None
    l = grade.read(p); g = np.clip(np.asarray(l) * 2.0 ** float(grade.power.exposure_curve()[f - 1]), 0, 4); g = (g @ [.2126, .7152, .0722]) if g.ndim == 3 else g; return (255 * np.clip(g / (g + .6) * 1.15, 0, 1)).astype(np.float32)     # simple smooth tone curve, no grain, no LUT
dis = cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_FAST)
for f in range(a, b + 1):
    g = load(f)
    if g is None: P = None; continue
    if P is not None:
        fl = dis.calc(g.astype(np.uint8), P.astype(np.uint8), None); h, k = g.shape; X, Y = np.meshgrid(np.arange(k, dtype=np.float32), np.arange(h, dtype=np.float32)); Q = cv2.remap(P, X + fl[..., 0], Y + fl[..., 1], cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE); D = g - Q; D -= cv2.GaussianBlur(D, (0, 0), 60)
        edge = cv2.dilate((np.abs(cv2.Laplacian(cv2.GaussianBlur(g, (0, 0), 1.5), cv2.CV_32F)) > 2.0).astype(np.uint8), np.ones((9, 9))) > 0; ok = ~edge; ok[:40] = ok[-40:] = False; ok[:, :40] = ok[:, -40:] = False
        S = cv2.GaussianBlur(D, (0, 0), 6); lo = S[ok]; hi = (D - cv2.GaussianBlur(D, (0, 0), 2))[ok]; r = (f, ok.mean(), lo.std(), np.percentile(np.abs(lo), 99), hi.std(), float(np.abs(fl).mean())); w.append(r); print("f%04d calm area %.0f%%  blotches rms %.2f p99 %.2f  fine %.2f  move %.1f px" % (r[0], 100 * r[1], *r[2:]), flush=True)
    P = g
w = np.array(w)
if len(w): print("ALL: blotches rms median %.2f, worst %.2f at f%d" % (np.median(w[:, 2]), w[:, 2].max(), w[np.argmax(w[:, 2]), 0]))
