"""camera of world 2"""
import numpy as np, kn_anim as A
from kn_const import *
KC = np.array([0, .1, 3.5]); D0 = np.array([.905, -.365, -.21]); D0 /= np.linalg.norm(D0)
def app(d): return tuple(KC-D0*d)
GSIZE = 2.6; GATE = PAWN+np.array([-7.9, 2.1, 2.2]); GV = np.array([.86, -.25, -.45]); GV /= np.linalg.norm(GV)
def ride(f, ahead, side, up, la=0., ls=0., lz=3.4, lens=23):
    """camera in front of the running horse: up = height above the slope, look at the horse (la, ls, lz offsets)"""
    r = A.root(f); x = r[0]-ahead; return (f, (x, 14+side, float(slope(x))+up), (r[0]-la, 14+ls, r[2]+lz), lens)
P = PAWN
def fall(f, ahead, side, dz, lz, lens): r = A.root(f); return (f, (r[0]-ahead, 14+side, r[2]+dz), (r[0], 14, r[2]+lz), lens)
KEYS = [(380, app(76), tuple(KC), 24), (391, app(62), tuple(KC), 24), (406, app(43), tuple(KC), 24), (421, app(25.5), tuple(KC), 24), (426, app(20.8), tuple(KC), 24), (433, (-13.4, 5.3, 5.2), (0, .1, 3.5), 24), (441, (-7.9, 3.5, 1.7), (0, .2, 3.8), 24), (451, (-7.3, 3.7, .75), (0, .3, 4.2), 24),
        (462, (-7.5, 5.4, .7), (0, .5, 4.6), 24), (472, (-8.4, 6.9, .8), (0, .6, 4.4), 24), (480, (-8.8, 7.8, .8), (0, 1.8, 3.4), 23), (488, (-7.7, 9.8, .6), (0, 5.6, 5.4), 22), (495, (-7.4, 12.6, .6), (0, 9.6, 5.2), 22), (503, (-7.8, 15.8, .7), (0, 13.6, 2.4), 22), (511, (-8.8, 17.6, .6), (-.2, 14.2, 2.4), 22),
        (518, (-10.4, 17.4, -.8), (-4.2, 14, 3.4), 22), (524, (-14.6, 17.4, -3.2), (-9.4, 14, 1.8), 22), ride(530, 6.6, 3.2, 1.15, .4, 0, 3.4), ride(538, 6.0, 2.7, 1.0, .2, .2, 3.8), ride(547, 6.3, .5, 1.05, 0, .3, 4.1), ride(556, 6.4, -2.6, 1.15, 0, -.2, 4.0), ride(565, 6.7, -2.9, 1.3, 0, -.2, 4.0), ride(574, 6.6, .4, 1.1, 0, 0, 4.1), ride(582, 7.6, 2.8, 1.4, 0, .2, 3.8),
        fall(589, 8.0, 2.7, .7, 3.4, 22), fall(596, 8.8, 2.5, -1.2, 3.2, 23), fall(603, 9.4, 2.4, -3.0, 2.5, 24), fall(609, 9.6, 2.5, -3.4, 2.2, 24), fall(614, 10.4, 2.6, -4.4, 2.0, 23), (618, (P[0]-8.3, 16.8, LAKE+3.6), tuple(A.root(618)+np.array([0, 0, 1.0])), 22), (621, (P[0]-8.7, 17.0, LAKE+1.7), (P[0]+.5, 14, LAKE+4.8), 21), (625, (P[0]-7.2, 17.2, LAKE+1.05), (P[0]+.8, 14, LAKE+3.2), 21), (631, (P[0]-5.5, 17.2, LAKE+.85), (P[0]+1.0, 13.7, LAKE+4.0), 21), (638, (P[0]-5.0, 17.1, LAKE+.85), (P[0]+1.1, 13.5, LAKE+4.6), 21), (644, (P[0]-5.9, 17.8, LAKE+1.6), (P[0]+.9, 13.7, LAKE+4.5), 21.5), (651, (P[0]-9.9, 19.0, LAKE+4.0), (P[0]-.8, 14.3, LAKE+3.0), 23), (661, tuple(GATE-GV*8.7), tuple(GATE), 24)]
PO = herm([(k[0], (*k[1], *k[2])) for k in KEYS])
def where(f): v = PO(f); return v[:3], v[3:]
SHAKE = [(503, .10, 9), (529, .16, 11), (624, .30, 16)]
def shake(f):
    """after-shake of the hits: a damped jolt, sharp and short"""
    d = np.zeros(3)
    for f0, a, l in SHAKE:
        t = f-f0
        if 0 <= t < l*2.5: e = a*np.exp(-t/(l*.38)); d += e*np.array([np.sin(t*2.1+.4)*.5, np.sin(t*2.7+1.)*.5, np.cos(t*2.3)])
    return d
def make(cam):
    import gate; p = gate.path(KEYS)
    from mathutils import Vector
    def smooth(f):
        if f >= 661: return (*gate.approach(f, 691, GATE, GSIZE, GV, (0, 0, 1)), 24.)
        a = p(f)
        if f >= 645: k = (f-645)/16; b = gate.approach(f, 691, GATE, GSIZE, GV, (0, 0, 1)); m = gate.mix(a[:2], b, k); a = (*m, a[2]+(24-a[2])*k)
        return (a[0]+Vector(shake(f)), a[1], a[2])
    gate.bake_camera(cam, smooth, 385, 691); return smooth
