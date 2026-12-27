"""camera of world PAWN: keys (frame, location, look-at, lens, roll)"""
import sys, math, os; sys.path[:0] = [os.path.dirname(os.path.abspath(__file__)), r"{{FOLDER}}\shared"]
import numpy as np
GATE_C, GATE_S = (-75., -5., .02), 10.                          # light square (-8, -1): i+j odd
GATE_DIR = (-math.cos(math.radians(56)), 0., -math.sin(math.radians(56))); GATE_UP = (-1, 0, 0)
KEYS = [
 # the dive (plates 121..150 look straight along the flight): two armies and the golden strip between them
 (121, (-246., -290., 262.), (-200., -62., 0.), 24, 0),
 (151, (-207., -166., 88.), (-187., -2., 4.), 24, 0),
 (163, (-193., -117., 27.), (-186.6, 38., 7.), 24, 0),
 (171, (-190.2, -91., 9.0), (-187.2, 58., 11.), 24, 0),             # down into the lane between two files of marble giants
 (178, (-190., -74., 3.8), (-187.6, 60., 21.), 23, 0),
 (186, (-190., -62., 2.3), (-187.8, 50., 26.), 22, 0),              # lightning strikes the black king at the end of the lane
 (193, (-190., -54.8, 1.9), (-187.8, 40., 21.), 22, 0),
 (198, (-190., -51.2, 1.8), (-187.5, 24., 17.), 22, 0),
 (202, (-189.8, -46.8, 3.2), (-186.0, 14., 11.), 22, 0),               # BOOM 1: they come down left and right of the lens
 (208, (-187.5, -31., 27.), (-160., 4., 2.), 22, -4),
 (217, (-179., -6., 64.), (-143., 1.5, 0.), 21, -9),                  # BOOM 2 from above: both armies at once, the board is stamped into the wheat
 (226, (-159., -.5, 46.), (-112., 0., 0.), 20, -5),
 (233, (-138., 0., 19.), (-68., 0., 2.), 19, 0),                    # BOOM 3
 (239, (-117., 0., 4.), (-40., .1, 5.), 18, 0),
 (244, (-101., 0., 1.75), (-20., .3, 6.), 18, 0),                     # through the poppies, the ears brush the lens
 (250, (-84., 0., 1.6), (0., .8, 7.), 18, 0),                      # BOOM 4: the canyon shuts, five metres to each wall
 (257, (-64.5, 0., 1.8), (2., 1.6, 6.8), 18, 0),
 (264, (-45., 0., 2.2), (4., 2.8, 6.5), 20, 0),
 (270, (-25., -.4, 2.3), (4.5, 3.2, 6.6), 22, 0),
 (274.5, (-11.5, -2.2, 2.5), (4.2, 3.6, 6.6), 23, 0),
 (279, (-4.0, -6.0, 2.8), (3.6, 4.0, 6.4), 24, 0),                  # contact, side on
 (284, (-2.2, -7.1, 3.0), (4.0, 4.1, 6.3), 24, 0),
 (291, (0., -7.9, 3.2), (4.5, 4.2, 6.3), 24, 0),                   # bullet time: half way round the capture
 (305, (5.2, -7.6, 4.0), (5.0, 4.6, 6.2), 24, 0),
 (318, (10.2, -5.6, 4.7), (5.0, 4.4, 6.2), 24, 0),
 (330, (13.8, -2.9, 5.2), (3.5, 3.6, 6.2), 23, 0),
 (341, (16.2, -1.9, 6.1), (-2., 2.0, 6.4), 22, 0),
 (352, (13.2, -2.0, 4.6), (-20., .5, 6.6), 21, 0),                  # the clock is back: along the line into the sun
 (366, (-9., -3.4, 8.), (-62., 1.0, 4.), 21, 0),
 (379, (-36., -4.6, 20.), (-76., -3.4, 1.), 23, 0),
 (391, None, None, 24, 0)]
def poses():
    import gate
    from mathutils import Vector
    k = [q for q in KEYS if q[1]]
    for f in (391, 395, 400):                                       # the path flows into the approach
        l, _ = gate.approach(f, 421, GATE_C, GATE_S, GATE_DIR, GATE_UP); k.append((f, tuple(l), GATE_C, 24, 0))
    p = gate.path(k)
    def pose(f):
        if f >= 391: return (*gate.approach(f, 421, GATE_C, GATE_S, GATE_DIR, GATE_UP), 24.)
        return p(f)
    return pose
def shake(f):
    """small kicks from the slams (metres, degrees)"""
    import pn_core as C
    t = float(C.tau(f)); a = 0.
    for L, k in zip(C.LAND, (1., .8, .7, .6, .6)):
        if t >= L: a += k*math.exp(-(t-L)/3.6)*math.cos((t-L)*2.1)
    if t >= C.SNAP: a += .55*math.exp(-(t-C.SNAP)/9.)*math.cos((t-C.SNAP)*1.9)
    if f > 398: a *= 0
    return a
def bake(cam):
    import gate
    from mathutils import Quaternion, Vector
    p = poses()
    def q(f):
        l, r, n = p(f); a = shake(f); return Vector(l)+Vector((0, 0, -.30*a)), r @ Quaternion((1, 0, 0), math.radians(.55*a)) @ Quaternion((0, 0, 1), math.radians(.35*a)), n
    gate.bake_camera(cam, q, 119, 421); return q
def clearance(p):
    """distance of the lens to every pawn near it (base radius 2.9 m, stem 1.9 m), all frames at once per pawn table"""
    import pn_core as C
    bad = 0; I = np.arange(-40, 20)
    for f in range(119, 422):
        l = p(f)[0]; t = float(C.tau(f)); y, z, _, _ = [float(v) for v in C.hop(t)]; I = np.arange(math.floor(l.x/10)-3, math.floor(l.x/10)+4); Q = []
        for r in range(5):
            for s in (-1, 1):
                X = I*10+5.; Y = np.full(len(I), s*(C.GAP0+5+10*r-y)); Z = np.full(len(I), z); ok = np.ones(len(I), bool)
                if r == 0 and s == -1 and t > 262: X, Y, Z, _ = C.leap(t, I+1)
                if r == 0 and s == 1: ok = t < C.strike(I)
                Q.append(np.stack([X, Y, Z, I, np.full(len(I), s*(r+1))], 1)[ok])
        Q = np.concatenate(Q); h = l.z-Q[:, 2]; d = np.hypot(l.x-Q[:, 0], l.y-Q[:, 1]); rad = np.where(h < 3, 3.2, np.where(h < 10.5, 2., 0)); hit = (h > -.3) & (h < 10.8) & (d < rad+.3)
        for q, a, b in zip(Q[hit], d[hit], h[hit]): print("  !! frame", f, "lens in pawn file %d rank %d d %.1f h %.1f" % (q[3], q[4], a, b)); bad += 1
    print("CLEARANCE problems:", bad)
if __name__ == "__main__":
    p = poses(); prev = None
    for f in range(119, 422):
        l, q, n = p(f)
        if prev and f % 5 == 1: print(f, [round(v, 1) for v in l], "step %.2f" % (l-prev[0]).length, "turn %.2f" % math.degrees(q.rotation_difference(prev[1]).angle), "lens %.1f" % n)
        prev = (l, q)
    clearance(p)
