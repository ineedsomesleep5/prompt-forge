"""ONE ARROW: the flight and the two clocks. Owner: CAM (DIRECTOR wrote v0). Pure python, works inside and outside Blender.
import path
path.tip(f) -> (x,y,z) of the arrow POINT, metres      path.axis(f) -> unit vector the arrow flies along      path.spin(f) -> radians round its axis
path.ta(f)  -> ARROW clock: real seconds since the string was let go (arrow physics: string, flex, tearing cloth, splinters). 0 before release
path.tw(f)  -> WORLD clock: real seconds (people, snow, embers, flames, smoke). Runs far slower than real life during the flight = things hang in the air
path.rate(f)-> world seconds per film second (1 = real time)      path.EV -> event frames      path.BEATS -> {name: (first, last)}      path.N = 864
Frames are global film frames 1..864, may be fractional."""
import math
N = 864; FPS = 24
BEATS = {"B1": (1, 96), "B2": (97, 168), "B3": (169, 312), "B4": (313, 432), "B5": (433, 552), "B6": (553, 672), "B7": (673, 816), "B8": (817, 846)}      # 847-864 = black
EV = {"release": 97, "nock_leaves_string": 112.5, "swords": 385, "banner_touch": 470, "banner_through": 494, "points_meet": 602, "hand_shut": 768, "arrow_stopped": 772, "real_time": 817, "blink": 834, "black": 847}
X = [(1, .93), (80, .855), (97, .85), (103, 1.02), (112, 1.55), (130, 3.0), (168, 6.4), (200, 10.2), (225, 13.05), (250, 16.1), (284, 20.9), (300, 22.75), (314, 24.55), (335, 29.5), (355, 34.2), (372, 36.9), (385, 37.95), (396, 38.7), (410, 40.9), (432, 45.1),
     (446, 48.1), (458, 50.15), (470, 51.75), (482, 52.45), (495, 53.4), (512, 55.9), (532, 58.8), (552, 60.9), (580, 63.05), (602, 64.0), (612, 64.06), (625, 64.15), (645, 64.36), (658, 64.55), (666, 64.80), (673, 65.40), (686, 68.1), (706, 73.0), (725, 76.7), (745, 78.95), (758, 79.55), (766, 79.770), (769, 79.833), (770.5, 79.854), (772, 79.86), (864, 79.86)]
Z = [(-1, 1.50), (.85, 1.50), (3, 1.56), (6, 1.86), (7.7, 2.02), (8.5, 1.99), (9.6, 1.76), (10.7, 1.485), (11.45, 1.43), (12.6, 1.575), (13.3, 1.55), (14.3, 1.48), (15.9, 1.55), (18.5, 1.92), (21.2, 2.21), (23, 2.25), (25, 2.07), (27.5, 1.72), (30, 1.50), (32, 1.27), (33.6, 1.14), (34.8, 1.17), (36.2, 1.34), (37.3, 1.485), (38, 1.535), (39, 1.56), (44, 1.56), (52, 1.70), (64, 1.66), (72, 1.63), (80, 1.60), (90, 1.6)]
RATE = [(1, .25), (90, .25), (98, 1 / 40), (150, 1 / 50), (300, 1 / 60), (365, 1 / 130), (400, 1 / 130), (430, 1 / 60), (460, 1 / 100), (503, 1 / 80), (560, 1 / 60), (590, 1 / 160), (650, 1 / 120), (700, 1 / 60), (750, 1 / 90), (776, 1 / 140), (815, 1 / 140), (818, 1.), (864, 1.)]
def _pchip(P):
    n = len(P); x = [p[0] for p in P]; y = [p[1] for p in P]; h = [x[i + 1] - x[i] for i in range(n - 1)]; d = [(y[i + 1] - y[i]) / h[i] for i in range(n - 1)]; m = [0.] * n
    for i in range(1, n - 1):
        if d[i - 1] * d[i] > 0: a, b = 2 * h[i] + h[i - 1], h[i] + 2 * h[i - 1]; m[i] = (a + b) / (a / d[i - 1] + b / d[i])
    m[0], m[-1] = d[0], d[-1]
    def g(q):
        q = max(x[0], min(x[-1], q)); i = 0
        while i < n - 2 and q > x[i + 1]: i += 1
        t = (q - x[i]) / h[i]; return y[i] * (1 + 2 * t) * (1 - t) ** 2 + m[i] * h[i] * t * (1 - t) ** 2 + y[i + 1] * t * t * (3 - 2 * t) + m[i + 1] * h[i] * t * t * (t - 1)
    return g
_x = _pchip(X); _z = _pchip(Z); _r = _pchip([(f, math.log(r)) for f, r in RATE])
def rate(f): return math.exp(_r(f))
_T = [0.]
for _i in range(1, (N + 40) * 4): _T.append(_T[-1] + rate(1 + (_i - .5) / 4) / 4 / FPS)
def tw(f): q = max(0., (f - 1) * 4); i = min(int(q), len(_T) - 2); return _T[i] + (_T[i + 1] - _T[i]) * (q - i)
def tip(f): x = _x(f); return (x, 0., _z(x))
def axis(f):
    x = tip(f)[0]; dz = (_z(x + .05) - _z(x - .05)) / .1; k = math.hypot(1, dz); return (1 / k, 0., dz / k)
def ta(f): return max(0., tip(f)[0] - .85) / 55. if f > EV["release"] else 0.
def spin(f): return max(0., tip(f)[0] - 1.6) * 1.9          # slow, readable roll
if __name__ == "__main__":
    for f in (1, 50, 97, 106, 130, 168, 240, 312, 385, 432, 465, 490, 552, 602, 640, 672, 720, 768, 776, 816, 817, 834, 847): print(f, [round(v, 3) for v in tip(f)], "ta %.4f tw %.3f rate 1/%.0f  speed %.2f m/film s" % (ta(f), tw(f), 1 / rate(f), (tip(f + .5)[0] - tip(f - .5)[0]) * 24))
