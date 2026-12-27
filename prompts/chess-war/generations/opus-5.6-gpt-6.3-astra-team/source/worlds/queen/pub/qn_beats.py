"""World queen: the time line (global frames) and the camera. X = 1201 entry, 1501 exit."""
import math
from mathutils import Vector, Quaternion
import gate
X, X2 = 1201, 1501
ROADS = 1246                                            # eight roads shoot out of her feet
BURST = [1259+9*k for k in range(8)]                    # the eight black giants, clockwise from above, on the beat (0.3 s)
ANSWER = 1328                                           # her light goes down, the black army rises
RISEN = 1352                                            # last ring is up, all of them hop one step closer
OPEN = 1360                                             # the crown opens, light in every crack
LEAP = 1368                                             # the black horse jumps
HIT = 1389                                              # contact: the biggest explosion of the film
GALAXY = 1438                                           # the gold turns into a galaxy, the gilding wave runs
RAIN = 1468                                             # gold rain, we fall with it
SQ = .56*100/.9
SPIN = {"gold_a": (HIT, 1., .10, .10), "gold_b": (HIT+1, 1., .10, -.10), "gold_c": (HIT-1, 1., .08, .05)}       # start, size, growth in slow motion, turn
def size_at(n, f):
    """scale and turn of a gold crown at frame f: 0 to full in 8 frames, then time almost stops"""
    t0, k0, k1, sp = SPIN[n]; t = f-t0; b = 1-math.exp(-max(0, t)/2.8); return max(.001, k0*b*(1+k1*max(0, t)/50)), sp*b+sp*.10*max(0, t)/50
GATE_Z = 0.
def camera():
    K = [(1165, (0, -474, 34.6), (0, 0, 58), 24), (1171, (0, -426, 37), (0, 0, 58), 24), (1186, (0, -290, 43.6), (0, 0, 58), 24), (1201, (0, -165, 49.8), (0, 0, 58), 24)]     # straight ahead, along the view axis
    K += [(1213, (-22, -118, 38), (0, 0, 60), 24), (1228, (-58, -74, 16), (0, 0, 53), 24), (1240, (-66, -88, 14), (0, 0, 44), 23), (1248, (-58, -132, 25), (0, 0, 36), 22)]    # down to the gown, she towers over us
    K += [(1261, (-78, -206, 240), (0, 6, 8), 22), (1268, (-58, -214, 352), (0, 0, 0), 22), (1275, (14, -236, 344), (6, -8, 0), 22), (1284, (112, -270, 158), (44, -50, 34), 22)]     # up: the star of eight roads, then down on the right
    K += [(1294, (48, -264, 78), (6, -90, 54), 22), (1303, (-46, -238, 72), (-44, -70, 56), 22), (1313, (-92, -214, 82), (-62, -10, 58), 22), (1323, (-52, -200, 66), (-26, 10, 50), 22)]      # among the giants: past the rook while it bursts, along with the hand of the clock
    K += [(1334, (22, -172, 38), (0, 0, 38), 22), (1346, (52, -150, 20), (0, 0, 42), 22), (1356, (36, -156, 18), (0, 0, 56), 23), (1366, (8, -172, 44), (0, 0, 82), 24)]     # down to her feet, inside the ring
    K += [(1376, (-10, -178, 84), (-8, 0, 114), 24), (1388, (-14, -160, 98), (0, 0, 106), 25), (1393, (-20, -226, 110), (0, 0, 104), 24), (1398, (-20, -284, 136), (0, 0, 108), 24), (1402, (-4, -296, 146), (0, 0, 112), 24)]      # blown back, stop dead: time stands still
    K += [(1408, (92, -276, 150), (0, 0, 114), 24), (1415, (232, -166, 150), (0, 0, 114), 24), (1422, (276, 22, 156), (0, 0, 116), 24), (1429, (206, 142, 204), (0, 0, 112), 24), (1437, (100, 104, 316), (0, 0, 70), 23), (1446, (58, 60, 384), (0, 0, 40), 23)]     # but the lens races: half an orbit over the heads of the army, up over the rim
    d = gate.distance(1471, X2, SQ); up = Vector((-.62, -.78, 0)).normalized()                      # straight down at the end; `up` = away from the last azimuth, so nothing rolls
    K += [(1455, (30, 38, 408), (0, 0, 10), 24), (1472, (1, 1.2, GATE_Z+d-7), (0, 0, 0), 24)]; base = gate.path(K)
    def pose(f):
        if f >= 1471: return (*gate.approach(f, X2, (0, 0, GATE_Z), SQ, (0, 0, -1), up), 24.)
        p = base(f)
        if f > 1450: g = gate.approach(f, X2, (0, 0, GATE_Z), SQ, (0, 0, -1), up); q = gate.mix(p[:2], g, (f-1450)/21); return (*q, p[2])
        return p
    return pose
UP = (-.62, -.78, 0)
