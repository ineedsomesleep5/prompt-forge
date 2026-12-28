"""filament maps + colour of the painting -> light of the sky (linear rgb). Preview: python sn_tone.py <lic width> -> work/sky_match.jpg (4:5 match crop beside the painting)"""
import os, sys; os.environ["OPENCV_IO_ENABLE_OPENEXR"] = "1"
import cv2, numpy as np
from sn_const import *
cv2.setNumThreads(4); W = r"D:\Blender Videos\museum\worlds\starry\work"
def base(z):
    """where the light is (0..1.2): brightness of the paint, both swirls lifted, the pale band over the hills kept, everything else calmer and darker"""
    c = z["col"]; Y = c@np.array([.25, .6, .15], np.float32); B = np.clip((Y-.20)/.42, 0, 1.15); H, W_ = B.shape; px = np.linspace(DOM[0], DOM[1], W_); py = np.linspace(DOM[3], DOM[2], H); X, V = np.meshgrid(px/K+456, 570-py/K)
    sw = lambda cx, cy, r0: np.exp(-(np.hypot(X-cx, V-cy)/r0)**4); g = sw(492, 398, 205)+.95*sw(712, 566, 118)+.45*sw(806, 188, 200); band = np.exp(-((V-(760-.42*np.clip(X-560, 0, 400)))/85)**2)*np.clip((X-200)/60, 0, 1); behind = np.clip((V-640)/120, 0, 1)*np.clip((330-X)/60, 0, 1)
    return np.clip(B*(.44*np.clip(1-g, 0, 1)+g*1.18+band*.62)*(1-.75*behind), 0, 1.2).astype(np.float32), c
E1, G0, K0, K1, K2, OFF = 2.7, 1.30, .62, .62, .58, .55
st = lambda x, a, b: (lambda t: t*t*(3-2*t))(np.clip((x-a)/(b-a), 0, 1))
def pal(P, t): x = [q[0] for q in P]; return np.stack([np.interp(t, x, [q[1][i] for q in P]) for i in range(3)], -1)
def yellow(c): return np.clip((c[..., 0]+c[..., 1]-1.45*c[..., 2])*2.6, 0, 1)
def tone(S, b, c, ye=None):
    """S = silk, strands, threads (float32, same size as b) -> linear rgb"""
    I = (b**E1*G0+.007)*np.exp(K0*S[0]+K1*S[1]*(.4+b)+K2*S[2]*(.3+b)-OFF); t = np.clip(np.sqrt(I), 0, 1.7); ye = np.clip((yellow(c) if ye is None else ye)+.92*st(b, .42, .85)*st(.75*S[0]+.75*S[1], .1, 1.5), 0, 1)[..., None]; return pal(SKY_BLUE, t)*(1-ye)+pal(SKY_GOLD, t)*ye, I
def view(x): x = np.maximum(x, 0); x = x*(1+x/9)/(1+x); return np.clip(x, 0, 1)**(1/2.2)
if __name__ == "__main__":
    n = sys.argv[1]; z = np.load(W+r"\flow.npz"); q = np.load(W+r"\lic_%s.npz" % n); H, Wd = q["arr_0"].shape
    x0, x1 = int((-.6-DOM[0])/3*Wd), int((.6-DOM[0])/3*Wd); y0, y1 = int((DOM[3]-.75)/2.1*H), H; S = [q["arr_%d" % i][y0:y1, x0:x1].astype(np.float32) for i in range(3)]
    b, c = base(z); f = lambda a: cv2.resize(a, (Wd, H), interpolation=cv2.INTER_LINEAR)[y0:y1, x0:x1]; L, I = tone(S, f(b.astype(np.float32)), f(c.astype(np.float32)))
    g = cv2.GaussianBlur(L, (0, 0), 22); from sn_view import agx; o = agx(L+.06*g)[..., ::-1]; o = (o*255).astype(np.uint8); print(o.shape)
    p = cv2.imread(r"D:\Blender Videos\museum\reference\paintings\starry.jpg"); hh = 1000; o1 = cv2.resize(o, (int(o.shape[1]*hh/o.shape[0]), hh), interpolation=cv2.INTER_AREA); p = cv2.resize(p, (int(p.shape[1]*hh/p.shape[0]), hh), interpolation=cv2.INTER_AREA)
    cv2.imwrite(W+r"\sky_match.jpg", np.hstack([o1, p[:, 200:1100]]), [1, 92]); h, w = o.shape[:2]; cv2.imwrite(W+r"\sky_crop.jpg", o[int(h*.18):int(h*.18)+900, int(w*.35):int(w*.35)+1000], [1, 93])
