import sys, numpy as np, cv2; sys.argv, a = ["x"], sys.argv[1:]; exec(open("work/ASM/seamcmp.py").read().split("R = []")[0].split('"""', 2)[2])
x, X, Y = a[0], float(a[1]), float(a[2]); p, q, f = x.split(":"); A, B = rd(f"work/ASM/seam/{p}_{int(f):04d}.exr"), rd(f"work/ASM/seam/{q}_{int(f):04d}.exr"); h, w = A.shape[:2]
y0 = int(np.clip(Y*h - 100, 0, h - 200)); x0 = int(np.clip(X*w - 150, 0, w - 300)); c = lambda i: cv2.resize(i[y0:y0+200, x0:x0+300], None, fx=3, fy=3); cv2.imwrite("stills/ASM/seamzoom.png", np.hstack([c(A), c(B)]).clip(0, 255).astype("u1"))
