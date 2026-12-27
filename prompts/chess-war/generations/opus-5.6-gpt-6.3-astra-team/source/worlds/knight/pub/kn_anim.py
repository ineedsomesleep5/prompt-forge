"""the marble horse, frame by frame (numpy): body(f) -> D, P (rest rotations, joints, horse units), root, R (3x3)   world = R @ (v*Q) + root"""
import numpy as np, kn_rig as K
from kn_const import *
F0, F1 = 440, 690
TK1, LD1, TK2, LD2, TK3, TOUCH, HIT = 483, 503, 515, 529, 594, 620, 624
def plant(p, y0, which="back_leg_toe"):
    p = K.ground(p); D, T = p; P = K.solve(D, T); y = np.mean([P[K.IX[which+s]][1] for s in ("_l", "_r")]); return D, T+np.array([0, y0-y, 0])
HB, HF = -.60, .30                                         # rest position of the hind / fore hooves
pb = lambda n, y=HB, **a: (lambda f: plant(K.add(K.pose(n), K.both(a)), y))
pf = lambda n, y=HF, **a: (lambda f: plant(K.add(K.pose(n), K.both(a)), y, "front_leg_foot"))
fr = lambda n, **a: (lambda f: K.add(K.pose(n), K.both(a)))
def mixp(a, b, w): return lambda f: K.mix(a(f), b(f), w)
def paw(f):          # rearing: forelegs beat, the head tosses
    t = (f-462)/30*2*np.pi*1.35; s = np.sin(t); c = np.cos(t)
    return plant(K.add(K.pose("rear"), dict(front_leg_upper_l=-26*s, front_leg_upper_r=26*s, front_leg_lower_l=22*s+8, front_leg_lower_r=-26*s, spine_5=(-7+4*c, 7*s, 0), spine_6=(-5+5*c, 9*s, 6*s), head=(10+8*c, 8*s, 9*s), hips=(-22+2.5*s, 0, 0))), HB+.12)
STR = 18.                                                   # frames per stride (whole, so the herd can share his phases)
def run(f): return K.add(K.clip("run", (f-LD2-1)/STR*(len(K.Z["Q_run"])-1)+8.4), dict(spine_5=-6+4*np.sin((f-LD2)/STR*2*np.pi), spine_6=-6, head=-8))
def toss(f):         # after the stamp: neck coils, the head whips up and shakes, the mane flies
    u = float(ss(628, 641, f)); w = np.sin((f-629)*.62)*np.sin(np.pi*np.clip((f-628)/15, 0, 1)); return plant(K.add(K.pose("stamp"), dict(hips=(6*u, 0, 0), spine_5=(14-34*u, 9*w, 0), spine_6=(8-22*u, 15*w, 9*w), head=(-6+20*u, 13*w, 15*w))), HF, "front_leg_foot")
def paw2(f):         # the climax: he stands on the hind legs and beats the air, slower and bigger, head thrown up
    t = (f-637)/30*2*np.pi*.95; s = np.sin(t); c = np.cos(t); e = float(np.exp(-max(0, f-637)/9.))
    return plant(K.add(K.pose("rear"), dict(front_leg_upper_l=(-20*s-10, 0, 0), front_leg_upper_r=(22*s-14, 0, 0), front_leg_lower_l=(24*s+10, 0, 0), front_leg_lower_r=(-26*s-4, 0, 0), spine_5=(-8+4*c, 4+7*s, 0), spine_6=(-6+5*c-3*e, 6+9*s, 5*s), head=(12+7*c, 6+9*s, 8*s), hips=(-27+3*s-3*e, 0, 0))), HB+.10)
KEYS = [(440, mixp(pb("crouch", HB+.25), pb("rear", HB+.25), .30)), (451, mixp(pb("crouch", HB+.2), pb("rear", HB+.2), .42)), (458, mixp(pb("push", HB+.12), pb("rear", HB+.12), .8)), (463, paw), (471, paw), (476, pb("crouch", HB, hips=6)), (479, pb("crouch", HB)),
        (TK1, pb("push", HB+.05)), (487, fr("up")), (493, fr("fly")), (497, fr("fly", hips=-8)), (500, fr("down")), (LD1, pf("land", HF+.22)), (506, pf("land", HF, hips=-4)), (510, pb("crouch", HB+.1, hips=10)), (512, pb("crouch", HB)),
        (TK2, pb("push", HB+.05)), (518, fr("up")), (522, fr("fly")), (526, fr("down")), (LD2, pf("land", HF+.25)), (533, run), (589, run), (591, pb("crouch", HB)), (TK3, pb("push", HB)), (598, fr("up")), (605, fr("fly", spine_5=6, spine_6=4, head=10)), (611, fr("fly", hips=-4, spine_5=6, head=8, front_leg_lower=16)),
        (616, fr("down", hips=16, spine_5=6)), (TOUCH, fr("down", hips=12, front_leg_upper=-10, spine_6=6)), (HIT, fr("stamp", hips=2)), (627, pf("stamp", HF, hips=-10, spine_5=12, back_leg_lower=-14)), (631.5, pb("push", HB+.10, hips=6, spine_5=-8)), (637, paw2), (690, paw2)]
def pose(f):
    i = max(k for k in range(len(KEYS)) if KEYS[k][0] <= f) if f >= KEYS[0][0] else 0
    if i == len(KEYS)-1: return KEYS[i][1](f)
    a, b = KEYS[i], KEYS[i+1]; u = (f-a[0])/(b[0]-a[0]); 
    if a[1] is b[1]: return a[1](f)
    return K.mix(a[1](f), b[1](f), u*u*(3-2*u) if not (TK1 <= a[0] < LD1 or TK2 <= a[0] < LD2 or TK3 <= a[0] < HIT) else u)
def hop(f, fa, fb, A, B, h, slow=.0):
    u = (f-fa)/(fb-fa); v = u+slow*np.sin(2*np.pi*u)/(2*np.pi); p = A+(B-A)*v; p[2] += 4*h*u*(1-u); return p
A0 = np.array([0, .35, 0]); A1 = np.array([0, 1.5, .1]); B1 = np.array([0, 13.2, -.8]); A2 = np.array([-1.7, 14., -.6]); B2 = np.array([SX0, 14., SZ0])
def runx(f): u = (f-LD2)/(TK3-LD2); return SX0-.4+(EDGE+.6-SX0+.4)*(.84*u+.16*u*u)
E0 = np.array([EDGE+.6, 14, float(slope(EDGE+.6))+.1])
def _fall(f):          # off the cliff: a high, long arc, then straight down onto the pawn
    t = f-TK3; T = TOUCH-TK3; z0, z1 = E0[2], LAKE+5.35; ap = 10.5; h = 4.4; g = 2*(z0+h-z1)/(T-ap)**2; u = t/T; x = E0[0]+(PAWN[0]+2.05-E0[0])*(1.32*u-.32*u*u)
    return np.array([x, 14., z0+h*(1-(1-t/ap)**2) if t < ap else z0+h-g/2*(t-ap)**2])
RK = herm([(TK3-2, (runx(TK3-2), 14, slope(runx(TK3-2)))), *[(f, _fall(f)) for f in range(TK3, TOUCH+1, 2)], (TOUCH+2, (PAWN[0]+1.35, 14, LAKE+2.6)), (HIT, (PAWN[0]+.75, 14, LAKE+.35)), (HIT+2, (PAWN[0]+.7, 14, LAKE)), (HIT+3, (PAWN[0]+.7, 14, LAKE)), (HIT+4, (PAWN[0]+.7, 14, LAKE+.08)), (HIT+8, (PAWN[0]+.7, 14, LAKE+.42)), (HIT+13, (PAWN[0]+.7, 14, LAKE+.50)), (690, (PAWN[0]+.7, 14, LAKE+.50))])
_tz = None
def tile_z(f):          # height of the ice block (1, 0) under his hind hooves
    global _tz
    if _tz is None:
        import os; d = np.load(os.path.join(K.HERE, "work", "tiles.npz")); i = [k for k in range(len(d["ij"])) if tuple(d["ij"][k]) == (1, 0)][0]; z = d["P"][:, i, 2].astype(float); _tz = np.convolve(np.pad(z, 2, "edge"), np.ones(5)/5, "valid")
    return float(np.interp(f, np.arange(620, 620+len(_tz)), _tz))
def root(f):
    if f < 479: return A0.copy()
    if f < TK1: return A0+(A1-A0)*ss(479, TK1+1.5, f)*1.3 if False else A0+(A1-A0)*((f-479)/(TK1-479))**1.6
    if f < LD1: return hop(f, TK1, LD1, A1, B1, 5.0, .42)
    if f < 512: u = ss(LD1, 512, f); return B1+(np.array([-.3, 14.0, -.8])-B1)*u
    if f < TK2: return np.array([-.3, 14., -.8])+(A2-np.array([-.3, 14., -.8]))*((f-512)/3)**1.6
    if f < LD2: return hop(f, TK2, LD2, A2, B2, 3.6, .30)
    if f < TK3-2: x = runx(f); return np.array([x, 14., float(slope(x))])
    r = RK(f)
    if f > HIT+4: r[2] = r[2]*(1-ss(HIT+4, HIT+8, f))+(tile_z(f)-.30)*ss(HIT+4, HIT+8, f)
    return r
def yaw(f): return np.pi/2*ss(504, 514, f)
def pitch(f): a = np.arctan(SG); return -a*ss(524, 531, f)*(1-ss(589, 595, f))-np.radians(27)*ss(595, 604, f)*(1-ss(611, 620, f))-.05*np.sin(np.pi*np.clip((f-HIT)/8, 0, 1))
def jaw(f): return 26*ss(454, 461, f)*(1-ss(470, 478, f))+12*ss(536, 546, f)*(1-ss(580, 590, f))+20*ss(598, 606, f)*(1-ss(640, 646, f))+24*ss(646, 654, f)+7
def body(f):
    D, T = K.dress(pose(f), jaw(f), ears=-10+18*ss(476, 484, f)*(1-ss(503, 508, f))); return D, K.solve(D, T), root(f), K.rz(yaw(f))@K.rx(pitch(f))
def verts(f):
    D, P, r, R = body(f); return (K.skin(D, P)*Q)@R.T+r
def bone(f, name):         # world position of a joint
    D, P, r, R = body(f); return R@(P[K.IX[name]]*Q)+r
def gust(f):         # the blast of the stamp whips mane and tail back, then a storm that dies slowly
    if f < HIT: return np.zeros(3)
    e = np.exp(-(f-HIT)/16.); q = np.array([np.sin(f*.71), np.sin(f*.93+1.), np.sin(f*.57+2.)]); return np.array([24., -11., 8.])*(e+.22)*(1+.35*q[0])+q*7.*(e+.35)
def hoof(f): return np.mean([bone(f, "front_leg_foot_"+s) for s in "lr"], 0)
if __name__ == "__main__":
    import time, os, sys, kn_hair as H; t = time.time(); W_ = os.path.join(K.HERE, "work")
    A = np.stack([verts(f) for f in range(F0, F1+1)]).astype(np.float32); np.save(os.path.join(W_, "hero.npy"), A); print("hero baked", A.shape, "%.0fs" % (time.time()-t))
    S_ = H.spec(); N = H.simulate(S_, body, F0, F1, wind=gust); N2 = H.simulate(S_, body, F0, F1, wind=gust, calm=lambda f: float(np.interp(f, [500, 503, 508, 514], [0, 1., 1., 0]))); w_ = np.interp(np.arange(F0, F1+1), [499, 500, 511, 522], [0, 1., 1., 0]); w_ = (w_*w_*(3-2*w_))[:, None, None, None]; d1, d2 = np.diff(N, axis=2), np.diff(N2, axis=2); l1, l2 = [np.linalg.norm(q, axis=-1, keepdims=True) for q in (d1, d2)]; d_ = d1*(1-w_)+d2*w_; d_ *= (l1*(1-w_)+l2*w_)/np.maximum(np.linalg.norm(d_, axis=-1, keepdims=True), 1e-6); N = np.where(w_ > 0, np.concatenate([N[:, :, :1], N[:, :, :1]+np.cumsum(d_, 2)], 2), N)          # landing 503: calm locks instead of a tangle, from 522 on the same hair as before
    for i in range(H.NM, H.NM+H.NF):                        # the forelock lies on the forehead while he lands, it does not stand up like a horn
        x0 = S_["x"][i][0]; c_ = np.array([1.1, .75, .45, .25, .12, .05, .02, 0, 0, 0, 0]); dl = np.stack([.30*x0*np.ones(H.KN-1), .67+.74*c_, -.74+.67*c_], -1); dl /= np.linalg.norm(dl, axis=1)[:, None]
        for t in np.nonzero(w_[:, 0, 0, 0] > 0)[0]:
            D, P, r, R = body(F0+int(t)); w1 = .92*w_[t, 0, 0, 0]; sg = np.diff(N[t, i], axis=0); ln = np.linalg.norm(sg, axis=1, keepdims=True); q = sg/np.maximum(ln, 1e-6)*(1-w1)+dl@(R@D[K.IX["head"]]).T*w1; q *= ln/np.maximum(np.linalg.norm(q, axis=1, keepdims=True), 1e-6); N[t, i, 1:] = N[t, i, 0]+np.cumsum(q, 0)
    HV = H.tubes(S_, N).astype(np.float32); np.save(os.path.join(W_, "hero_hair.npy"), HV); np.save(os.path.join(W_, "hero_hair_nodes.npy"), N.astype(np.float32)); ST = H.strands(S_, N).astype(np.float32); np.save(os.path.join(W_, "hero_strands.npy"), ST); print("strands", ST.shape, np.isnan(ST).sum()); print("hair baked", HV.shape, "%.0fs" % (time.time()-t), "nan", np.isnan(HV).sum())
