"""orientation of the strokes -> directed, inpainted, extended flow field in tan space of the match picture: work/flow.npz (vx, vy, col, dens)"""
import cv2, numpy as np
from sn_const import *
cv2.setNumThreads(4); R = r"D:\Blender Videos\museum"; W = R+r"\worlds\starry\work"
z = np.load(W+r"\orient.npz"); th, coh = z["th"], z["coh"]; im = cv2.imread(R+r"\reference\paintings\starry.jpg")
S = 1440; H0 = 1140; c2 = cv2.resize(np.cos(2*th), (S, H0)); s2 = cv2.resize(np.sin(2*th), (S, H0)); im = cv2.resize(im, (S, H0), interpolation=cv2.INTER_AREA).astype(np.float32)/255
mask = np.zeros((H0, S), np.uint8)                       # 255 = unknown (not sky)
cyp = [(285,55),(255,120),(255,330),(235,360),(205,345),(195,560),(160,880),(165,1140),(675,1140),(650,1000),(620,960),(640,875),(560,890),(535,780),(430,640),(395,690),(360,600),(350,450),(330,330),(310,170),(300,90)]
low = [(0,795),(110,780),(200,820),(530,815),(600,770),(690,782),(790,755),(812,700),(835,730),(960,698),(1050,730),(1200,678),(1285,630),(1310,585),(1400,560),(1440,570),(1440,1140),(0,1140)]
for p in (cyp, low): cv2.fillPoly(mask, [np.array(p, np.int32)], 255)
for (u, v), _, r in STARS.values(): cv2.circle(mask, (u, v), int(r*1.12), 255, -1)
cv2.circle(mask, MOON[0], int(150*1.0), 255, -1); mask[:12] = mask[:, :22] = 255; mask[:, -22:] = 255
# --- warp frame -> painting (thin plate spline)
P = [(b, a) for a, b, _ in STARS.values()]+[(MOON[1], MOON[0]), (SWIRL1[1], SWIRL1[0]), (SWIRL2[1], SWIRL2[0])]
P += [((330, 400), (540, 400)), ((640, 420), (940, 420)), ((492, 215), (725, 170)), ((492, 560), (690, 585)), ((600, 575), (895, 560)), ((840, 540), (1165, 540)), ((712, 460), (975, 410)), ((150, 760), (300, 760)), ((456, 760), (640, 760)), ((900, 600), (1400, 600)), ((620, 740), (840, 720)), ((-80, 0), (0, 0)), ((-80, 760), (0, 760)), ((960, 0), (1440, 0)), ((960, 400), (1440, 400))]
A = np.array([p[0] for p in P], float); B = np.array([p[1] for p in P], float); n = len(A)
U = lambda r2: np.where(r2 > 0, r2*np.log(np.maximum(r2, 1e-9)), 0)
M = np.zeros((n+3, n+3)); M[:n, :n] = U(((A[:, None]-A[None])**2).sum(-1))+np.eye(n)*3e4; M[:n, n] = 1; M[:n, n+1:] = A; M[n, :n] = 1; M[n+1:, :n] = A.T
C = np.linalg.solve(M, np.vstack([B, np.zeros((3, 2))]))
NX, NY = 1500, 1050; px = np.linspace(DOM[0], DOM[1], NX); py = np.linspace(DOM[3], DOM[2], NY); PX, PY = np.meshgrid(px, py); X = PX/K+456; Y = 570-PY/K
uv = np.zeros((NY, NX, 2))
for i in range(n): uv += U((X-A[i, 0])**2+(Y-A[i, 1])**2)[..., None]*C[i]
uv += C[n]+X[..., None]*C[n+1]+Y[..., None]*C[n+2]
u, v = uv[..., 0].astype(np.float32), uv[..., 1].astype(np.float32); inside = (u > 24) & (u < S-24) & (v > 13) & (v < H0-5) & (X > -110) & (X < 990) & (Y > -30)
g = lambda a, m=cv2.INTER_LINEAR: cv2.remap(a, u, v, m, borderMode=cv2.BORDER_REPLICATE)
hx = (px[1]-px[0])/K; a_, b_ = np.gradient(u, axis=1)/hx, np.gradient(u, axis=0)/hx; c_, d_ = np.gradient(v, axis=1)/hx, np.gradient(v, axis=0)/hx; det = a_*d_-b_*c_
print("jacobian det min/max inside", det[inside].min(), det[inside].max())
t = .5*np.arctan2(g(s2.astype(np.float32)), g(c2.astype(np.float32))); dx, dy = np.cos(t), np.sin(t); ex, ey = (d_*dx-b_*dy), (-c_*dx+a_*dy)           # picture direction, y down
known = inside & (g(mask) < 40)
# --- prior: jets + clockwise vortices (y down): used for sign, and for everything outside the painting
def vort(cx, cy, r, s, inw=.18):
    qx, qy = X-cx, Y-cy; d = np.hypot(qx, qy)+1e-3; w = s*(d/r)*np.exp(1-(d/r)) ; return (-qy/d-inw*qx/d)*w, (qx/d-inw*qy/d)*w     # clockwise on screen, slightly inward
wx, wy = 1.0+0*X, .22*np.sin(X/210+Y/260)+.10*np.sin(X/90-Y/140)
for q in ((SWIRL1[1][0], SWIRL1[1][1], 130, 3.2), (SWIRL2[1][0], SWIRL2[1][1], 85, 2.6), (MOON[1][0], MOON[1][1], 120, 2.6), (-420, 210, 190, 3.), (1420, 330, 200, 3.), (420, -430, 170, 3.), (-250, -330, 130, 2.6), (1130, -280, 150, 2.6)):
    a, b = vort(*q); wx = wx+a; wy = wy+b
nrm = np.hypot(wx, wy)+1e-6; wx, wy = wx/nrm, wy/nrm
# --- orientation: diffuse the known double angle into the unknown, pulled to the prior far away
n2 = ex*ex+ey*ey+1e-12; q1, q2 = (ex*ex-ey*ey)/n2, 2*ex*ey/n2; w1, w2 = wx*wx-wy*wy, 2*wx*wy; k = known.astype(np.float32)
dist = cv2.distanceTransform((~known).astype(np.uint8), cv2.DIST_L2, 5)
f1, f2 = np.where(known, q1, w1).astype(np.float32), np.where(known, q2, w2).astype(np.float32)
def smooth(f, tgt, lam):                                 # multigrid-ish: big blurs first, then small
    for sg in (60, 40, 25, 15, 9, 5, 3, 3, 2, 2):
        b = cv2.GaussianBlur(f, (0, 0), sg); f = np.where(known, tgt, b*(1-lam)+tgt*lam).astype(np.float32)
    return f
lam = np.clip((dist-60)/140, 0, 1).astype(np.float32); cm = np.zeros((H0, S), np.uint8); cv2.fillPoly(cm, [np.array(cyp, np.int32)], 255); lm = np.zeros((H0, S), np.uint8); cv2.fillPoly(lm, [np.array(low, np.int32)], 255); lam = np.maximum(lam, np.maximum(cv2.GaussianBlur(g(cm), (0, 0), 6)/255.*.45, cv2.GaussianBlur(g(lm), (0, 0), 8)/255.*.6)*(~known)).astype(np.float32); f1, f2 = smooth(f1, f1.copy(), lam), smooth(f2, f2.copy(), lam); f1, f2 = cv2.GaussianBlur(f1, (0, 0), 1.6), cv2.GaussianBlur(f2, (0, 0), 1.6)
t = .5*np.arctan2(f2, f1); ox, oy = np.cos(t), np.sin(t)
# --- sign: prior first, then let the neighbours vote
sx, sy = wx.copy(), wy.copy()
for sg in (24, 16, 10, 6, 4, 3):
    s = np.sign(ox*sx+oy*sy); s[s == 0] = 1; vx, vy = ox*s, oy*s; sx, sy = cv2.GaussianBlur(vx, (0, 0), sg), cv2.GaussianBlur(vy, (0, 0), sg)
s = np.sign(ox*sx+oy*sy); vx, vy = ox*s, oy*s; vx, vy = cv2.GaussianBlur(vx, (0, 0), 1.5), cv2.GaussianBlur(vy, (0, 0), 1.5)
print("speed after smoothing: share under .5:", (np.hypot(vx, vy) < .5).mean())
# --- colour of the sky, stars, moon and cypress removed, blurred along nothing: only the big areas of colour
col = g(im); kn = cv2.erode(known.astype(np.uint8), np.ones((9, 9))).astype(np.float32)
num, den = np.zeros_like(col), np.zeros_like(kn)
for sg, w in ((6, 1.), (14, .05), (40, .002), (120, 1e-4)): num = num+w*cv2.GaussianBlur(col*kn[..., None], (0, 0), sg); den += w*cv2.GaussianBlur(kn, (0, 0), sg)
col = num/np.maximum(den, 1e-9)[..., None]; far = np.clip((dist-140)/200, 0, 1)[..., None]*(~inside)[..., None]
np.savez_compressed(W+r"\flow.npz", vx=vx.astype(np.float32), vy=(-vy).astype(np.float32), col=col[..., ::-1].astype(np.float32), known=known, inside=inside, far=far[..., 0].astype(np.float32), dom=np.array(DOM))   # vy up, rgb
# --- picture to check: LIC with the colour, arrows, frame border
rng = np.random.default_rng(1); no = rng.random((NY, NX)).astype(np.float32); acc = no.copy(); XX, YY = np.meshgrid(np.arange(NX, dtype=np.float32), np.arange(NY, dtype=np.float32)); vx, vy = vx.astype(np.float32), vy.astype(np.float32)
for sg in (1, -1):
    a, b = XX.copy(), YY.copy()
    for i in range(25): ux, uy = cv2.remap(vx, a, b, 1, borderMode=1), cv2.remap(vy, a, b, 1, borderMode=1); q = np.hypot(ux, uy)+1e-3; a += sg*ux/q; b += sg*uy/q; acc += cv2.remap(no, a, b, 1, borderMode=4)
L = np.clip((acc/51-.5)*4+.5, 0, 1); o = np.clip(col*(.35+1.2*L[..., None]), 0, 1); o = (o*255).astype(np.uint8).copy()
for j in range(20, NY, 42):
    for i in range(20, NX, 42): cv2.arrowedLine(o, (i, j), (int(i+vx[j, i]*22), int(j+vy[j, i]*22)), (60, 200, 255), 1, cv2.LINE_AA, tipLength=.4)
f = lambda x, y: (int((x-DOM[0])/(DOM[1]-DOM[0])*NX), int((DOM[3]-y)/(DOM[3]-DOM[2])*NY)); cv2.rectangle(o, f(-.6, .75), f(.6, -.75), (255, 255, 255), 2); cv2.imwrite(W+r"\flow.jpg", o)
