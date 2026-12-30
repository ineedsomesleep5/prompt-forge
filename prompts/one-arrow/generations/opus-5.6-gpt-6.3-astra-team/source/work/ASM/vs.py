"""vs.py OUT A.exr B.exr [x0 y0 w h] : two raw frames side by side (simple tone curve), optional crop in 0..1"""
import sys, numpy as np, cv2; a = sys.argv[1:]; sys.argv = ["x"]; src = open("work/ASM/seamcmp.py").read(); exec("import numpy as np, cv2, OpenEXR\ndef rd(p):" + src.split("def rd(p):", 1)[1].split("R = []")[0])
rd2 = lambda p: rd(p); A, B = rd2(a[1]), rd2(a[2]); c = [float(v) for v in a[3:7]] or [0, 0, 1, 1]
def cut(i): h, w = i.shape[:2]; j = i[int(c[1]*h):int((c[1]+c[3])*h), int(c[0]*w):int((c[0]+c[2])*w)]; return cv2.resize(j, (960, int(960 * j.shape[0] / j.shape[1])), interpolation=cv2.INTER_CUBIC)
cv2.imwrite(a[0], np.hstack([cut(A), cut(B)]).clip(0, 255).astype("u1"))
