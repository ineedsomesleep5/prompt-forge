"""SCREAM: clock, place and camera. Pure numpy (used by Blender and by the offline preview work/preview.py). World metres, z up, fjord at z = 0.
Match (frame 715) solved from the scan: pitch 15.94 down, yaw 28.70 right of the bridge, bridge slopes 5.49 deg down along +Y, eye 1.7 over the deck."""
import numpy as np
F0, F1 = 655, 935
MATCH, OPEN, POUR, TEAR, SILENCE, SCREAM2, X = 715, 745, 793, 829, 866, 888, 931
ZB = 25.; EYE = 1.7; SL = np.radians(5.49); YAW, PITCH = np.radians(28.70), np.radians(15.94)
EX = np.array([1., 0, 0]); D = np.array([0, np.cos(SL), -np.sin(SL)]); N = np.array([0, np.sin(SL), np.cos(SL)]); B0 = np.array([0, 0, ZB])
unit = lambda v: v/np.linalg.norm(v, axis=-1, keepdims=True)
def ease(x): x = np.clip(x, 0, 1); return x*x*x*(x*(6*x-15)+10)
def deck(s, x=0., h=0.): s = np.asarray(s, float)[..., None]; return B0+s*D+np.asarray(x)[..., None]*EX+np.asarray(h)[..., None]*N
def look(yaw, pitch):  # yaw to the right of +Y, pitch up, radians
    return np.array([np.sin(yaw)*np.cos(pitch), np.cos(yaw)*np.cos(pitch), np.sin(pitch)])
# the figure: head centre and mouth from the painting at 1.32 m
def ray(px, py):
    c = basis(look(YAW, -PITCH), np.array([0, 0, 1.])); S = 1.2/1630; return c[2]*-1+c[0]*(px-820)*S+c[1]*(1078-py)*S
def basis(fwd, up): f = unit(np.asarray(fwd, float)); r = unit(np.cross(f, up)); return np.stack([r, np.cross(r, f), -f])
FD = 1.32; EYEPOS = B0+N*EYE
HEAD = EYEPOS+ray(918, 1225)*FD; MOUTH = EYEPOS+ray(912, 1310)*FD
FFACE = unit(EYEPOS-HEAD)                                           # the figure looks at the lens
# ---------------------------------------------------------------- the corkscrew: smooth body rates (pitch, yaw, roll) integrated along the deck, so nothing can kink
DTHD = 220.                                                            # how far the camera still has to roll when it reaches the coil
S0, LE, R, CLIMB, TURNS = 50., 50., 11.5, 30., 2.7
AEL, AYAW = np.radians(52), np.radians(4); DTH = np.radians(DTHD); A = look(AYAW, AEL); ARC = np.hypot(2*np.pi*R, CLIMB)
RA, RB = (2*np.pi)**2*R/ARC**2, 2*np.pi*CLIMB/ARC**2                    # helix: pitch rate, roll rate (per metre)
def rot(v, k, t): return v*np.cos(t)+np.cross(k, v)*np.sin(t)+k*(k@v)*(1-np.cos(t))
def rail_table(c, ds=.1, full=True):
    n = int((LE+(TURNS*ARC if full else 0))/ds); T, U, P = D.copy(), N.copy(), deck(np.array([S0]))[0]; out = []
    for i in range(n+1):
        x = i*ds/LE; out.append((S0+i*ds, P, T, U)); k = float(ease(x)); q = np.clip(x, 0, 1); b1, b2 = np.sin(np.pi*q)**2, np.sin(np.pi*q)**2*np.sin(2*np.pi*q)
        w = np.array([RA*k+c[0]*b1, c[1]*b1+c[2]*b2, RB*k+c[3]*b1])/1.; X_ = np.cross(T, U); om = X_*w[0]+U*w[1]+T*w[2]; m = np.linalg.norm(om)
        if m > 1e-9: T, U = unit(rot(T, om/m, m*ds)), rot(U, om/m, m*ds)
        U = unit(U-T*(U@T)); P = P+T*ds
    return out
def _solve():
    import os; fn = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'work', 'coil.npy'); key = np.array([S0, LE, R, CLIMB, AEL, AYAW, DTH])
    try:
        z = np.load(fn)
        if np.allclose(z[:7], key): return z[7:]
    except OSError: pass
    from scipy.optimize import least_squares
    def res(c):
        *_, (s, P, T, U) = rail_table(c, .5, False); ax = unit(np.cross(T, U)*RA+T*RB); up = rot(unit(UPW-A*(UPW@A)), A, -DTH); return [*(ax-A)*6, *((U-up)*1.2), *(c*6)]
    best = min((least_squares(res, g) for g in ([0, 0, 0, 0], [.02, .03, 0, 0], [.02, -.03, 0, 0], [0, .03, .03, -.03])), key=lambda r: r.cost); np.save(fn, np.r_[key, best.x]); print('coil solved', best.cost, best.x); return best.x
UPW = np.array([0, 0, 1.]); CO = _solve(); _t = rail_table(CO); TS, TP, TT, TN = (np.array([q[i] for q in _t]) for i in range(4)); TX = np.cross(TT, TN); SEND = TS[-1]
_i = int(round(LE/.1)); C0 = TP[_i]+TN[_i]*R; A = unit(TX[_i]*RA+TT[_i]*RB); U = unit(TP[_i]-C0-A*((TP[_i]-C0)@A)); V = np.cross(A, U)
V = V if (V@TT[_i]) > 0 else -V                                        # radial(th) = cos th U + sin th V
def radial(th): return np.cos(th)*U+np.sin(th)*V
_u = unit(UPW-A*(UPW@A)); THUP = np.arctan2(-(_u@V), -(_u@U)) % (2*np.pi)      # coil angle at which the lens is upright again
def wind(s, f):
    """how far the piece of bridge at s has wound up at frame f: 0 straight .. 1 on the corkscrew. Tears loose at TEAR, runs along the bridge"""
    return ease((np.asarray(f, float)-(TEAR-9)-(np.asarray(s)-S0)*.075)/17)
def bridge(s, f, x=0., h=0.):
    s = np.atleast_1d(np.asarray(s, float)); w = wind(s, f)[:, None]*(s > S0)[:, None]; g = lambda A_: np.stack([np.interp(s, TS, A_[:, i]) for i in range(3)], 1)
    P = deck(s)*(1-w)+g(TP)*w; n = unit(N*(1-w)+g(TN)*w); r = unit(EX*(1-w)+g(TX)*w); t = unit(D*(1-w)+g(TT)*w); return P+x*r+h*n, t, n, r
# ---------------------------------------------------------------- the face landscape
HF = 160.; HPITCH, HLENS = np.radians(-42), 18.
CTOP = C0+A*(CLIMB*TURNS); HERO = CTOP+np.array([0, 15., 14.]); ZF = HERO[2]-HF; HF_FRAME = 876
HB = basis(look(0., HPITCH), np.array([0, 0, 1.]))
def face_ground(Xs, Ys):
    """screen point of the hero frame (x -.5..5, y down 0..1.25 in picture widths) -> point on the face's sea level"""
    k = 1.6*18/HLENS; d = HB[0]*((np.asarray(Xs)*k)[..., None])+HB[1]*(((.625-np.asarray(Ys))*k)[..., None])-HB[2]; t = -HF/d[..., 2]; return HERO+d*t[..., None]
MC = face_ground(np.array(0.), np.array(.845)); GS = 36.; GDEPTH = 90.; GATE = np.array([MC[0], MC[1]+1., ZF-GDEPTH])
def gdist(f): return GS*(.18+(1/(1.2*.25)-.18)*(max(0, X-f)/30)**1.35)
# ---------------------------------------------------------------- camera
def smooth(keys, f):
    """C1 Hermite through (frame, vector) keys"""
    K = [(k, np.atleast_1d(np.asarray(v, float))) for k, v in keys]; n = len(K); S = []
    for i in range(n):
        if i in (0, n-1): a, b = K[max(0, i-1)], K[min(n-1, i+1)]; S.append((b[1]-a[1])/(b[0]-a[0]))
        else: h0, h1 = K[i][0]-K[i-1][0], K[i+1][0]-K[i][0]; S.append(((K[i][1]-K[i-1][1])/h0*h1+(K[i+1][1]-K[i][1])/h1*h0)/(h0+h1))
    if f <= K[0][0]: return K[0][1]+S[0]*(f-K[0][0])
    if f >= K[-1][0]: return K[-1][1]+S[-1]*(f-K[-1][0])
    i = max(k for k in range(n) if K[k][0] <= f); h = K[i+1][0]-K[i][0]; u = (f-K[i][0])/h
    return (2*u**3-3*u*u+1)*K[i][1]+(u**3-2*u*u+u)*h*S[i]+(3*u*u-2*u**3)*K[i+1][1]+(u**3-u*u)*h*S[i+1]
def q_of(B):  # rotation matrix rows (right, up, back) -> quaternion
    m = B.T; t = np.trace(m)
    if t > 0: s = np.sqrt(t+1)*2; q = [s/4, (m[2, 1]-m[1, 2])/s, (m[0, 2]-m[2, 0])/s, (m[1, 0]-m[0, 1])/s]
    else:
        i = int(np.argmax(np.diag(m))); j, k = (i+1) % 3, (i+2) % 3; s = np.sqrt(max(1e-12, 1+m[i, i]-m[j, j]-m[k, k]))*2; q = [0]*4; q[0] = (m[k, j]-m[j, k])/s; q[i+1] = s/4; q[j+1] = (m[j, i]+m[i, j])/s; q[k+1] = (m[k, i]+m[i, k])/s
    return np.array(q)
def m_of(q): w, x, y, z = q/np.linalg.norm(q); return np.array([[1-2*(y*y+z*z), 2*(x*y-w*z), 2*(x*z+w*y)], [2*(x*y+w*z), 1-2*(x*x+z*z), 2*(y*z-w*x)], [2*(x*z-w*y), 2*(y*z+w*x), 1-2*(x*x+y*y)]]).T
def slerp(a, b, k):
    if a@b < 0: b = -b
    c = min(1, a@b); t = np.arccos(c); return b if t < 1e-6 else (np.sin((1-k)*t)*a+np.sin(k*t)*b)/np.sin(t)
UP = np.array([0, 0, 1.])
RIDE = [(822, 29.), (829, 42.5), (836, 62.), (843, 84.), (848, 100.)]   # s on the bridge while we ride it
THETA = [(848, 0.), (853, .25), (858, .52), (863, .79), (868, 1.0)]           # then turns round the axis of the coil, 1 = upright
AXU = [(848, 0.), (853, 6.6), (858, 21.), (863, 45.), (868, 75.), (873, 97.)]
RHO = [(848, 1.), (853, .86), (858, .42), (863, .08), (868, 0.), (873, 0.)]
def seg_race(f):                                                    # 655-745: along the bridge, the match, into the face
    s = smooth([(655, -62), (691, -21.), (700, -9.2), (707, -2.4), (712, -.32), (716, 0.), (722, .03)], f)[0] if f < 722 else .03
    h = smooth([(655, 1.0), (691, .95), (702, 1.35), (712, EYE), (722, EYE)], f)[0]; p = deck(np.array(s), np.array(0.), np.array(h))
    a = ease((f-694)/20); yaw = YAW*a; pit = np.radians(1.5)*(1-a)-PITCH*a; d = look(yaw, pit)
    k = ease((f-719)/27); q = MOUTH+FFACE*.42+np.array([-.02, 0, .035]); p = p*(1-k)+q*k; tgt = MOUTH+np.array([0, 0, .05]); d = unit(d*(1-k)+unit(tgt-p)*k); return p, basis(d, UP), 24.
def seg_back(f):                                                    # 745-822: blown back, the rings, over the head towards the pouring sky
    q = MOUTH+FFACE*.42+np.array([-.02, 0, .035])
    p = smooth([(745, q), (750, q+FFACE*.10), (760, deck(np.array(-2.4), np.array(-1.0), np.array(3.1))), (772, deck(np.array(-5.6), np.array(-1.8), np.array(6.0))), (784, deck(np.array(-6.6), np.array(-1.7), np.array(7.2))), (797, deck(np.array(-1.), np.array(-1.2), np.array(7.6))), (810, deck(np.array(13.), np.array(-.9), np.array(6.6))), (822, deck(np.array(30.), np.array(-.6), np.array(3.2)))], f)
    yp = smooth([(745, (0, 0)), (760, (24, -24)), (772, (23, -26)), (784, (22, -20)), (797, (17, 2)), (810, (12, 13)), (822, (6, 8))], f); d = look(*np.radians(yp))
    k = ease((f-746)/14); d0 = unit(MOUTH+np.array([0, 0, .05])-p) if f < 762 else d; d = unit(d0*(1-k)+d*k); return p, basis(d, UP), smooth([(745, 24), (760, 21), (784, 19), (810, 20), (822, 21)], f)[0]
def seg_ride(f):                                                    # 822-848: on the bridge, it lifts off under us
    s = smooth(RIDE, f)[0]; h = smooth([(822, 2.6), (832, 1.7), (840, 1.7), (848, 2.2)], f)[0]; P, t, n, r = bridge(np.array([s]), f, 0., h); Q, *_ = bridge(np.array([s+13.]), f, 0., 3.4); d = unit(Q[0]-P[0]); return P[0], basis(d, n[0]), smooth([(822, 21), (836, 18), (857, 17)], f)[0]
def seg_axis(f):                                                    # 848-868: round the axis, off the deck, up the middle and out of the top
    th = THUP*smooth(THETA, min(f, 868))[0]; u = smooth(AXU, f)[0]; ro = max(0, smooth(RHO, f)[0]); p = C0+A*u+radial(th)*(R-2.2)*ro
    k = ease((f-848)/7.); g = np.interp(u, [0, 40, 81], [24, 30, 30]); P0, t, n, r = bridge(np.array([S0+LE+u/CLIMB*ARC+13.]), f, 0., 3.4); d = unit(unit(P0[0]-p)*(1-k)+unit(C0+A*(u+g)-p)*k); return p, basis(d, -radial(th)), 17.
def seg_hero(f):                                                    # 866-889: silence
    p = HERO+smooth([(860, (0, -6, -6.5)), (868, (0, -1.6, -1.2)), (HF_FRAME, (0, 0, 0)), (890, (0, 3.2, -3.))], f); return p, HB, HLENS
def seg_dive(f):                                                    # 889-931: sucked into the mouth
    if f >= X-30: p = GATE+np.array([0, 0, gdist(min(f, X))-(max(0, f-X))*.6]); return p, basis(np.array([0, 0, -1.]), np.array([0, 1., 0])), 24.
    p1 = GATE+np.array([0, 0, gdist(X-30)]); v1 = np.array([0, 0, gdist(X-29)-gdist(X-30)]); p0 = HERO+np.array([0, 2.9, -2.7]); v0 = np.array([0, .25, -.25]); h = 13.; u = np.clip((f-888)/h, 0, 1)
    p = (2*u**3-3*u*u+1)*p0+(u**3-2*u*u+u)*h*v0+(3*u*u-2*u**3)*p1+(u**3-u*u)*h*v1; pit = np.radians(-42-48*ease((f-886)/15.)); return p, basis(look(0., pit), UP if pit > -1.55 else np.array([0, 1., 0])), HLENS+(24-HLENS)*ease((f-887)/13.)
SEG = [(seg_race, None), (seg_back, (745, 746)), (seg_ride, (816, 829)), (seg_axis, (846, 850)), (seg_hero, (858, 873)), (seg_dive, (888, 889))]
def raw(f):
    p, B, l = SEG[0][0](f); q = q_of(B)
    for g, (a, b) in SEG[1:]:
        k = float(ease((f-a)/(b-a)))
        if k <= 0: continue
        p2, B2, l2 = g(f); q2 = q_of(B2); p, q, l = p*(1-k)+p2*k, slerp(q, q2, k), l*(1-k)+l2*k
    return p, q/np.linalg.norm(q), l
def camera(sig=1.6):
    fr = np.arange(F0, F1+1); W = [raw(float(f)) for f in fr]; P = np.array([w[0] for w in W]); Q = [W[0][1]]; L = np.array([w[2] for w in W])
    for w in W[1:]: Q.append(w[1] if w[1]@Q[-1] >= 0 else -w[1])
    Q = np.array(Q); k = np.arange(-6, 7); out = []
    def wgt(f): return 0 if f >= X-30 else sig*min(1, (X-30-f)/8)     # exact on the gate
    for i, f in enumerate(fr):
        s = wgt(f)
        if s < .05: out.append((P[i], Q[i]/np.linalg.norm(Q[i]), L[i])); continue
        g = np.exp(-.5*(k/s)**2); g /= g.sum(); j = np.clip(i+k, 0, len(fr)-1); q = (Q[j]*g[:, None]).sum(0); out.append(((P[j]*g[:, None]).sum(0), q/np.linalg.norm(q), float((L[j]*g).sum())))
    return dict(zip(fr.tolist(), out))
if __name__ == "__main__":
    C = camera(); pr = None
    print('THUP', np.degrees(THUP), 'rates', RA, RB, CO, 'coil', SEND, 'arc/turn', ARC, 'top', CTOP.round(1), 'hero', HERO.round(1), 'ZF', round(ZF, 1), 'mouth', MC.round(1), 'gate', GATE.round(1), 'mouth fig', MOUTH.round(2))
    for f in range(F0, F1+1):
        p, q, l = C[f]
        if pr is not None and (f % 5 == 0 or 840 < f < 902): a = np.degrees(2*np.arccos(min(1, abs(q@pr[1])))); print(f, p.round(1), 'step %.2f turn %.1f lens %.1f fwd %s' % (np.linalg.norm(p-pr[0]), a, l, (-m_of(q)[2]).round(2)))
        pr = (p, q)
