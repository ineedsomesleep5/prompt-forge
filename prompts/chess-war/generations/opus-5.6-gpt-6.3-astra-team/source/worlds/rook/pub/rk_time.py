"""ROOK world: clock, drive, camera. Units: rook 100 high (S = 100/.62 per piece unit), one board square = 90.32. The fort drives along +Y (up the d-file) and stops on (0, 0) = d7.
c6 (where we dive) = (-Q, -Q). Sun: azimuth 248, elevation 30."""
import math, sys
sys.path[:0] = [r"{{FOLDER}}\shared", r"{{FOLDER}}\shared\pieces"]
from mathutils import Vector, Matrix, Quaternion, Euler
S = 100/.62; Q = .56*S
FIRST, LAST = 661, 930
HIT, SNAP, RING, GATE, X = 811, 868, 881, 901, 931
YHIT = -48.
SUN_AZ, SUN_EL = math.radians(248), math.radians(30)
SUN = Vector((math.cos(SUN_AZ)*math.cos(SUN_EL), math.sin(SUN_AZ)*math.cos(SUN_EL), math.sin(SUN_EL)))
V0 = 1.5
def ease(x): x = min(1, max(0, x)); return x*x*(3-2*x)
def F(f):
    """y of the fort's axis"""
    if f <= HIT: return YHIT-V0*(HIT-f)
    if f >= 868: return 0.
    h = 868-HIT; u = (f-HIT)/h; return (2*u**3-3*u*u+1)*YHIT+(u**3-2*u*u+u)*h*1.0
# ---------------------------------------------------------------- camera: frame, x, y, z, yaw, pitch, roll, lens. y None -> relative to the fort (tuple)
KR, KZ = 1.72, 1.90                                               # how far the castle spreads: rings / courses
def _pl(K, f, e=True):
    if f <= K[0][0]: return K[0][1]
    for (a, x), (b, y) in zip(K, K[1:]):
        if f <= b: u = (f-a)/(b-a); return x+(y-x)*(ease(u) if e else u)
    return K[-1][1]
def tilt(f):
    """the hit throws the tower backwards: its axis comes to point at the sun (60 degrees); then it is pulled upright again, slowly, then terribly fast"""
    if f <= HIT: return 0.
    if f < 850: return 60*(1-math.exp(-(f-HIT)/7.))/(1-math.exp(-(850-HIT)/7.))
    if f < SNAP+3: u = (f-850)/(SNAP+3-850); return 60*(1-u**2.6)
    t = f-SNAP-3; return 1.6*math.exp(-t/3.)*math.sin(t*1.5)
def spread(f): return 0. if f <= HIT else (1-math.exp(-(f-HIT)/4.6))*(.90+min(1, (f-HIT)/60)*.12) if f < SNAP else max(0, 1-(f-SNAP)/8.)
def lift(f): return max(0., (30.6*(1+(KR-1)*spread(f))+5)*math.sin(math.radians(max(0, tilt(f)))))
AX = Vector((math.cos(SUN_AZ), math.sin(SUN_AZ), 0))
TILT_AXIS = Vector((-AX.y, AX.x, 0))
def axis_point(f, s):
    """a point on the axis of the thrown castle, s units up from its foot, in world space"""
    t = math.radians(tilt(f)); d = AX*math.sin(t)+Vector((0, 0, math.cos(t))); return Vector((0, F(f), lift(f)))+d*s
def _k():
    r = lambda f, x, dy, z, yaw, pi, ro=0, le=24: (f, x, F(f)+dy, z, yaw, pi, ro, le)
    a = lambda f, s, yaw, pi, ro=0, le=20: (f, *axis_point(f, s), yaw, pi, ro, le)
    return [r(655, 9, 455, 16, 270, 3), r(676, 7, 334, 8.5, 270, 5), r(691, 5, 243, 4.6, 270, 8), r(701, 3, 181, 4.8, 270, 12), r(709, 2, 130, 9, 270, 15), r(717, 1, 84, 25, 270, 9), r(725, 0, 50, 38, 270, 2, 0, 22), r(733, 0, 26, 38, 270, 4, 0, 19),
            r(740, 0, 5, 39.6, 266, 30, 0, 16.5), r(744, 0, 1, 42.5, 256, 48, 0, 16), r(749, .3, 0, 53, 236, 55, 3, 16), r(753, .3, 0, 56, 215, 56, 0, 16.5), r(758, 0, 0, 65.5, 186, 55, -3, 16), r(762, 0, 0, 68, 163, 55, 0, 16.5), r(767, 0, 0, 77.5, 136, 53, 3, 16), r(770, 0, -1, 80, 119, 50, 0, 17), r(775, 0, -3, 90, 98, 36, 0, 17), r(782, -4, -9, 101, 85, 20, 0, 18.5), r(790, -30, -18, 107, 63, 6, 0, 22),
            (800, -88, -48, 78, 13, -4, 0, 23), (811, -106, -25, 48, 0, 3, 0, 23.5), (820, -98, 14, 40, -25, 10, -2, 23), (828, -58, 56, 32, -68, 20, -4, 23), (835, *axis_point(835, -46), -109, 29, -2, 21),
            a(841, 16, -112, 30), a(845, 58, -109, 29), a(849, 90, -88, 23, 0, 19), a(853, 116, -46, 6, 0, 18), a(857, 136, 0, -15, 0, 18), a(861, 154, 38, -33, 0, 19), (868, -108, -146, 128, 52, -18, 0, 22), (876, -98, -98, 44, 44, 20, 0, 18.5),
            (883, -84, -74, 17, 40, 21, 0, 18.5), (887, -85, -70, 14, 38, 6, 0, 19), (890, -92, -74, 18, 35, 0, 0, 20), (894, -138, -97, 64, 25, -20, 0, 22), (898, -212, -122, 134, 16, -38, 0, 23.5), (901, -238, -128, 172, 13, -46, 0, 24)]
def _spline(K):
    n = len(K); Sl = []
    for i in range(n):
        a, b = K[max(0, i-1)], K[min(n-1, i+1)]
        if i in (0, n-1): Sl.append([(y-x)/(b[0]-a[0]) for x, y in zip(a[1:], b[1:])])
        else: c = K[i]; h0, h1 = c[0]-a[0], b[0]-c[0]; Sl.append([((m-x)/h0*h1+(y-m)/h1*h0)/(h0+h1) for x, m, y in zip(a[1:], c[1:], b[1:])])
    def at(f):
        if f <= K[0][0]: return [p+s*(f-K[0][0]) for p, s in zip(K[0][1:], Sl[0])]
        if f >= K[-1][0]: return [p+s*(f-K[-1][0]) for p, s in zip(K[-1][1:], Sl[-1])]
        i = max(k for k in range(n) if K[k][0] <= f); h = K[i+1][0]-K[i][0]; u = (f-K[i][0])/h
        return [(2*u**3-3*u*u+1)*p+(u**3-2*u*u+u)*h*s+(3*u*u-2*u**3)*q+(u**3-u*u)*h*t for p, q, s, t in zip(K[i][1:], K[i+1][1:], Sl[i], Sl[i+1])]
    return at
AT = _spline(_k())
def quat(yaw, pitch, roll=0):
    """yaw 0 = looking along +X, 90 = +Y; pitch up; no singularity at the nadir"""
    return (Matrix.Rotation(math.radians(yaw-90), 3, "Z")@Matrix.Rotation(math.radians(90+pitch), 3, "X")@Matrix.Rotation(math.radians(roll), 3, "Z")).to_quaternion()
C6 = Vector((-Q, -Q, 0)); GSIZE = Q*.965
def view(yaw, pitch): y, p = math.radians(yaw), math.radians(pitch); return Vector((math.cos(y)*math.cos(p), math.sin(y)*math.cos(p), math.sin(p)))
JOLT = (744, 753, 762, 770)
def shake(f):
    """after-shake of the hit, tiny, in degrees / units"""
    t = f-HIT-1
    if t < 0: 
        return 0, 0, 0
    a = math.exp(-t/7.); return a*1.3*math.sin(t*2.3), a*.8*math.sin(t*2.9+1), a*.9*math.sin(t*1.9+2)
def pose(f):
    x, y, z, yaw, pit, rol, lens = AT(f)
    a, b, c = shake(f)
    for t0 in JOLT:                                                 # every ceiling that slams open kicks the lens
        t = f-t0-2
        if 0 <= t < 14: j = math.exp(-t/2.6); a += j*.9*math.sin(t*1.9+t0); b += j*1.5*math.cos(t*1.7); c += j*.35*math.sin(t*2.1)
    p = Vector((x, y, z+c)); q = quat(yaw+a, pit+b, rol)
    if f >= GATE-8:                                                # tips over and falls into the square
        t = max(0., f-GATE); d = 228-7.19*t+.0107*t*t; pi_ = -47-41*ease(t/21); ya = 12-12*ease((f-GATE+8)/22); gp = C6-view(ya, pi_)*d; gq = quat(ya, pi_); k = ease((f-(GATE-8))/16)
        if q.dot(gq) < 0: gq.negate()
        p, q, lens = p.lerp(gp, k), q.slerp(gq, k), lens*(1-k)+24*k
    return p, q, lens
if __name__ == "__main__":
    pp = None
    for f in range(655, 932):
        p, q, l = pose(f); d = q@Vector((0, 0, -1))
        if pp: v = (p-pp[0]).length; w = math.degrees((d).angle(pp[1])); 
        if pp and (f % 5 == 0 or v > 14 or w > 9): print(f, "F %.0f" % F(f), "pos", [round(c, 1) for c in p], "speed %.1f" % v, "turn %.1f deg/f" % w, "yaw %.0f pitch %.0f" % (math.degrees(math.atan2(d.y, d.x)) % 360, math.degrees(math.asin(max(-1, min(1, d.z))))), "lens %.0f" % l)
        pp = (p, d)
