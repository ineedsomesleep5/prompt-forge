"""ADAM: every time and the whole camera in one place (plain numpy, no Blender)"""
import numpy as np, math
X_IN, X_OUT = 1201, 1501
F_MATCH = 1221                      # THE MATCH (hangs 1216-1226)
F_FING0, F_FING1 = 1268, 1318       # race over the back of the hand and along the finger
F_DRAIN0, F_DRAIN1 = 1322, 1366     # colour runs out of the world, from the horizon into the gap
F_TOUCH = 1389                      # THE TOUCH
F_RING0, F_RING1 = 1428, 1478       # the ring runs over the clouds and paints the world
APEX = 1447
G = np.array([1., -1., 6.5])        # the point where they touch
SEA = -330.                         # top of the sea of clouds
PANE = np.array([0., 80., -1150.]); PANE_W = 345.
ss = lambda x, a, b: (lambda t: t*t*(3-2*t))(min(1., max(0., (x-a)/(b-a))))
lerp = lambda a, b, t: a+(b-a)*t
S6 = lambda x, a, b: (lambda t: t*t*t*(t*(t*6-15)+10))(min(1., max(0., (x-a)/(b-a))))
def closing(f):
    """0 = pose of the painting, 1 = the fingertips touch. Slow, heavy, held one breath before the end"""
    if f >= F_TOUCH: return 1.
    k = .82*S6(f, 1300, 1366)+.12*ss(f, 1358, 1374); return k+.06*min(1., max(0., (f-1385)/4.))**2 if f > 1385 else k
Y = (0, 0, 1); N = (0, 1, 0)
CAM = [  # frame, position, look at, up, lens
    (1165, (30, -2420, -70), (30, 0, -18), Y, 24), (1185, (30, -1890, -58), (30, 0, -20), Y, 24), (1201, (28, -1420, -46), (28, 0, -22), Y, 24), (1210, (20, -975, -30), (14, 0, -20), Y, 26.5),
    (1217, (11, -708, -17), (10, 0, -15), Y, 39), (F_MATCH, (10, -680, -15), (10, 0, -15), Y, 40.8), (1225, (7, -658, -12), (8, 0, -13), Y, 41),
    # the lens dives towards the sea of clouds and passes under the giant hands, all fingers hanging over us like cliffs, then rises along the index finger into the gap (from behind and from above the left hand looked like an animal)
    (1232, (-16, -520, -52), (-6, 0, -6), Y, 37), (1241, (-58, -362, -112), (-6, 0, 0), Y, 28.5), (1250, (-82, -254, -118), (-6, 0, 2), Y, 23.8), (1259, (-56, -206, -92), (-2, 0, 3), Y, 22),
    (1267, (-18, -184, -60), (0, 0, 4), Y, 21.6), (1275, (12, -164, -24), (0, 0, 5), Y, 21.6), (1287, (32, -132, 14), (-3, 0, 6.5), Y, 22), (1300, (38, -102, 28), (-5, 0, 6.5), Y, 22), (1310, (38, -86, 34), (-4, 0, 7), Y, 22), (1318, (32, -77, 42), (-2, 0, 7), Y, 22),
    (1328, (23, -67, 50), (0, -1, 7), Y, 22), (1340, (16, -50, 51), (1, -1, 6.5), Y, 23), (1356, (13, -37, 39.5), (1, -1, 6.5), Y, 24), (1370, (9, -26, 29.5), (1, -1, 6.5), Y, 25), (1381, (6.6, -18.8, 23.), (1, -1, 6.5), Y, 26), (1389, (6., -17., 21.4), (1, -1, 6.5), Y, 26),
    (1392, (12, -44, 44), (1, -1, 7), Y, 24), (1396, (7, -160, 58), (1, 0, 8), Y, 24), (1403, (-42, -254, 30), (1, 0, 8), Y, 24), (1411, (10, -270, 4), (1, 0, 10), Y, 24), (1419, (46, -214, 14), (1, 14, 17), Y, 24), (1427, (14, -106, 40), (0, 118, 34), Y, 24),
    (1432, (-2, -20, 86), (0, 190, 30), Y, 24), (1437, (0, 50, 270), (0, 160, 0), N, 24), (1442, (0, 78, 650), (0, 92, 0), N, 24), (APEX, (0, 80, 880), (0, 80, 0), N, 24)]
def fall(f):
    """height above the pane from the apex to the crossing; the last 30 frames are the gate's own approach"""
    S = PANE_W; dist = lambda f: S*(.18+(1/(2*.6*.25)-.18)*(max(0, 1501-f)/30)**1.35); f1 = 1471; h1 = dist(f1); v1 = dist(f1+1)-h1; h0 = CAM[-1][1][2]-PANE[2]; f0 = APEX; v0 = 5.
    if f >= f1: return dist(f)
    fm, hm, vm_ = 1455, 1790., -48.                                                # by 1455 the golden frame has to be big enough to read
    if f < fm: f1, h1, v1 = fm, hm, vm_
    else: f0, h0, v0 = fm, hm, vm_
    u = (f-f0)/(f1-f0); H = f1-f0; return (2*u**3-3*u*u+1)*h0+(u**3-2*u*u+u)*H*v0+(3*u*u-2*u**3)*h1+(u**3-u*u)*H*v1
def shake(f):
    t = f-F_TOUCH
    if t < 0: return np.zeros(3)
    return 2.6*math.exp(-t/7.)*np.array([math.sin(t*2.1), 0, math.cos(t*2.7)])*min(1., t/2)
_K = [(float(k[0]), np.array([*k[1], *(np.subtract(k[2], k[1])/np.linalg.norm(np.subtract(k[2], k[1]))), *k[3], k[4]], float)) for k in CAM]
_S = []
for _i in range(len(_K)):
    if _i in (0, len(_K)-1): a, b = _K[max(0, _i-1)], _K[min(len(_K)-1, _i+1)]; _S.append((b[1]-a[1])/(b[0]-a[0]))
    else: a, c, b = _K[_i-1:_i+2]; h0, h1 = c[0]-a[0], b[0]-c[0]; _S.append(((c[1]-a[1])/h0*h1+(b[1]-c[1])/h1*h0)/(h0+h1))
_S[-1][:3] = (0, 0, 5.); _S[-1][3:] = 0
_i = [k[0] for k in CAM].index(1389); _S[_i][:] = 0
def cam(f):
    """-> position, direction, up, lens"""
    f = float(f)
    if f >= APEX: p = np.array([PANE[0], PANE[1], PANE[2]+fall(f)]); return p, np.array([0, 0, -1.]), np.array([0, 1., 0]), 24.
    i = max([k for k in range(len(_K)-1) if _K[k][0] <= f] or [0]); h = _K[i+1][0]-_K[i][0]; u = (f-_K[i][0])/h; p, q, s, t = _K[i][1], _K[i+1][1], _S[i], _S[i+1]
    if f <= _K[0][0]: v = _K[0][1]+_S[0]*(f-_K[0][0])
    else: v = (2*u**3-3*u*u+1)*p+(u**3-2*u*u+u)*h*s+(3*u*u-2*u**3)*q+(u**3-u*u)*h*t
    d = v[3:6]/np.linalg.norm(v[3:6]); return v[:3]+shake(f), d, v[6:9]/np.linalg.norm(v[6:9]), v[9]
def burst(f):
    """radius of the front of the burst: a blow, then time almost stands still, then it runs on"""
    K = ((1389, 1.), (1390, 14.), (1392, 48.), (1396, 98.), (1402, 130.), (1412, 146.), (1424, 158.), (1432, 178.), (1437, 215.), (1441, 300.), (1445, 470.), (1449, 740.), (1453, 1100.), (1458, 1700.), (1500, 6000.)); return float(np.interp(f, *zip(*K)))
TW_PIV = (.8, 12.7); TW_X = (150., 430.)                                        # God turns his hand (about a line through the finger tip, dying out along the forearm) until the nail looks at us
def twist(f): return math.radians(58)*S6(f, 1244, 1336)
def tw_w(x): return 1-S6(x, *TW_X)
RING = ((1389, 0.), (1396, 60.), (1410, 100.), (F_RING0, 150.), (1434, 215.), (1438, 310.), (1442, 480.), (1446, 710.), (1450, 1010.), (1454, 1450.), (1460, 2500.), (1470, 5200.), (F_RING1, 9000.))
def flat(f):
    """the burst tears loose from the middle and flattens into the ring"""
    return 1-.72*ss(f, 1434, 1447)
def cut(f):
    """share of the burst radius that is empty in the middle"""
    return float(np.interp(f, (1430, 1435, 1440, 1445, 1450), (0., .10, .42, .72, .95)))
def move(f):
    """offset of both hands: (adam, god). At 0 they stand as in the painting (Adam 12 units deeper, so that the tips meet)"""
    k = closing(f); t = f-F_TOUCH; q = 0 if t < 0 else 1.6*math.exp(-t/9.)*math.sin(t*1.9)*min(1, t/2)
    return np.array([0, 12., 0])+k*np.array([4.1, -1.4, 6.0])+[-q, 0, q*.6], k*np.array([-3.6, -1.8, -6.2])+[q, 0, -q*.5]
if __name__ == "__main__":
    import sys; from scipy.spatial import cKDTree
    T = {w: cKDTree(np.load(rf"D:\Blender Videos\museum\worlds\adam\data\{w}_W3.npz")["co"]+([0, 12, 0] if w == "adam" else 0)) for w in ("adam", "god")}; last = None
    for f in range(1171, 1502, 1):
        p, d, u, l = cam(f); a, g = (T[w].query(p)[0] for w in T); v = np.linalg.norm(p-last) if last is not None else 0; last = p
        if f % 6 == 0 or min(a, g) < 9: print(f, p.round(0), "v %.0f" % v, "lens %.0f" % l, "| to adam %.0f god %.0f" % (a, g), "<<< CLOSE" if min(a, g) < 6 else "")
