"""LILIES: every time, place and the camera. World coordinates: +z is up in the DREAM (B, the reflection). The real garden (A) hangs upside down below z=0:
A(x,y,z) -> world(-x,y,-z), a real rotation by 180 degrees about the y axis. Roll 180 = upright in A, 0 = upright in B."""
import math, numpy as np
X_IN, X_OUT = 931, 1201
F_SURF = 938                          # we break the surface
F_MATCH = 957                         # THE MATCH
F_RAIN = 966                          # drops leave the pond and fall upwards
F_PEEK = 973                          # the ring that uncovers the other world in the reflection
F_SPLIT = 1000                        # picture cut in two by the edge of the water
F_UP = 1023                           # upright in the dream
F_OPEN, F_OPEN1 = 1026, 1072          # the bud opens
F_TOUCH = 1075                        # its lowest petals slap onto the water
F_LIFT = 1114                         # all lilies leave the water
F_GATE = 1171
FL = np.array([0., 60., 0.])          # the giant flower
LP, RC = 34., 13.6                     # petal length, radius of its heart
RF = LP+RC                            # open radius
RL = 250.                             # radius of the lake
sm = lambda x, a, b: (lambda t: t*t*(3-2*t))(min(1., max(0., (x-a)/(b-a))))
# rings of hours, from the first (outermost) to the last: start frame, radius where it comes to rest
HOURS = ["dawn", "noon", "sunset", "moon", "autumn", "snow"]
RING = [(F_TOUCH+1, 236.), (F_TOUCH+5, 176.), (F_TOUCH+9, 146.), (F_TOUCH+13, 118.), (F_TOUCH+17, 92.), (F_TOUCH+21, 67.)]
TAU_R = 13.
def ring_r(k, f):
    f0, R = RING[k]; t = f-f0
    return 0. if t <= 0 else RF*.82+(R-RF*.82)*(1-math.exp(-t/TAU_R))+.10*t
def lift_h(f, dl, Hm):
    """height of a rising lily (numpy): slow start, terrible acceleration, then it hangs in its tier"""
    t = np.maximum((f-F_LIFT-dl)/12., 0); x = t*t*(t*.30+1)*16.; return Hm*(1-np.exp(-x/Hm))
OPENK = [(T_, k) for T_, k in ((1026, 0.), (1034, .10), (1042, .27), (1050, .39), (1059, .455), (1067, .50), (1071, .565), (1075, .68), (1086, .89), (1097, 1.), (1098, 1.))]
def open_k(f):
    """the giant flower: opens, holds its breath half open, crashes onto the lake at 1075, then the inner petals follow"""
    return 0. if f <= 1026 else 1. if f >= 1097 else min(1., max(0., float(cr(OPENK, f)[0][0])))
A = lambda x, y, z: (-x, y, -z)
def _dir(p, pitch, yaw=0., d=10.): p, y = math.radians(pitch), math.radians(yaw); return (d*math.sin(y)*math.cos(p), d*math.cos(y)*math.cos(p), d*math.sin(p))
def ka(f, loc, pitch, lens, yaw=0., roll=180.): d = _dir(0, pitch, yaw); return (f, A(*loc), A(*[a+b for a, b in zip(loc, d)]), lens, roll)
P0 = np.array([0, -9.45, -1.42]); PITCH0 = 38.; D0 = np.array(_dir(0, PITCH0, d=1.))
at = lambda s: tuple(P0+D0*s)
HEART = np.array([FL[0], FL[1], 5.2]); GATE_DIR = np.array([0, .30, -.954]); GATE_SIZE = 7.
KEYS = [ka(901, at(-6.6), PITCH0, 24), ka(911, at(-4.7), PITCH0, 24), ka(921, at(-2.45), PITCH0, 24), ka(931, at(0), PITCH0, 24), ka(936, at(1.40), PITCH0-1, 24), ka(940, (0, -7.55, .42), 30, 24), ka(945, (0, -6.95, 1.28), 14, 24), ka(951, (.05, -6.45, 1.74), -3.5, 26.6),
        ka(957, (0, -6.25, 1.70), -6.3, 28), ka(964, (-.10, -6.12, 1.50), -7.0, 27.6), ka(973, (-.12, -5.98, 1.02), -9.0, 25), ka(983, (-.05, -5.86, .50), -8.0, 20.5, 0, 179), ka(990, (0, -5.76, .20), -4, 17.4, 0, 150), ka(996, (0, -5.66, .045), -1, 16.2, 0, 101), ka(1000, (0, -5.55, .010), 0, 16, 0, 90),
        (1006, (0, -5.1, .014), (0, 5, .014), 16, 90), (1011, (0, -4.45, .060), (0, 6, .2), 16.2, 86), (1017, (0, -1.7, .62), (0, 10, 2.6), 17.6, 38), (1023, (-.05, 3.0, 1.7), (0, 24, 8), 20.6, 3), (1029, (-2.6, 7.2, 4.0), (0, 58, 17), 23.4, 0),
        (1038, (-12, 6.5, 8.5), (-.5, 60, 21), 24, 0), (1052, (-32, 11, 14.5), (-1, 60, 17), 24, 0), (1064, (-50, 19, 25), (-3, 60, 9), 24, 0), (1075, (-59, 12, 46), (-9, 54, 2), 24, 0), (1086, (-72, -14, 72), (-3, 56, 1), 24, 0), (1099, (-50, -58, 82), (0, 53, 3), 24, 0),
        (1112, (0, -73, 67), (0, 53, 8), 24, 0), (1124, (40, -44, 51), (1, 55, 14), 24, 0), (1137, (54, 0, 48), (1, 58, 20), 24, 0), (1149, (32, 25.5, 49), (21.43, 37.08, 36.58), 24, 0), (1160, (7, 47, 39), (5.11, 50.56, 29.85), 24, 0), (F_GATE, (0, 53., 27.46), (0, 56., 17.92), 24, 0), (F_GATE+6, (0, 54.75, 21.9), (0, 57.75, 12.36), 24, 0)]
def camera(gate):
    base = gate.path(KEYS); c = tuple(HEART); d = tuple(GATE_DIR)
    def pose(f):
        if f <= F_GATE-3: p = base(f)
        else:
            q = (*gate.approach(f, X_OUT, c, GATE_SIZE, d, (0, 1, 0)), 24.)
            if f < F_GATE:
                k = gate.approach(F_GATE, X_OUT, c, GATE_SIZE, d, (0, 1, 0)); k1 = gate.approach(F_GATE+1, X_OUT, c, GATE_SIZE, d, (0, 1, 0)); v = k1[0]-k[0]; q = (k[0]+v*(f-F_GATE), k[1], 24.)
            p = gate.mix(base(f), q, (f-(F_GATE-3))/3)
        return p
    return pose
def cr(K, f):
    """smooth path through rows (frame, a, b, c ...): value and speed per frame"""
    K = np.asarray(K, float); t, X = K[:, 0], K[:, 1:]; M = np.gradient(X, t, axis=0); f = min(max(f, t[0]), t[-1]); i = min(max(int(np.searchsorted(t, f, "right"))-1, 0), len(t)-2); h = t[i+1]-t[i]; s = (f-t[i])/h
    v = (2*s**3-3*s*s+1)*X[i]+(s**3-2*s*s+s)*h*M[i]+(-2*s**3+3*s*s)*X[i+1]+(s**3-s*s)*h*M[i+1]; d = ((6*s*s-6*s)*X[i]+(3*s*s-4*s+1)*h*M[i]+(-6*s*s+6*s)*X[i+1]+(3*s*s-2*s)*h*M[i+1])/h; return v, d
