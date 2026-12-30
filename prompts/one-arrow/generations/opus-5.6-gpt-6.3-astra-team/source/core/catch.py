"""CATCH: fighter A in B7/B8. Poses, motion (pure functions of the film frame), eye, hand. Used by beats/B7.py, B8.py and work/CATCH/build_sam.py.
A stands at x 80 facing -X. World frame -> 'hold.R' is the grip frame of the catching hand: origin = front edge of the index finger on the shaft axis, +Z to the arrow point."""
import sys, os, json, math, copy
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import samurai as S, path as PT
from mathutils import Vector, Matrix, Quaternion
import bpy
ROOT = S.ROOT; G = json.load(open(os.path.join(ROOT, 'core', 'catch_grip.json')))
_g = S.grip
def grip():
    g = _g(); g['R'] = dict(p=G['wrist'], d=G['forearm_dir']); return g
class mygrip:
    """with mygrip(): the solver uses the catching hand for R"""
    def __enter__(s): S.grip = grip
    def __exit__(s, *a): S.grip = _g
CORNEA = Vector((.0270, -.1448, 1.6355)); EYE = Vector((79.888, 0, 1.60)); FIST = 79.735; ELB = Vector((0, .42, -.91)).normalized()
A = dict(place=(80.05, .03, 180, 0), pelvis=(0, 0, .845), pelvis_r=(15, 6, 0), spine=(5, 1, 0), chest=(8, 1, 0), head=(-1, 1, 0),
    footR=(.33, -.16, -10, 0), footL=(-.31, .27, 50, 0), kneeR=(1, -.30, 0), kneeL=(.75, .65, 0), hands="draw", sheathed=True,
    saya=dict(p=(.20, .235, .150), d=(-.84, .42, -.34), e=(-.30, .1, .95)), elbowR=(-.3, -.5, -1), elbowL=(-.8, .55, -.35), clav=24)
def shaft_frame(x=FIST, y=0., z=1.60, elb=ELB):
    Z = Vector((1, 0, 0)); X = (elb - Z * elb.dot(Z)).normalized(); return Matrix.Translation((x, y, z)) @ Matrix((X, Z.cross(X), Z)).transposed().to_4x4()
def cornea(pose):
    with mygrip(): D = S.solve(dict(pose, holdR=Matrix.Identity(4)))
    return S.place_matrix(pose) @ D['head'] @ CORNEA
def fit_eye(pose):
    p = copy.deepcopy(pose); c = cornea(p); x, y, h, z = p['place']; d = EYE - c; p['place'] = (x + d.x, y + d.y, h, z + d.z); return p
CATCH = fit_eye(A); CATCH['holdR'] = S.place_matrix(CATCH).inverted() @ shaft_frame()
S.POSES['A_CATCH'] = CATCH
# ------------------------------------------------------------------ motion
def _pchip(x, y):
    n = len(x); h = [x[i + 1] - x[i] for i in range(n - 1)]; d = [(y[i + 1] - y[i]) / h[i] for i in range(n - 1)]; m = [0.] * n
    for i in range(1, n - 1):
        if d[i - 1] * d[i] > 0: a, b = 2 * h[i] + h[i - 1], h[i] + 2 * h[i - 1]; m[i] = (a + b) / (a / d[i - 1] + b / d[i])
    def g(q):
        q = max(x[0], min(x[-1], q)); i = 0
        while i < n - 2 and q > x[i + 1]: i += 1
        t = (q - x[i]) / h[i]; return y[i] * (1 + 2 * t) * (1 - t) ** 2 + m[i] * h[i] * t * (1 - t) ** 2 + y[i + 1] * t * t * (3 - 2 * t) + m[i + 1] * h[i] * t * t * (t - 1)
    return g
def ss(a, b, x): t = max(0., min(1., (x - a) / (b - a))); return t * t * (3 - 2 * t)
# hand path before the catch: frame, offset (x, y, z) from the f768 grip frame in world metres, degrees the forearm still hangs down
HK = [(744, .13, .375, -.785, 150), (751.5, .13, .385, -.77, 148), (755, .09, .385, -.67, 133), (757.7, .025, .345, -.43, 95), (759.8, -.02, .262, -.225, 56), (762, -.025, .150, -.090, 27), (764.2, -.014, .058, -.022, 9), (766.4, 0, 0, 0, 0), (768, 0, 0, 0, 0)]
_h = [_pchip([k[0] for k in HK], [k[i] for k in HK]) for i in range(1, 5)]
X768 = FIST - .030; LOW = .045      # how much deeper he stands while he waits
STOP = max(4.4, PT.EV['arrow_stopped'] - 767.4)      # frames from the grip to the dead stop
def fist_x(f):
    """front edge of the fist on the shaft: the arrow drags it 3 cm towards the eye, f768-776; then it is one body with the arrow"""
    t = PT.tip(f)[0]
    if f <= 767.4: return X768
    return X768 + .030 * (1 - (1 - min(1., (f - 767.4) / STOP)) ** 1.8)
def ring(f):
    """B8: seconds of real time since the world came back"""
    return max(0., PT.tw(f) - PT.tw(816.5))
def hold_R(f):
    """world matrix of the grip frame"""
    q = min(f, 768.); ox, oy, oz, a = (g(q) for g in _h); M = shaft_frame(fist_x(f), 0, PT.tip(max(f, 768))[2] if f > 768 else 1.60)
    if f < 768:      # first metres: the arm hangs, forearm swings up in front of him
        M = Matrix.Translation((ox, oy, oz)) @ Matrix.Translation(M.translation) @ Matrix.Rotation(-math.radians(a), 4, 'Y') @ Matrix.Translation(-M.translation) @ M
        t = PT.tw(f); M = Matrix.Translation((0, .0015 * math.sin(t * 9), .002 * math.sin(t * 7 + 1))) @ M
    if f > 768.6:      # the force of the arrow dies out in the fist
        q = f - 768.6; r = ring(f); M = Matrix.Translation((0, .0011 * math.exp(-q / 6.) * math.sin(q * 1.7) + .0004 * math.exp(-r * 2.) * math.sin(r * 71) * (r > 0), .0014 * math.exp(-q / 6.) * math.sin(q * 1.7 + .8) + .0005 * math.exp(-r * 2.) * math.sin(r * 58) * (r > 0))) @ M
    return M
def body_pose(f):
    """pose dict of A at film frame f"""
    p = copy.deepcopy(CATCH); t = PT.tw(f); w = 1 - ss(750, 767, f); up = 1 - ss(676, 716, f); r = ring(f); hit = ss(766.5, 769, f) - .55 * ss(770, 782, f)
    add = lambda k, *d: p.__setitem__(k, tuple(a + b for a, b in zip(p[k], d)))
    # before: the right shoulder is still back, weight a little higher, head low, eyes under the helmet
    add('pelvis_r', 12 * w, -3 * w, 0); add('chest', -6 * w, 1 * w, 0); add('spine', -4 * w, 1 * w, 0); add('pelvis', -.075 * w, .02 * w, -LOW * w - .006 * hit)
    # he waits: slow breath, weight from leg to leg, then it sinks into the back leg just before the hand goes
    an = ss(736, 750, f) * (1 - ss(752, 764, f)); sl = 1 - ss(748, 760, f); add('pelvis', -.020 * an, .012 * an + .007 * sl * math.sin(f * .047 + 1), -.022 * an + .0035 * sl * math.sin(f * .115)); add('chest', -3.5 * an, 1.8 * an + 1.0 * sl * math.sin(f * .115 + .4), 0); add('pelvis_r', -2.0 * an, 0, .8 * sl * math.sin(f * .047 + 1))
    # breath: alive in slow time, one real breath in B8
    b = math.sin(t * 1.9 + .6); add('chest', 0, -.5 * b, 0)
    if r: k = math.exp(-r * 1.1); add('chest', .35 * math.sin(r * 21) * math.exp(-r * 6), 1.1 * math.sin(r * 2.6), 0); add('pelvis', 0, 0, -.003 * math.sin(r * 2.6))
    x, y, h, z = CATCH['place']; hd = (-1 + 1.5 * w + HEADTURN * ss(835.2, 842.5, f), 1 + 4 * up + 1.2 * hit * 0 - .5 * hit, .6 * w); p['head'] = (hd[0] + (.35 * math.exp(-r * 1.5) * math.sin(r * 17) + .10 * math.sin(r * 7.3) if r else 0.) + .10 * math.sin(t * 2.3), hd[1] + .12 * math.sin(t * 1.7 + 2), hd[2])
    # the eye stays exactly in front of the point once the arrow is near (feet planted: only hips and spine give, the rest is a hair of place)
    c = cornea(p); k = ss(746, 768, f); d = EYE - c
    b = ss(767.6, 769.8, f) * (1 - ss(770.5, 786, f)); d = d + Vector((.0075, .0012, -.0022)) * b + Vector((0, .0006, .0009)) * (math.exp(-(f - 769) / 5.) * math.sin((f - 769) * 1.5) if f > 769 else 0.)      # the blow goes through the arm into the head
    if r: d = d + Vector((.0009 * math.sin(r * 5.2), .0006 * math.sin(r * 4.1 + 1), .0016 * math.sin(r * 2.6)))
    pv = Vector(S.place_matrix(p).to_3x3().inverted() @ d); add('pelvis', -pv.y * k, pv.x * k, pv.z * k)
    p['holdR'] = S.place_matrix(p).inverted() @ hold_R(f); return p
def solve(f):
    p = body_pose(f)
    with mygrip(): D = S.solve(p)
    return p, D
_rd = {}
def ready():
    """solved pose he waits in: cloth and skirt plates are laid on this one"""
    if 'D' not in _rd: _rd['D'] = solve(690)[1]
    return _rd['D']
def apply_cloth(c, D, f):
    """two cloth rigs: robe and collar rest in the catching pose, trousers and torn coat tails in the waiting pose"""
    if 'C' not in _rd:
        with mygrip(): _rd['C'] = S.solve(CATCH)
    P0 = S.place_matrix(CATCH); Pi = P0.inverted()
    for ro in [o for o in c.all_objects if o.get('cloth_rig')]:
        D0 = _rd['C'] if ro.get('base') == 'catch' else ready()
        for pb in ro.pose.bones:
            r = pb.bone.matrix_local; l, q, _ = (r.inverted() @ P0 @ D[pb.name] @ D0[pb.name].inverted() @ Pi @ r).decompose(); pb.rotation_mode = 'QUATERNION'
            if pb.rotation_quaternion.dot(q) < 0: q.negate()
            pb.location = l; pb.rotation_quaternion = q; pb.keyframe_insert('location', frame=f); pb.keyframe_insert('rotation_quaternion', frame=f)
# ------------------------------------------------------------------ eye
import cam as _cam
HEADTURN = 16.      # degrees the head itself turns to the lens, so that the iris sits in the middle of the opening
def lens_dir(f=841):
    """(yaw, pitch) from the ball of his left eye to the lens"""
    l = _cam.at(f)['loc']; dx, dy, dz = l[0] - 79.901, l[1], l[2] - 1.60; return math.atan2(-dy, -dx), math.atan2(dz, math.hypot(dx, dy))
LENS_YAW, LENS_PITCH = lens_dir(); LENS_YAW -= math.radians(6.0)
def gaze(f):
    """(yaw, pitch) in radians of the eyes relative to straight along -X in the world; + yaw = to his left (-Y), + pitch = up"""
    # looks under the brow at the ground ahead, finds the arrow (f700-704), then lets it come: the focus runs down the shaft on to the point
    k = 0 if f < 700 else .8 if f < 701 else 1.07 if f < 702 else 1.02 if f < 703 else 1.
    y0, p0 = -.10, -.13; t = PT.tw(f); dr = lambda s: .0022 * math.sin(t * 11 + s) + .0012 * math.sin(t * 27 + 2 * s)
    y = y0 * (1 - k); p = p0 * (1 - k)
    for a, dy, dp in ((722, .012, .006), (741, -.010, .004), (782, .010, -.012), (797, -.008, .010), (806, .004, -.004), (819.3, .009, -.005), (822.4, -.012, .004), (825.6, .030, .012), (828.7, -.014, -.007), (830.6, .006, .003)): y += dy * ss(a, a + 1.6, f); p += dp * ss(a, a + 1.6, f)
    y += dr(0) + .15 * ss(744, 768, f); p += dr(1.3); L = ss(836.2, 839.2, f) + .035 * (ss(838.6, 839.4, f) - ss(840.6, 841.4, f))      # after the blink he looks into the lens: a hair too far, back, then he holds it with the tiny jumps of a living eye
    J = [(842.6, .0065, -.003), (844.9, -.0075, .0015)]; jy = sum(a * ss(q, q + .8, f) for q, a, _ in J) + 1.3 * dr(4) * L; jp = sum(b * ss(q, q + .8, f) for q, _, b in J) + 1.3 * dr(6) * L
    return y + (LENS_YAW - y) * L + jy, p + (LENS_PITCH + .010 - p) * L + jp
def lids(f):
    """0 = rest, 1 = narrowed key fully on; blink returned apart"""
    n = .10 + .25 * ss(700, 712, f) + .35 * ss(745, 766, f) - .55 * (ss(767, 769.5, f)) + .30 * ss(772, 800, f) - .25 * (ss(835, 838, f) - ss(840, 845, f)) + .22 * ss(840.5, 845, f)
    # blink f834: shut in 2, closed 1.5, open in 5
    b = ss(831.6, 834.0, f) - ss(834.8, 838.2, f); return n, max(0., b)
CS = [-.12, 0, .2, .4, .6, .8, 1.0]      # closures of the lid shapes c0..c6 in CATCH_EYE (c1 = base)
def closure(f):
    n, b = lids(f); c = .28 * n; return c + (1 - c) * b
def lid_weight(j, c):
    c = max(CS[0], min(CS[-1], c)); i = max(k for k in range(len(CS) - 1) if CS[k] <= c + 1e-9); u = (c - CS[i]) / (CS[i + 1] - CS[i]); return 1 - u if j == i else u if j == i + 1 else 0.
def pupil(f):
    r = ring(f); hip = (.014 * math.sin(r * 5.1) + .009 * math.sin(r * 8.7 + 1)) if r else 0.      # the pupil is never still
    return 1.0 - .34 * ss(771, 786, f) + .12 * ss(819, 832, f) + .08 * ss(832, 836, f) - .13 * ss(837.5, 843.5, f) + hip
def tear(f):
    """height of the wave in the tear film: the lid spreads it, it settles within half a second"""
    return 0. if f < 834 else math.exp(-(f - 834) / 5.)
