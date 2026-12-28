"""python film.py <folder in> <folder out>: the lens comes out of the lip at 266; the water runs off it in strands over five frames instead of being gone from one picture to the next.
Works on the finished pictures o_0265 (still in the water) and o_0266..o_0271; the input stays as it is when the folders differ"""
import sys, os, cv2, numpy as np
A, B = sys.argv[1:3]; os.makedirs(B, exist_ok=True); rd = lambda f: cv2.imread("%s/o_%04d.png" % (A, f)).astype(np.float32)/255
def noise(X, Y, seed):
    r = np.random.default_rng(seed); G = r.random((64, 64), dtype=np.float32); G = np.pad(G, ((0, 3), (0, 3)), mode="wrap"); x, y = np.mod(X, 64), np.mod(Y, 64); return cv2.remap(G, x.astype(np.float32), y.astype(np.float32), cv2.INTER_CUBIC)
S = lambda a, b, x: (lambda q: q*q*(3-2*q))(np.clip((x-a)/(b-a), 0, 1))
W0 = rd(265); H, W = W0.shape[:2]; y, x = np.mgrid[0:H, 0:W].astype(np.float32); u = x/W; v = y/W; under = cv2.GaussianBlur(W0, (0, 0), W*.02)
for f, lev in ((266, .30), (267, .49), (268, .62), (269, .72), (270, .82), (271, .90)):
    I = rd(f); k = f-266; vv = v-.16*k                      # the film slides down the glass
    bend = .05*(noise(u*3+7, vv*3, 5)-.5); n = .50*noise((u+bend)*7, vv*2.1, 1)+.32*noise((u+bend)*17, vv*4.0, 2)+.18*noise((u+bend)*41, vv*9, 3); n = n+.10*(v-.62)      # strands along the fall, the upper part of the glass is dry first
    n = .5+(n-.5)*1.35; t = np.clip((n-lev)/.22, 0, 1); t = t*t*(3-2*t); th = cv2.GaussianBlur(t, (0, 0), W*.0035)
    gx = cv2.Sobel(th, cv2.CV_32F, 1, 0, ksize=3)/8*W; gy = cv2.Sobel(th, cv2.CV_32F, 0, 1, ksize=3)/8*W; s = W*(.0013-.00015*k); J = cv2.remap(I, x-np.clip(gx*s, -W*.05, W*.05), y-np.clip(gy*s*.5, -W*.05, W*.05), cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT)
    a = (th*(.80-.13*k))[..., None]; O = J*(1-a)+(.65*W0+.35*under)*a; rim = np.clip((-gx*.75-gy*.65)*.012, 0, 1)*th*(1-th)*4; O = O+(1-O)*(rim*.38)[..., None]*np.array([1., .97, .92])
    cv2.imwrite("%s/o_%04d.png" % (B, f), np.clip(O*255+.5, 0, 255).astype(np.uint8)); print("OUT", f, "covered %.0f %%" % (100*float((th > .3).mean())))
