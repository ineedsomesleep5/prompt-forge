"""numpy horse: FK, skinning, poses. +Y forward, Z up. A pose = (D[nb,3,3] world rotations relative to rest, hips position offset)"""
import os, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); Z = np.load(os.path.join(HERE, "work", "rig.npz")); V, F, W = Z["V"].astype(float), Z["F"], Z["W"].astype(float)
NM = [str(x) for x in Z["names"]]; IX = {n: i for i, n in enumerate(NM)}; PAR, HEAD, TAIL = Z["par"], Z["head"], Z["tail"]; NB = len(NM)
_w = np.argsort(-W, 1)[:, :5]; _ww = np.take_along_axis(W, _w, 1); _ww /= _ww.sum(1)[:, None]
def rx(a): c, s = np.cos(a), np.sin(a); return np.array([[1, 0, 0], [0, c, -s], [0, s, c]])
def ry(a): c, s = np.cos(a), np.sin(a); return np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]])
def rz(a): c, s = np.cos(a), np.sin(a); return np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]])
def solve(D, T): 
    """joint positions from world rotation deltas"""
    P = np.zeros((NB, 3))
    for i in range(NB):
        p = PAR[i]; P[i] = HEAD[i]+T if p < 0 else P[p]+D[p]@(HEAD[i]-HEAD[p])
    return P
def skin(D, P, V=None, idx=None, w=None):
    G = globals(); V = G["V"] if V is None else V; idx = G["_w"] if idx is None else idx; w = G["_ww"] if w is None else w; out = np.zeros_like(V)
    t = P-np.einsum("bij,bj->bi", D, HEAD)
    for k in range(idx.shape[1]): b = idx[:, k]; out += w[:, k:k+1]*(np.einsum("nij,nj->ni", D[b], V)+t[b])
    return out
def fk(ang, T=(0, 0, 0)):
    """ang: {bone: pitch degrees or (pitch, yaw, roll)}, relative to the parent. pitch + = the far end of a hanging leg swings forward, the nose of the trunk goes up"""
    D = np.zeros((NB, 3, 3))
    for i, n in enumerate(NM):
        a = ang.get(n, 0.); a = (a, 0, 0) if np.isscalar(a) else a; L = rz(np.radians(a[1]))@ry(np.radians(a[2]))@rx(np.radians(a[0])); D[i] = L if PAR[i] < 0 else D[PAR[i]]@L
    return D, np.asarray(T, float)
def clip(name, t):
    """t in frames, looped"""
    Q, T = Z["Q_"+name], Z["T_"+name]; n = len(Q)-1; t = t % n; i = int(t); u = t-i; D = Q[i]*(1-u)+Q[i+1]*u; return ortho(D), T[i]*(1-u)+T[i+1]*u
def ortho(D):
    U, _, Vt = np.linalg.svd(D); return U@Vt
def mix(a, b, w): return ortho(a[0]*(1-w)+b[0]*w), a[1]*(1-w)+b[1]*w

# ---------------------------------------------------------------- own fixes and poses
def _nb():
    S = np.concatenate([F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 0]]]); S = np.unique(np.sort(S, 1), axis=0); return S
EDGES = _nb()
def lap(V, k, f=.5):
    V = V.copy(); c = np.bincount(EDGES.ravel(), minlength=len(V))[:, None]
    for _ in range(k):
        S = np.zeros_like(V); np.add.at(S, EDGES[:, 0], V[EDGES[:, 1]]); np.add.at(S, EDGES[:, 1], V[EDGES[:, 0]]); V = V*(1-f)+S/c*f
    return V
def _sculpt():
    """deeper anatomy: unsharp mask on the body, real withers, slimmer belly"""
    v = V.copy(); body = 1-np.clip(W[:, [IX[n] for n in IX if n.startswith("tail")]].sum(1)*2, 0, 1); headw = W[:, [IX["head"], IX["mouth"], IX["ear_l"], IX["ear_r"]]].sum(1)
    legs = np.clip((.80-v[:, 2])/.15, 0, 1); g = (.95*(1-headw)+.75*headw)*body*(1-.35*legs)
    d = v-lap(v, 14); d2 = v-lap(v, 60); q = v+d*(g*.50)[:, None]+d2*(g*.10*(1-headw)*(1-legs))[:, None]
    top = np.clip((v[:, 2]-1.12)/.16, 0, 1); q[:, 2] += top*.040*np.exp(-((v[:, 1]-.03)/.13)**2)*(1-headw)
    belly = np.clip((.98-v[:, 2])/.2, 0, 1)*np.exp(-((v[:, 1]+.18)/.22)**2)*np.clip((v[:, 2]-.70)/.04, 0, 1); q[:, 2] += belly*.035
    return q
V = _sculpt()
_hp = os.path.join(HERE, "work", "horse.npz"); GRAFT = os.path.exists(_hp)
if GRAFT:                                               # the horse with the head of the piece
    _H = np.load(_hp); V, F, W = _H["V"].astype(float), _H["F"], _H["W"].astype(float); MI, UV = _H["M"], _H["U"]; _w = np.argsort(-W, 1)[:, :5]; _ww = np.take_along_axis(W, _w, 1); _ww /= _ww.sum(1)[:, None]; EDGES = _nb()
LEGS = [n for n in NM if "leg" in n or "front" in n]
def dress(p, jaw=0., tail=(-38, -22, -12, -6, 0), ears=0.):
    """jaw opening, tail carriage and ears on top of any pose (clips have none of ours)"""
    D, T = p; D = D.copy(); D[IX["mouth"]] = D[IX["head"]]@rx(np.radians(-jaw)); q = D[IX["hips"]]
    for i, a in enumerate(tail): q = q@rx(np.radians(a)); D[IX["tail_%d" % (i+1)]] = q
    for e in ("ear_l", "ear_r"): D[IX[e]] = D[IX["head"]]@rx(np.radians(ears))
    return D, T
def add(p, ang):
    """extra pitch on top of a clip pose, children follow"""
    D, T = p; L = [D[i] if PAR[i] < 0 else D[PAR[i]].T@D[i] for i in range(NB)]; Q = D.copy()
    for i, n in enumerate(NM):
        a = ang.get(n, 0.); a = (a, 0, 0) if np.isscalar(a) else a; l = L[i]@rz(np.radians(a[1]))@ry(np.radians(a[2]))@rx(np.radians(a[0])); Q[i] = l if PAR[i] < 0 else Q[PAR[i]]@l
    return Q, T
def both(d):
    o = {}
    for k, v in d.items():
        if k.startswith(("front_", "back_")) and k[-2:] not in ("_l", "_r"): o[k+"_l"] = o[k+"_r"] = v
        else: o[k] = v
    return o
def P_(T=(0, 0, 0), **k): return fk(both(k), T)
POSES = dict(
    stand=lambda: P_(),
    crouch=lambda: P_((0, -.10, -.20), hips=14, spine_1=-4, spine_2=-4, spine_4=-4, spine_5=6, spine_6=2, head=-14, back_leg_upper=34, back_leg_lower=-52, back_leg_ankle=46, back_leg_foot=-26, front_humerus=-6, front_leg_upper=26, front_leg_lower=-34, front_leg_ankle=-10),
    push=lambda: P_((0, .10, .10), hips=32, spine_1=2, spine_2=2, spine_5=-6, spine_6=-6, head=-14, back_leg_upper=-22, back_leg_lower=-4, back_leg_ankle=14, back_leg_foot=-30, back_leg_toe=-24, front_humerus=-4, front_leg_upper_l=78, front_leg_upper_r=62, front_leg_lower=-112, front_leg_ankle=-46, front_leg_foot=-14),
    up=lambda: P_(hips=24, spine_2=2, spine_5=-8, spine_6=-6, head=-12, back_leg_upper_l=-48, back_leg_upper_r=-36, back_leg_lower=-6, back_leg_ankle=8, back_leg_foot=-46, back_leg_toe=-30, front_humerus=0, front_leg_upper_l=84, front_leg_upper_r=70, front_leg_lower_l=-96, front_leg_lower_r=-118, front_leg_ankle=-42, front_leg_foot=-12),
    fly=lambda: P_(hips=6, spine_2=2, spine_5=-10, spine_6=-8, head=-2, back_leg_upper_l=-56, back_leg_upper_r=-44, back_leg_lower=-10, back_leg_ankle=2, back_leg_foot=-48, back_leg_toe=-26, front_humerus=6, front_leg_upper_l=74, front_leg_upper_r=66, front_leg_lower_l=-22, front_leg_lower_r=-64, front_leg_ankle_l=-20, front_leg_ankle_r=-44, front_leg_foot=-8),
    down=lambda: P_(hips=-20, spine_2=4, spine_4=4, spine_5=4, spine_6=2, head=2, back_leg_upper_l=-26, back_leg_upper_r=-14, back_leg_lower=-44, back_leg_ankle=44, back_leg_foot=-46, back_leg_toe=-20, front_humerus=6, front_leg_upper_l=52, front_leg_upper_r=40, front_leg_lower_l=-6, front_leg_lower_r=-16, front_leg_ankle=10),
    land=lambda: P_((0, .0, -.13), hips=-16, spine_2=3, spine_4=8, spine_5=6, spine_6=0, head=-8, back_leg_upper_l=14, back_leg_upper_r=26, back_leg_lower=-52, back_leg_ankle=52, back_leg_foot=-30, front_scapula=6, front_humerus=-10, front_leg_upper_l=30, front_leg_upper_r=12, front_leg_lower=-4, front_leg_ankle=30, front_leg_foot=10),
    rear=lambda: P_((0, .02, -.22), hips=54, spine_1=3, spine_2=3, spine_3=2, spine_5=-8, spine_6=-16, head=-42, back_leg_upper=-26, back_leg_lower=-30, back_leg_ankle=20, back_leg_foot=-14, back_leg_toe=-8, front_humerus=4, front_leg_upper_l=66, front_leg_upper_r=40, front_leg_lower_l=-104, front_leg_lower_r=-78, front_leg_ankle=-40, front_leg_foot=-10),
    strike=lambda: P_((0, .02, -.12), hips=40, spine_1=2, spine_2=2, spine_5=-4, spine_6=-10, head=-34, back_leg_upper=-22, back_leg_lower=-22, back_leg_ankle=16, back_leg_foot=-14, front_humerus=8, front_leg_upper_l=62, front_leg_upper_r=54, front_leg_lower=-22, front_leg_ankle=-14),
    stamp=lambda: P_((0, .0, -.10), hips=-10, spine_4=3, spine_5=8, spine_6=2, head=-20, back_leg_upper=10, back_leg_lower=-38, back_leg_ankle=36, back_leg_foot=-22, front_humerus=-4, front_leg_upper_l=12, front_leg_upper_r=2, front_leg_lower=0, front_leg_ankle=24))
def pose(n): return POSES[n]()
def ground(p, z=0.):
    """shift so the lowest hoof point stands on z"""
    D, T = p; lo = min((solve(D, T)[i]+D[i]@(TAIL[i]-HEAD[i]))[2] for i in range(NB) if NM[i].startswith(("front_leg_foot", "back_leg_toe"))); return D, T+np.array([0, 0, z-lo+.01])
