"""BISHOP world: every time and the camera in one place"""
import numpy as np, math
from math import radians, sin, cos, pi
from bp_geo import *
X_IN, X_OUT = 931, 1201
F_BLOOM = 884                       # the crowns start to open
F_OFF0, F_OFF1 = 965, 982           # the lights go out, bay by bay, from the far end to us
F_BLADE = 985; F_CUT = 1021         # the slit lights up; the blade locks and cuts the whole land
F_SLIDE, F_THUD = 1026, 1056        # the upper half of the cathedral slides and slams on the floor
SLIDE = 4.7
F_ROOK = 1063; F_ROOK2 = 1069       # the blade passes through the fortress
F_TOP = 1084; F_HIT = 1141          # its top starts to slide; it hits the floor
F_GATE = 1171
lerp = lambda a, b, t: a+(b-a)*t
sm = lambda x, a, b: float(ss(x, a, b))
def bishop_pose(f):
    """(y, yaw in degrees): glides over the white squares b5 -> c6, turns like a lighthouse while the blade sweeps"""
    k = sm(f, 962, 1072); y = lerp(-2*D, -D, k); yaw = -78*(1-sm(f, F_BLADE+1, F_CUT-3)); w = 0 if f < 955 else sm(f, 955, 985)
    return y, yaw*w
GAP = 27.; F_LIFT = F_SLIDE+1
def upper(f):
    """(slide along the cut, gap between the halves): the upper cathedral slides, is thrown up by the light, hangs, and slams down"""
    t = f-F_THUD; s = SLIDE*sm(f, F_CUT+2, F_CUT+17)**1.3; h = 0.
    if F_LIFT < f < F_THUD: u = (f-(F_LIFT+F_THUD)/2)/((F_THUD-F_LIFT)/2); h = GAP*(1-u*u)
    if t >= 0: h = 1.1*abs(math.sin(t*.42))*math.exp(-t/4.5)
    return s, h
def sink(f): k = max(f-F_HIT-1, 0); return (.5*.38*k**2+.0006*k**4)*(1+(max(k-17, 0)/2.3)**2)
pt = lambda a, y, h: tuple(P0+a*U+h*NRM+np.array([0, y, 0]))      # a along the slope, h above the cut
CAM = [  # frame, location, look at, lens, roll
    (901, (0, -153.1, 110.8), (0, -135.5, 72), 24, 0), (931, (0, -135.5, 72.0), (0, -117.9, 33.2), 24, 0),
    (945, (0.4, -122.5, 37), (0, -93, 6), 24, 0), (958, (1.0, -101, 9.5), (0, -58, 11), 24, 0), (972, (0.4, -88, 5.2), (0, -45, 15.5), 24, 0), (990, (0, -80, 9), (0, -40, 19), 24, 0),
    (1008, (0, -72, 17.6), (0, -34, 21.0), 24, 0), (1021, (0, -67.5, Z0), (0, -28, Z0), 24, 0), (1027, pt(-.6, -65.5, 1.0), (.5, -22, 21.2), 24, 0),
    (1033, pt(-2, -61, 10), (6, -18, 22), 24, 0), (1041, pt(-4, -53, 16), (11, -12, 23), 24, 0), (1049, pt(-8.5, -45, 12.5), (5, -5, 19.5), 24, 0), (1057, (-15.8, -37, 17), (-.5, 0, 17.8), 24, 0), (1069, (-17.0, -31.5, 12.8), (-1.4, 0, 18.0), 24, 0), (1083, (-16.2, -24.0, 12.8), (-1.8, 0, 18.3), 24, 0), (1097, (-15.6, -17.0, 13.6), (-2.6, 0, 18.2), 24, 0),
    (1108, (-16.8, -13.6, 10.2), (-4.6, 0, 16.4), 24, 0), (1116, (-16.9, -13.6, 6.6), (-6.4, 0, 13.6), 24, 0), (1124, (-17.6, -20.0, 5.4), (-9.0, 0, 12.2), 24, 0), (1132, (-17.0, -29.0, 7.4), (-12.0, 0, 8.8), 24, 0), (1141, (-14.5, -40.5, 14.0), (-12.5, 0, 4.5), 24, 0), (1154, (-7.0, -44, 33), (-6, -14, 0), 24, 0), (1168, (-1, -44, 46), (-1, -24, 3), 24, 0), (1171, (0, -43.4, 46.6), (0, -25, 4.4), 24, 0)]
def shake(f):
    """after-shake of the two big hits: (x, y, z) in units, quickly dying"""
    r = np.zeros(3)
    for f0, a, d in ((F_CUT, .10, 4.), (F_THUD, .42, 5.), (F_HIT, .55, 6.)):
        t = f-f0
        if t >= 0: k = a*math.exp(-t/d); r += k*np.array([math.sin(t*2.3+1)*.7, math.sin(t*1.7)*.3, math.cos(t*2.9)])
    return r
LAVA_V0, LAVA_G = .30, .046          # threads of lava: speed at the lip, gravity (units, frames)
F_ROSE = 929                         # we drop through the middle of the glass rose
GATE_DIR = np.array([0, .40, -.917]); GATE_SIZE = S/3
def gate_center():
    c = np.array([0, -43.4, 46.6]); d = GATE_DIR/np.linalg.norm(GATE_DIR); return c+d*GATE_SIZE*(.18+(1/(2*.6*.25)-.18))

def rook_top(pts):
    """rigid motion of the sliced-off top: slides down the cut, tips over the lip, falls, hits at F_HIT. -> {frame: (angle about +Y, position of the centre of mass)}, com"""
    d = -U; lip = P0+U*float(((pts-P0)@U).min()); com = pts.mean(0); com[1] = 0; F1, F2 = F_TOP+29, F_TOP+42
    def world(p, a, q, piv): x = p-q; c, s = cos(a), sin(a); return piv+np.stack([x[..., 0]*c+x[..., 2]*s, x[..., 1], -x[..., 0]*s+x[..., 2]*c], -1)
    def path(C):
        def pose(f): return (0. if f <= F1 else -.0016*(f-F1)**2), lip-d*(0. if f <= F_TOP else C*(f-F_TOP)**2.25)
        a2, q2 = pose(F2); a1, q1 = pose(F2-.5); c0 = world(com, a2, q2, lip); return pose, a2, c0, (c0-world(com, a1, q1, lip))*2, (a2-a1)*2
    n = F_HIT-F2
    def low(C, g): pose, a2, c0, v, w = path(C); return world(pts, a2+w*n, com, c0+v*n+np.array([0, 0, -.5*g*n*n]))[:, 2].min()
    lo, hi = .0003, .0060                                   # solve the speed of the slide so that the free fall has a real gravity of .035 units per frame^2
    for _ in range(50):
        C = (lo+hi)/2
        if low(C, .035) > 0: lo = C
        else: hi = C
    g = .035; pose, a2, c0, v, w = path(C); print("TOP slide coefficient %.5f, slides %.1f before it falls, v %s, lands at %.2f, angle %.0f deg" % (C, C*(F2-F_TOP)**2.25, np.round(v, 2), low(C, g), math.degrees(a2+w*n))); out = {}
    for f in range(F_TOP-2, X_OUT+3):
        if f <= F2: a, q = pose(f); c = world(com, a, q, lip)
        elif f <= F_HIT: k = f-F2; a = a2+w*k; c = c0+v*k+np.array([0, 0, -.5*g*k*k])
        else: k = f-F_HIT; a = a2+w*n+w*.30*k; c = c0+v*n+np.array([0, 0, -.5*g*n*n])+v*.3*np.array([1, 0, 0])*k+np.array([0, 0, -.06*k-.5*.05*k*k])
        out[f] = (a, c)
    return out, com
