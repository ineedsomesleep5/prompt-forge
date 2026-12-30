"""CAM: bakes core/cams/FILM.json from a few readable keys.  venv/Scripts/python.exe work/CAM/bake.py
Every key: film frame, camera offset from the arrow POINT (m; +x ahead, +y arrow's left = picture left when we look ahead), aim point (offset from the point, or ('W',x,y,z) world),
roll deg (+ = horizon leans right side down), lens mm, fstop, focus point (offset from the point or ('W',...)).  Between keys: pchip, then a variable gaussian (no kinks), then a trace of handheld."""
import sys, os, json, math
sys.path.insert(0, "core"); sys.path.insert(0, os.environ.get("PATHDIR", "core"))
import numpy as np
from scipy.interpolate import PchipInterpolator as PI
import path
N = 866
F = np.arange(N, dtype=float)
W = 'W'
EYE_A = (W, 79.888, 0., 1.60); EYE_B = (W, .10, .055, 1.62)
#  f     offset of camera          aim                    roll lens  fst  focus at
def D(off, yaw, pitch=0., d=.8): a = math.radians(yaw); return (off[0] + d * math.cos(a), off[1] + d * math.sin(a), off[2] + d * math.tan(math.radians(pitch)))       # aim given as a heading (0 = +X, 90 = +Y)
K = [
 (-10, (.084,-.103,-.002), D((.084,-.103,-.002), 154.1, 4.6),   0,  36, 28, (-.030, 0, 0)),          # frame 1 = ARCHER's "K2", approved by DIRECTOR: whole blade inside, stave beside the mask
 (1,   (.083,-.102,-.002), D((.083,-.102,-.002), 154.1, 4.6),   0,  36, 28, (-.030, 0, 0)),
 (22,  (.079,-.097, .000), D((.079,-.097, .000), 154.1, 4.4), -.2,  36, 28, (-.030, 0, 0)),
 (38,  (.070,-.093, .003), D((.070,-.093, .003), 153.3, 4.2), -.5,  36, 28, (-.032, 0, 0)),
 (58,  (-.06,-.195, .022), D((-.06,-.195,.022), 152.5, 4.),   -1.,  36, 14, (-.16, 0, 0)),
 (76,  (-.24,-.310, .040), (-.84, .050, .060),            -1.,  35,  8, (-.86, .03, .10)),
 (88,  (-.24,-.400, .042), (-.72, .020, .040),            -.5,  30,  8, (-.86, .03, .08)),
 (99,  (-.20,-.480, .045), (-.48, .000, .010),              0,  25,  8, (-.70, 0, 0)),
 (110, (-.37,-.500, .048), (-.455, .000, .000),            1.5,  24, 7.1, (-.40, 0, 0)),
 (122, (-.62,-.420, .064), (-.30, .000, .000),            3.0,  24, 7.1, (-.30, 0, 0)),
 (135, (-.86,-.300, .086), ( .20, .000, .000),              4,  23, 7.1, (-.40, 0, 0)),
 (150, (-1.00,-.230, .100), (1.6, .000,-.020),              2,  23, 7.1, (-.40, 0, 0)),
 (164, (-1.02,-.165, .100), (3.0, .000,-.030),              0,  23, 8, (-.40, 0, 0)),
 (180, (-.90,-.150, .110), (3.6, .000,-.030),             -2,  23, 9, (-.20, 0, 0)),
 (192, (-.80,-.150, .120), (3.4, .000,-.100),              -5,  23, 9, (-.10, 0, 0)),          # tips over into the swoop
 (201, (-.74,-.150, .085), (3.2, .000,-.060),              -8,  23, 9, (.00, 0, 0)),
 (210, (-.70,-.145, .062), (3.0, .000, .030),              -2,  23, 9, (.05, 0, 0)),          # between two shoulders, under a brim
 (222, (-.66,-.130, .074), (3.0, .000,-.030),               2,  23, 9, (.10, 0, 0)),          # down between the men
 (240, (-.60,-.050, .068), (3.0, .000,-.030),               0,  23, 9, (.20, 0, 0)),
 (258, (-.54, .050, .095), (3.0, .000,-.060),               3,  23, 9, (.20, 0, 0)),          # up again, over the lowered spear
 (274, (-.48, .115, .120), (3.0, .000,-.170),               5,  23, 9, (.30, 0, 0)),
 (292, (-.50, .140, .135), (3.0, .000,-.330),               5,  22.5, 9, (.40, 0, 0)),        # the whole battlefield opens
 (308, (-.50, .150, .105), (3.0, .000,-.380),               6,  22.5, 9, (.40, 0, 0)),
 (332, (-.49, .135, .070), (3.0, .000,-.080),               4,  23, 9, (.50, 0, 0)),
 (344, (-.48, .110, .068), (2.6, .000, .040),               1,  23, 8.5, (.40, 0, 0)),
 (356, (-.47, .085, .060), (2.2, .000, .080),              -4,  24, 8, (.30, 0, 0)),
 (374, (-.42, .045, .105), (1.0, .000,-.020),              -2,  27, 8, (.04, 0, 0)),
 (392, (-.47, .020, .098), (1.0, .000,-.050),               0,  27, 8, (.04, 0, 0)),
 (410, (-.50,-.075, .092), (1.8, .000,-.050),               4,  24, 8, (.10, 0, 0)),
 (432, (-.56,-.150, .070), (3.0, .000, .060),              3,  23, 8, (.30, 0, 0)),
 (452, (-.86,-.250, .060), (1.8, .000, .270),             -1,  24, 9, (.60, 0, 0)),
 (467, (-.80,-.220, .045), (1.0, .000, .120),             -3,  25, 9, (.20, 0, 0)),
 (481, (-.46,-.115, .042), (.80, .000, .010),             -1,  27, 7.1, (.0, 0, 0)),
 (491, (-.41,-.090, .050), (.90, .000, .010),              1,  26, 7.1, (.0, 0, 0)),
 (502, (-.47,-.150, .062), (1.2, .000, .010),              4,  24, 7.1, (-.05, 0, 0)),
 (516, (-.62,-.285, .066), D((-.62,-.285,.066), 11, -1),   3.5,  24, 6.3, (-.12, 0, 0)),
 (540, (-.52,-.315, .043), D((-.52,-.315,.043), 13.5, 0),     1,  25, 5.6, (-.05, 0, 0)),
 (562, (-.475,-.350, .033), D((-.475,-.35,.033), 17.5, 0),     -1,  27, 5.6, (.0, 0, 0)),
 (576, (-.44,-.392, .032), D((-.44,-.392,.032), 24, -1),    -1,  29, 5.6, (.0, 0, 0)),
 (587, (-.36,-.425, .032), D((-.36,-.425,.032), 37, -2), -1,  32, 6.3, (.0, 0, 0)),
 (597, (-.16,-.385, .030), D((-.16,-.385,.030), 64, -3),   -1,  36, 7.1, (.0, 0, 0)),
 (606, (-.02,-.325, .026), D((-.02,-.325,.026), 82, -3.5),  0,  38, 9, (.0, 0, 0)),
 (616, (-.045,-.285, .032), D((-.045,-.285,.032), 72, -5),  0,  35, 10, (.01, 0, 0)),
 (628, (-.14,-.165, .045), D((-.14,-.165,.045), 41, -8),    2,  28, 11, (.02, 0, 0)),
 (640, (-.170,-.038, .034), D((-.17,-.038,.034), 8, -4),   3,  23.5, 11, (.03, 0, 0)),
 (660, (-.172,-.032, .030), D((-.172,-.032,.030), 3, -3),  1,  23, 11, (.03, 0, 0)),
 (676, (-.25,-.070, .052), D((-.25,-.07,.052), 3, -3),     -1,  25, 9, (.03, 0, 0)),
 (690, (-.36,-.100, .060), (4.0, .000,-.040),              -2,  29, 8, (.1, 0, 0)),
 (704, (-.40,-.110, .055), (4.0, .000, .000),             -1,  32, 8, (.8, 0, 0)),
 (728, (-.36,-.110, .045), (2.2, .010, .010),              0,  36, 8, (2.4, 0, 0)),
 (744, (-.36,-.150, .040), (.80, .015, .008),              0,  38, 8, (.9, 0, 0)),
 (754, (-.40,-.200, .040), (.30, .015, .005),               0,  40, 6.3, (.10, 0, 0)),
 (768, (-.47,-.330, .030), (-.03, .020, .000),              1,  40, 8, (-.10, 0, 0)),
 (780, (-.33,-.330, .020), (-.02, .010, .000),              1,  50, 11, (.0, 0, 0)),
 (800, (-.118,-.185, .006), (.014, .000,-.0006),             0,  61, 16, (.026,-.004, 0)),
 (818, (-.102,-.168, .004), (.0215, .000,-.0014),            0,  73, 24, (.025,-.004, 0)),          # from here one steady push into the eye (1.7 % per frame) until the cut to black
 (832, (-.096,-.160, .0035), (.0245, .000,-.0014),          0,  88.5, 32, (.0245,-.004, 0)),
 (847, (-.088,-.150, .003), (.0275, .000,-.0012),          0, 104, 40, (.0240,-.004, 0)),            # 6.6 cm wide at the eye: the castle burns in it
 (880, (-.076,-.134, .003), (.0290, .000,-.0010),          0, 150, 60, (.0240,-.004, 0)),
]
SIG = [(1, 5), (40, 5), (85, 6), (100, 4), (125, 5), (170, 9), (194, 6), (226, 6), (246, 9), (330, 8), (352, 6), (385, 7), (460, 6), (520, 8), (570, 6), (590, 4), (640, 5), (680, 8), (700, 9), (760, 4), (780, 4), (800, 7), (880, 7)]      # smoothing (frames)
LAG = [(1, 0), (92, 0), (98, 3), (106, 6), (113, 6), (128, 3), (145, 1), (170, 0), (652, 0), (668, 4.5), (684, 4), (706, 1), (720, 0), (880, 0)]                                       # the camera follows the arrow late at release
HAND = [(1, .5), (90, .6), (110, 1.2), (170, 1.), (440, 1.), (500, 1.3), (560, .7), (600, .5), (660, .8), (750, .9), (785, .5), (816, .35), (847, .28), (880, .28)]
KICK = [(98, .35, 5), (396, .35, 6), (484, .5, 7), (602, .3, 5), (769, 1.15, 4)]                      # (frame, strength, decay) little shocks that go through the camera
SHUT = [(1, .42), (94, .40), (98, .17), (110, .17), (120, .30), (130, .36), (145, .42), (165, .46), (176, .44), (182, .30), (190, .30), (198, .34), (212, .30), (221, .17), (242, .17), (252, .34), (258, .17), (264, .17), (274, .38), (290, .40), (306, .38), (317, .18), (350, .17), (379, .17), (393, .17), (404, .34), (432, .46), (462, .42), (480, .34), (500, .42), (540, .46), (575, .42), (600, .20), (606, .17), (644, .17), (658, .32), (690, .48), (720, .48), (745, .36), (770, .30), (790, .36), (812, .34), (818, .22), (880, .20)]      # shutter in frames (.5 = 180 degrees): crisp in the close passes, soft in the glides
G = np.arange(-60, N + 60, dtype=float)                                                                           # padded frame axis
def curve(P): P = sorted(P); return PI([p[0] for p in P], [p[1] for p in P], extrapolate=False)(np.clip(G, P[0][0], P[-1][0]))
def gauss(v, sig):
    out = np.empty_like(v)
    for i in range(len(v)):
        s = sig[i]; r = int(3.2 * s) + 1; a, b = max(0, i - r), min(len(v), i + r + 1); w = np.exp(-.5 * ((np.arange(a, b) - i) / s) ** 2); out[i] = (w @ v[a:b]) / w.sum()
    return out
sig = curve(SIG)
TIP = np.array([path.tip(f) for f in np.clip(G, 1, 864)]); lag = curve(LAG)
sys.path.insert(0, "work/CAM/campath"); import path_cam                       # the camera rides the arrow's older, softer stop: the real arrow slams to a halt INSIDE the picture
TCAM = np.array([path_cam.tip(f) for f in np.clip(G, 1, 864)])
tl = np.stack([np.interp(G - lag, G, TCAM[:, k]) for k in range(3)], 1); REF = np.stack([gauss(tl[:, k], np.maximum(3., sig * .7)) for k in range(3)], 1)
def world(q, f): return np.array(q[1:]) if q[0] == W else np.array(q) + np.array([np.interp(f, G, REF[:, k]) for k in range(3)])
kf = [k[0] for k in K]
def track(get): return np.stack([gauss(curve([(k[0], get(k)[c]) for k in K]), sig) for c in range(len(get(K[0])))], 1)
off = track(lambda k: k[1]); aim = track(lambda k: tuple(world(k[2], k[0]) - world((0, 0, 0), k[0]))); foc = track(lambda k: tuple(world(k[6], k[0]) - world((0, 0, 0), k[0])))
rol = track(lambda k: (k[3],))[:, 0]; lens = np.exp(track(lambda k: (math.log(k[4]),))[:, 0]); fst = np.exp(track(lambda k: (math.log(k[5]),))[:, 0])
loc = REF + off; tgt = REF + aim
focp = TIP + foc                                                                                                   # focus rides the real point
rng = np.random.RandomState(7)
def noise(scale=1.):                                                                                              # smooth, never periodic: 5 sines .15-1.3 Hz
    v = np.zeros(len(G))
    for hz, a in ((.13, 1.), (.31, .7), (.57, .45), (.93, .25), (1.45, .12)): v += a * np.sin(2 * math.pi * (hz * rng.uniform(.85, 1.15) * G / 24 + rng.uniform()))
    return v / 1.6
hand = gauss(curve(HAND), np.full(len(G), 4.))
BUFF = [(1, 0), (97, 0), (104, 1.1), (130, .9), (170, .8), (188, 1.3), (206, 1.2), (240, .8), (300, .7), (330, 1.), (372, .9), (386, 1.3), (400, .9), (440, .8), (466, 1.2), (478, 2.6), (488, 2.2), (500, 1.2), (530, .7), (580, .5), (598, .15), (650, .15), (664, .6), (700, .7), (740, .45), (768, .1), (790, 0), (880, 0)]
def gust(seed):
    """air: a fast and a slower band, each swelling and dying in its own irregular gusts; no rhythm"""
    r = np.random.RandomState(seed); n = len(G); C = lambda s_: np.full(n, s_); a = gauss(r.normal(0, 1, n), C(.8)) - gauss(r.normal(0, 0, n), C(3.)); a = a - gauss(a, C(2.6)); b = gauss(r.normal(0, 1, n), C(2.)); b = b - gauss(b, C(7.))
    e = lambda: np.clip(1 + 1.1 * (lambda q: q / q.std())(gauss(r.normal(0, 1, n), C(6.))), .1, 3); q = a / a.std() * e() + .8 * b / b.std() * e(); return q / q.std()
def rhythm(v):
    """strongest repeat of the shake inside any 70 frame window of the flight"""
    m = 0
    for a in range(160, 640, 35): q = v[a:a + 70]; q = (q - q.mean()) / q.std(); c = np.correlate(q, q, 'full')[69:] / 70; m = max(m, max((c[k] for k in range(4, 45) if c[k] > c[k - 1] and c[k] > c[k + 1]), default=0))
    return m
BU = [min((gust(1000 * c + k) for k in range(24)), key=rhythm) for c in range(6)]; print("buffeting: strongest repeat", [round(float(rhythm(b)), 2) for b in BU])
buff = gauss(np.maximum(0, curve(BUFF)), np.full(len(G), 2.))
kick = np.zeros((len(G), 3))
for f, s, d in KICK:
    t = np.maximum(0, G - f)
    for c in range(3): kick[:, c] += s * np.where(G >= f, np.exp(-t / d) * np.sin(2 * math.pi * t / 24 * (5.2 + c * 1.3)) * (1 if c != 1 else -.7), 0)
shut = gauss(curve(SHUT), np.full(len(G), 2.))
dist = np.maximum(.12, np.linalg.norm(focp - loc, axis=1))
def q_from(d, roll):
    z = -d / np.linalg.norm(d); x = np.cross([0, 0, 1.], z); x /= np.linalg.norm(x); y = np.cross(z, x); c, s = math.cos(roll), math.sin(roll); x, y = c * x + s * y, -s * x + c * y
    m = np.stack([x, y, z], 1); w = math.sqrt(max(0, 1 + m[0, 0] + m[1, 1] + m[2, 2])) / 2
    if w > .15: return np.array([w, (m[2, 1] - m[1, 2]) / (4 * w), (m[0, 2] - m[2, 0]) / (4 * w), (m[1, 0] - m[0, 1]) / (4 * w)])
    i = int(np.argmax(np.diag(m))); j, k = (i + 1) % 3, (i + 2) % 3; s = math.sqrt(max(1e-12, 1 + m[i, i] - m[j, j] - m[k, k])) * 2; q = np.empty(4); q[i + 1] = s / 4; q[0] = (m[k, j] - m[j, k]) / s; q[j + 1] = (m[j, i] + m[i, j]) / s; q[k + 1] = (m[k, i] + m[i, k]) / s; return q
nz = [noise() for _ in range(6)]
P = loc + np.stack(nz[:3], 1) * (hand * .0045 * dist)[:, None] + kick * (.004 * dist)[:, None] + np.stack(BU[:3], 1) * (buff * .0011 * np.minimum(dist, .8))[:, None]
ang = np.radians(.16) * (26 / lens) * hand
A = [nz[3 + c] * ang + BU[3 + c] * buff * np.radians(.075) * (26 / lens) + kick[:, c] * np.radians(.22) * (30 / lens) for c in range(3)]
E = []; prev = None
for n in range(N):
    i = n + 60; d = tgt[i] - P[i]; d /= np.linalg.norm(d); r = np.cross(d, [0, 0, 1.]); r /= np.linalg.norm(r); u = np.cross(r, d)
    d = d + r * A[0][i] + u * A[1][i]; q = q_from(d, math.radians(rol[i]) + A[2][i] * .8)
    if prev is not None and q @ prev < 0: q = -q
    prev = q; fd = float((focp[i] - P[i]) @ (d / np.linalg.norm(d)))
    E.append({"n": n, "loc": [round(float(v), 6) for v in P[i]], "quat": [round(float(v), 7) for v in q], "lens": round(float(lens[i]), 4), "fstop": round(float(fst[i]), 3), "focus": round(max(.03, fd), 5), "shutter": round(float(shut[i]), 3),
              "t": round(path.tw(max(1, n)), 7), "dt": round(path.rate(min(864, max(1, n))) / 24, 8)})
out = {"shot": "FILM", "frames": 864, "sensor": 36, "shutter": .5, "f": E}
if __name__ == "__main__":
    os.makedirs("core/cams", exist_ok=True); OUT = os.environ.get("CAM_OUT", "core/cams/FILM.json"); tmp = OUT + ".tmp"; json.dump(out, open(tmp, "w")); os.replace(tmp, OUT)
    L = np.array([e["loc"] for e in E]); Q = np.array([e["quat"] for e in E]); v = np.linalg.norm(np.diff(L, axis=0), axis=1) * 24
    dq = 2 * np.degrees(np.arccos(np.clip(np.abs((Q[1:] * Q[:-1]).sum(1)), 0, 1))); jerk = np.abs(np.diff(dq)); T = TIP[60:60 + N]
    print("max turn %.2f deg/frame at f%d,  max change of turn %.3f at f%d" % (dq.max(), dq.argmax(), jerk.max(), jerk.argmax()))
    for f in (1, 40, 70, 97, 105, 112, 120, 130, 140, 168, 200, 240, 280, 312, 340, 370, 385, 397, 432, 465, 478, 490, 520, 552, 580, 602, 622, 645, 672, 720, 750, 768, 776, 800, 817, 846):
        d = 2 * np.array([0, 0, 0.]); w, x, y, z = Q[f]; d = -np.array([2 * (x * z + w * y), 2 * (y * z - w * x), 1 - 2 * (x * x + y * y)])
        print(f"f{f:3d} cam-tip {np.round(L[f] - T[f], 3)} dist {np.linalg.norm(L[f]-T[f]):.2f} yaw {math.degrees(math.atan2(d[1], d[0])):6.1f} pitch {math.degrees(math.asin(d[2])):5.1f} lens {E[f]['lens']:.0f} f/{E[f]['fstop']:.1f} focus {E[f]['focus']:.3f} v {v[f]:.2f} m/s turn {dq[f]:.2f}")
