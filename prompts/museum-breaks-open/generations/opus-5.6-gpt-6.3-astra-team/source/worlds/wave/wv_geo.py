"""WAVE geometry, plain python: works out every moving mesh and cloud of drops and saves it to data/<name>.npz. Blender only loads them.
python wv_geo.py            all, in parallel          python wv_geo.py claws1 flock      only these"""
import sys, os, time, subprocess, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); DATA = os.path.join(HERE, "data"); sys.path.insert(0, HERE)
from wv_num import *
from wv_cam import CAMK, campos, aimat
from wv_mount import fuji_h, dstate, MH, MR, DWAVE
FP0, F1 = 121, 420
def gf(nu, nv): i, j = np.meshgrid(np.arange(nu-1), np.arange(nv-1), indexing="ij"); a = i*nv+j; return np.stack([a, a+nv, a+nv+1, a+1], -1).reshape(-1, 4)
def st3(*a): return np.stack(np.broadcast_arrays(*a), -1).reshape(-1, 3)
def save(name, when=None, **k):
    if when is not None: k["when"] = np.array([when[0], when[1]-when[0] if len(when) > 1 else 1.])
    big = name in ("mount", "clawsD", "pool", "powderD", "burstD", "fuzzD"); Q = dict(K=32 if big else 1024, V=1024, p=32 if big else 512, off=64 if big else 1024, v0=16, t0=16, life=16, r=1024 if big else 8192, fc=256, foam=256, thin=256, ba=256, bc=1024, s=1024, w=1024)      # round to millimetres: the published file packs much smaller
    for a in k:
        if a in Q: k[a] = np.round(np.asarray(k[a], np.float64)*Q[a])/Q[a]
    p = os.path.join(DATA, name+".tmp.npz"); np.savez(p, **{a: (np.asarray(b, np.int32) if a in ("F",) else np.asarray(b, np.float32)) for a, b in k.items()}); os.replace(p, os.path.join(DATA, name+".npz"))
def load(name):
    with np.load(os.path.join(DATA, name+".npz")) as z: return {k: z[k] for k in z.files}        # closed at once: some files are written again
def arclen(P): d = np.linalg.norm(np.diff(P, axis=0), axis=-1); return np.concatenate([np.zeros((1,)+d.shape[1:]), np.cumsum(d, 0)])
# ---------------------------------------------------------------- set A
A0, A1, AST = 117, 267, 6; AF = np.arange(A0, A1+1, AST); AC = np.arange(117, 262, 9); AW = np.arange(117, 274, 13)
W1 = Breaker(curl=lambda t: np.interp(t, [117, 169, 236, 265], [.80, 1.0, 1.10, 1.16]), vx=3.0, f0=169)
W2 = Breaker(H=41, y0=72, x0=-63, near=25, far=26, bend=.2, seed=5, curl=lambda t: np.interp(t, [117, 169, 236, 265], [.85, 1.0, 1.05, 1.05]), vx=2., f0=169)
def foam_cover(u, y, br):
    cap = (.22*smooth(.33, .42, u)+.74*smooth(.42, .480, u))*(1-smooth(.500, .535, u)); back = .10*smooth(-.05, .10, u)*(u < .42); drip = .30*smooth(.50, .515, u)*(1-smooth(.52, .56, u)); face = .08*smooth(.52, .6, u); foot = .52*smooth(.80, .87, u)*(1-smooth(.92, 1., u)); return np.clip(np.maximum.reduce([cap, back, drip, face, foot]), 0, 1)
def bands(u, y, k=1.):
    """white stripes that run with the flow: where (in stripes) and how strong"""
    return y/(7.6*k)+.9*np.sin(u*5+y/(41.*k)), np.clip(.80*(1-smooth(.36, .44, u))+.62*smooth(.52, .56, u)*(1-.55*smooth(.70, .92, u)), 0, 1)
def thin_(U): return smooth(.40, .49, U)*(1-smooth(.56, .70, U))*.9
def breaker(name, br, nu, nv, ya, yb, frames=AF):
    U, Y = np.meshgrid(np.linspace(0, 1, nu), np.linspace(ya, yb, nv), indexing="ij"); K = np.stack([br.P(U, Y, t) for t in frames]); s = arclen(K[len(K)//2]); save(name, when=frames, K=K.reshape(len(K), -1, 3), F=gf(nu, nv), fc=st3(Y, s, 0.), foam=(foam_cover(U, Y, br)*(1-.42*smooth(-18, -55, Y-br.y0)*(U > .40)*(U < .56))).ravel(), thin=thin_(U).ravel(), bc=bands(U, Y, br.H/131.)[0].ravel(), ba=bands(U, Y)[1].ravel())
def g_W1(): breaker("W1", W1, 640, 640, -10, 230, AW)
def g_W2(): breaker("W2", W2, 360, 360, 30, 130, AW)
AIMS = np.array([(262, 92), (300, 100), (338, 118), (372, 134), (392, 168), (428, 186), (462, 212), (488, 244), (497, 282), (478, 318), (462, 350), (428, 330), (402, 300), (368, 292), (345, 268)], float)    # where the painting's big hooks end, in 636 x 795 pixels
def aimed(br, t=169, n=60000, seed=8):
    """big hooks whose tips end where Hokusai's do: many random ones, the best for every place"""
    R = np.random.default_rng(seed); H = np.stack([R.uniform(.36, .507, n), br.y0+R.uniform(-26, 18, n), R.uniform(11, 34, n), R.uniform(-.7, 1., n), R.uniform(-.5, .5, n), R.uniform(1.9, 2.7, n), R.uniform(1.5, 2.2, n)], -1); C = Claws(br, [(.4, 5., 1, .5)], br.y0, br.y0+1, seed=1, heroes=H, kids=()); p = C.curves(t, (1,), (18,))[0][0][1:]; ax = cam_axes(MATCH["yaw"], MATCH["pitch"]); q = np.stack([project(p[:, j], MATCH["C"], ax)[0]*[636, 795] for j in range(18)], 1)
    ln = np.linalg.norm(np.diff(q, axis=1), axis=-1).sum(1); e = q[:, -1]-q[:, -4]; e = e/np.linalg.norm(e, axis=1, keepdims=True); top = q[..., 1].min(1); out = []
    for i, a in enumerate(AIMS):
        d = np.linalg.norm(q[:, -1]-a, axis=1); c = d*1.5+np.abs(ln-np.interp(i, [0, 4, 9, 14], [62, 85, 105, 60]))*.35+30*np.clip(.2-e[:, 1], 0, 2)+18*np.clip(e[:, 0], 0, 1)+.6*np.maximum(0, a[1]-28-top)+sum(14*np.exp(-np.linalg.norm(q[:, 6]-q[j, 6], axis=1)/14) for j in out); out.append(int(np.argmin(c)))
    return H[out]
def direct(cl, t=169):
    """puts the claws in order as the lens sees them at the match: flat scales on the back, short over the dark hollow, long and free on the right"""
    q = cl.lv[0]; hero = np.zeros(len(q["L"]), bool); hero[len(hero)-cl.nh:] = True; ax = cam_axes(MATCH["yaw"], MATCH["pitch"]); back = (cl.u < .43) & ~hero; k = np.where(back, np.interp(cl.u, [.29, .36, .43], [.30, .42, .70]), 1.); q["up"][back] *= .45; k0 = k.copy()
    for _ in range(3):
        L0 = q["L"].copy(); q["L"] = L0*k; p = cl.curves(t, (1, 1, 1, 1), (18, 12, 8, 6))[0][0]; q["L"] = L0; a = project(p[:, 0], MATCH["C"], ax)[0]*[636, 795]; b = np.stack([project(p[:, j], MATCH["C"], ax)[0]*[636, 795] for j in (6, 9, 12, 15, 17)]); hang = np.max(b[..., 1], 0)-a[:, 1]; hol = (a[:, 0] < 330) & ~hero & ~back; k = np.where(hol, np.clip(k*np.clip(30/np.maximum(hang, 1), .3, 1.15), .16, 1.), k)
    f = k; q["L"] = q["L"]*f; q["r"] = q["r"]*f
    for L in cl.lv[1:]: f = f[L["par"]]; L["L"] = L["L"]*f; L["r"] = L["r"]*f
C1 = Claws(W1, ROWS, W1.y0-74, W1.y0+26, seed=3, heroes=aimed(W1), kids=(4, 3, 2), kscale=(.50, .50, .55)); direct(C1); TS = [np.random.default_rng(40+l).uniform(0, 9, len(L["L"])) for l, L in enumerate(C1.lv)]
grow1 = lambda t: [np.interp(t, *k) for k in (([117, 169, 200, 232, 265], [.78, 1.0, .95, .62, .6]), ([117, 169, 198, 226, 265], [.70, 1.0, .95, .66, .6]), ([117, 169, 200, 230, 265], [.60, .90, .9, .7, .7]), ([117, 200, 232, 265], [0., .06, 1.0, 1.0]))]
aim1 = lambda t: (campos(232), float(.10*smooth(192, 230, t)))
diss = lambda t, l, s, i: 1-smooth(0, 1, (t-231-TS[l][i])/8.-(1-s)*.9+(3-l)*-.16)*.999
class Hand(Claws):
    """ONE claw like a hand: five big fingers of water come down from the crest at the top left and close round the lens; between them, far away, Fuji"""
    def __init__(s, f=231, seed=71):
        y = np.array([74., 86., 97., 107., 117.]); n = len(y); super().__init__(W1, [(.5, 40., n, 0.)], 60, 120, seed=seed, kids=(7, 3), kscale=(.085, .55)); s.y = y; s.u = np.full(n, .499); c = campos(f); d = nrm(aimat(f)-c); r = nrm(np.cross(d, [0, 0, 1.])); u = np.cross(r, d); s.c, s.d, s.r, s.up_ = c, d, r, u
        P = lambda D, x, z: c+d*D+r*x+u*z                       # D metres in front of the lens, x right, z up
        #       from the crest ............................ over the picture ........................ the tip closes
        s.ctl = np.stack([np.stack([P(40, -23, 17), P(29, -18.5, 3), P(24, -12.5, -8.5), P(21.5, -5.6, -11.2), P(20.5, -1.8, -8.4)]),        # thumb, left side and below
                          np.stack([P(44, -23, 27), P(31, -15.5, 14), P(24, -8.8, 7.6), P(21, -4.9, 2.6), P(20, -3.4, .2)]),
                          np.stack([P(46, -17, 33), P(33, -7, 21), P(24.5, -1.4, 13.2), P(20.5, .9, 7.2), P(19.8, .7, 4.2)]),                    # middle finger, over the top
                          np.stack([P(47, -9, 36), P(34, 5, 23.5), P(25, 8.6, 13.4), P(20.5, 7.4, 6.2), P(19.8, 5.2, 3.4)]),
                          np.stack([P(48, 0, 38), P(35, 15, 23), P(26, 16.4, 9.5), P(21, 12.2, .6), P(20.2, 8.2, -2.6)])])                      # little finger, down the right side
        s.rad = np.array([2.7, 2.9, 3.2, 3.0, 2.5]); s.del_ = np.array([7., 3., 0., 2., 5.]); q = s.lv[1]; q["L"] = np.clip(q["L"], 1.5, 4.5); q["r"] = .13*q["L"]; q["at"] = np.clip(.45+.5*(np.arange(len(q["L"])) % 7)/7., .4, .93); q = s.lv[2]; q["L"] = np.clip(q["L"], .6, 2.4); q["r"] = .13*q["L"]
    def g(s, t): return np.clip((t-184-s.del_)/(226-184), 0, 1)
    def spl(s, t, m):
        a, tu, ty, n = W1.frame(s.u, s.y, t); K = np.concatenate([np.stack([a-tu*4, a+tu*9+np.array([0, 0, 2.])], 1), s.ctl], 1); kn = np.array([0, .13, .38, .60, .78, .91, 1.]); gg = s.g(t); gg = gg*gg*(3-2*gg)*.97+.03*(gg > 0); P = np.zeros((len(a), m, 3)); fine = np.linspace(0, 1, 200)
        for i in range(len(a)): c = catmull(kn, K[i], fine); c = c+(.8*np.stack([vnoise(np.stack([fine*5+i*7.3, 0*fine+t/36., 0*fine+q], -1), 131) for q in range(3)], -1))*np.minimum(fine*3, 1)[:, None]; c = c+(2.6*np.stack([vnoise(np.stack([fine*4.2+i*5.1, 0*fine+t/60., 0*fine+q], -1), 135) for q in range(3)], -1))*np.sin(np.pi*np.clip(fine/.66, 0, 1))[:, None]; ar = np.r_[0, np.cumsum(np.linalg.norm(np.diff(c, axis=0), axis=1))]; ar /= ar[-1]; q = np.linspace(0, max(gg[i], 1e-3), m); P[i] = np.stack([np.interp(q, ar, c[:, k]) for k in range(3)], -1)
        T = nrm(np.gradient(P, axis=1)+1e-9); mid = s.c+s.d*19-P; G = nrm(np.gradient(T, axis=1)*m/12.+nrm(mid)); G = nrm(G-T*np.sum(G*T, -1, keepdims=True)); S = np.linspace(0, 1, m)[None]; return P, T, G, (s.rad*np.minimum(gg*2.4, 1))[:, None]*(1-S**3.4)**.8*(1.12-.38*S)*(1+.95*(1-smooth(.05, .42, S))+.13*np.exp(-((S-.52)/.05)**2)+.12*np.exp(-((S-.76)/.04)**2))+1e-3
def fingers(cv, nw=104):
    """solid water: round body with ridges that run with the flow, knuckles, a thin crest on the outside. verts, quads, s, angle (mirrored), finger"""
    p, T, G, r = cv; n, m = r.shape; B = np.cross(T, G); s = np.linspace(0, 1, m)[None, :, None]; a = np.linspace(-np.pi, np.pi, nw)[None, None, :]; i = np.arange(n)[:, None, None]; ca, sa = np.cos(a), np.sin(a)
    q = np.stack(np.broadcast_arrays(ca*1.5+i*5.3, sa*1.5+s*1.3, s*3.6+i), -1); q2 = np.stack(np.broadcast_arrays(ca*4.2+i*5.3, sa*4.2, s*7.+i), -1); q3 = np.stack(np.broadcast_arrays(ca*9+i*5.3, sa*9, s*15.+i), -1)
    f = 1+.20*vnoise(q, 171)+.15*(1-2*np.abs(vnoise(q2, 172)))+.055*(1-2*np.abs(vnoise(q3, 173)))+.30*(1-smooth(.56, .80, s))*(vnoise(np.stack(np.broadcast_arrays(ca*.9+i*3.1, sa*.9, s*17.+i*2), -1), 176)+.7*vnoise(np.stack(np.broadcast_arrays(ca*2.+i*3.1, sa*2., s*44.+i*2), -1), 177))+.42*np.exp(-((np.abs(a)-np.pi)/.30)**2)*(1+.7*vnoise(np.stack(np.broadcast_arrays(s*26., i*3., 0*a), -1), 174)); v = p[:, :, None]+(r[..., None]*f*ca)[..., None]*G[:, :, None]+(r[..., None]*f*sa*.88)[..., None]*B[:, :, None]
    g = gf(m, nw); F = (np.arange(n)[:, None, None]*m*nw+g[None]).reshape(-1, 4); ex = lambda x: np.broadcast_to(x, (n, m, nw)).ravel(); return v.reshape(-1, 3), F, ex(s), ex(np.abs(a)), ex(i)
def webs(cv, ns=90, nw=50):
    """skin of water between neighbouring fingers, with a hollow free edge"""
    p, T, G, r = cv; n, m = r.shape; V = []; w = np.linspace(0, 1, nw)[None]; top = .40+.24*np.abs(2*w-1)**2.2; sg = np.linspace(0, 1, ns)[:, None]*top; j = sg*(m-1)
    for i in range(n-1):
        P = lambda A: np.stack([np.interp(j, np.arange(m), A[:, k]) for k in range(3)], -1); a, b = P(p[i]), P(p[i+1]); g = P(.5*(G[i]+G[i+1])); d = np.linalg.norm(b-a, axis=-1); sag = -.16*d*np.sin(np.pi*w)*(1+.6*vnoise(np.stack(np.broadcast_arrays(w*3+i*7, sg*9., 0*w), -1), 181)); V.append(a*(1-w)[..., None]+b*w[..., None]+g*sag[..., None])
    N = n-1; f = gf(ns, nw); ex = lambda x: np.broadcast_to(x, (N, ns, nw)).ravel(); return np.stack(V).reshape(-1, 3), (np.arange(N)[:, None, None]*ns*nw+f[None]).reshape(-1, 4), ex(np.linspace(0, 1, ns)[:, None]), ex(w), ex(np.arange(N)[:, None, None])
CH = Hand(); TH = [np.random.default_rng(140+l).uniform(0, 4, len(L["L"])) for l, L in enumerate(CH.lv)]
growH = lambda t: (1., np.interp(t, [200, 228], [0, 1.1]), np.interp(t, [206, 230], [0, 1.1]))
dissH = lambda t, l, s, i: 1-smooth(0, 1, (t-234-TH[l][i])/7.-(1-s)*1.0+(2-l)*-.12)*.999
ROW2 = [(.33, 3.4, 12, .8), (.39, 4.2, 16, .8), (.44, 5.0, 18, .75), (.480, 6.0, 20, .6), (.503, 5.2, 18, .05)]
C2 = Claws(W2, ROW2, 44, 98, seed=9)
def rings(cv, nth):
    """which ring of the strands every vertex belongs to"""
    out, o = [], 0
    for (p, _, _, r), k in zip(cv, nth): m = r.size; out.append(o+np.arange(m*k)//k); o += m
    return np.concatenate(out)
def compact(name, *fz):
    """the strands are never seen, they only carry drops: one point per ring is enough. rewrites <name> and the drops bound to it"""
    d = load(name); g = d["ring"].astype(int); n = g.max()+1; w = np.bincount(g, minlength=n); K = d["K"]; C = np.stack([np.stack([np.bincount(g, k[:, i], n)/w for i in range(3)], -1) for k in K]); j = len(K)//2; wh = d["when"]
    for f in fz: q = dict(load(f)); v = q["vi"].astype(int); q["off"] = q["off"]+K[j][v]-C[j][g[v]]; q["vi"] = g[v]; save(f, **q)
    save(name, when=(wh[0], wh[0]+wh[1]), K=C, F=np.array([[0, 1, 2, 3]])); print("   ", name, "compact", K.shape[1], "->", n)
def claws(name, cl, grow, ns, nth, aim=None, dis=None, seed=0, frames=AF, fl=None, sheet=True, when=None):
    K, S = [], []
    for t in frames:
        cv = cl.curves(t, grow(t), ns, aim(t) if aim else None)
        if dis: cv = [(p, T_, G, r*dis(t, l, np.linspace(0, 1, r.shape[1])[None, :], np.arange(r.shape[0])[:, None])) for l, (p, T_, G, r) in enumerate(cv)]
        q = strands(cv, seed=seed); V, F, s, lv, idd = tubes(q, nth, seed=seed); K.append(V)
        if sheet: RV, RF, rs, rw, rid = ribbons(cv[:2], seed=seed, hole=9., prong=False); S.append(RV)
    fc = np.concatenate([st3(np.arange(k)/k*6.*r.max(1)[:, None, None]+np.arange(r.shape[0])[:, None, None]*3.7, np.linspace(0, 1, r.shape[1])[None, :, None]*np.linalg.norm(np.diff(p, axis=1), axis=-1).sum(1)[:, None, None], 0.) for (p, _, _, r), k in zip(q, nth)])
    K = np.stack(K) if fl is None else np.stack(K)*fl[0]+fl[1]; save(name, when=when or frames, K=K, F=F, fc=fc, s=s, ring=rings(q, nth))
    if sheet: S = np.stack(S) if fl is None else np.stack(S)*fl[0]+fl[1]; save(name+"_sheet", when=when or frames, K=S, F=RF, fc=np.stack([rw*1.6+rid*2.7, rs*np.where(rid < 1000, 12., 6.), 0*rs], -1), s=rs, w=rw)
    print("  ", name, "strands", K.shape, "sheet", S.shape if sheet else None)
def g_claws1(): claws("claws1", C1, grow1, (22, 12, 8, 6), (4, 3, 3, 3), aim1, diss, frames=AC)
HF = np.arange(180, 258, 3)
def dissK(t, l, s, i): return dissH(t, l, s, i)*(np.interp(s, [0, .80, .97, 1], [.02, .02, 1.5, 1.5]) if l == 0 else 1)
def g_hand():
    claws("hand", CH, growH, (150, 18, 10), (4, 4, 3), None, dissK, seed=5, frames=HF, sheet=False); K, Q = [], []
    for t in HF:
        cv = CH.curves(t, growH(t), (150, 18, 10))[0]; V, F, s, a, i = fingers(cv); K.append(V); W, WF, ws, ww, wi = webs(cv); Q.append(W)
    n = vnoise(np.stack([a*2.+i*7, s*9., 0*s], -1), 175); save("handbody", when=HF, K=np.stack(K), F=F, fc=np.stack([a*np.interp(s, [0, .2, .45, .8, 1], [6, 5, 3., 2.4, 1.2])+i*13.7, s*62., 0*s], -1), s=s, foam=np.clip(.10+.95*smooth(.70, .99, s)+.34*smooth(2.5, 3.0, a)+.16*n, 0, .97), thin=np.clip(.40+.35*n+.30*smooth(.4, .9, s), .05, .9), bc=a*1.75+i*.37+.22*np.sin(s*9+i), ba=.92*(1-smooth(.72, .95, s)))
    save("handweb", when=HF, K=np.stack(Q), F=WF, fc=np.stack([ww*13.+wi*17.3, ws*30., 0*ws], -1), s=ws, w=np.clip(np.abs(2*ww-1)-.5, 0, 1)*0)
    fuzz("fuzzH", "hand", 110000, .20, .008, .045, 2.2, 21); R = np.random.default_rng(23); m = 900000; vi = R.integers(0, len(s), m); keep = R.random(m) < .015+.50*smooth(.80, 1., s[vi])+.10*smooth(2.7, 3.1, a[vi])+.13*(s[vi] < .66); vi = vi[keep]; of_ = R.normal(0, .16, (len(vi), 3))*(np.abs(R.normal(0, 1, len(vi)))**1.6*(.6+2.4*np.maximum(smooth(.75, 1., s[vi]), .8*(s[vi] < .66))))[:, None]; of_[:, 2] -= np.abs(R.normal(0, .55, len(vi)))**1.4*(s[vi] < .66); save("fuzzS", vi=vi, off=of_, r=powr(R, len(vi), .008, .06))
    beads()
def beads():
    """from 235 on the strands of the hand break up into short drops that drift apart (keys from 237 on), instead of hanging as cords when the body has torn"""
    d = load("hand"); K = d["K"].astype(float); g = d["ring"].astype(int); nr = g.max()+1; cnt = np.bincount(g, minlength=nr); sr = np.bincount(g, d["s"], nr)/cnt; lev0 = np.bincount(g, np.arange(len(g)) < 5*18*150*4, nr) > 0
    st = np.cumsum(np.concatenate([[1], (np.diff(sr) < 0)*1]))-1; first = np.searchsorted(st, np.arange(st[-1]+1)); j = np.arange(nr)-first[st]; R = np.random.default_rng(171); m = np.where(lev0, 5, 3); ph = (j+R.integers(0, 5, st[-1]+1)[st])/m; bead = first[st]+np.floor(ph).astype(int); v = R.normal(0, 1, (nr+9, 3))[bead]*3.2; jit = R.uniform(-.8, .8, st[-1]+1)[st]; pr = np.sin(np.pi*np.round((ph % 1)*m)/(m-1)).clip(0)**.6
    for k in range(len(HF)):
        t = HF[k]
        if t < 237: continue
        amp = np.where(lev0, np.interp(t+jit, [234, 237, 240], [1, .45, 0])*(sr > .79)*(t < 240), np.interp(t+jit, [234, 237, 240], [1, .6, 0])*(t < 240)); fac = amp*pr; C = np.stack([np.bincount(g, K[k][:, a], nr)/cnt for a in range(3)], -1); K[k] = C[g]+(K[k]-C[g])*fac[g][:, None]+v[g]*(t-234)/30.
    wh = d["when"]; d.pop("when"); d["K"] = K; save("hand", when=(wh[0], wh[0]+wh[1]), **d)
    F = d["F"].astype(int); b = bead[g][F]; ok = (b == b[:, :1]).all(1) & ~(lev0[g][F] & (sr[g][F] < .79)).any(1); d["F"] = F[ok]; save("hand2", when=(wh[0], wh[0]+wh[1]), **d); print("    hand2: faces kept", ok.mean().round(2))      # 237..239: without the pieces between two drops, which would be drawn out into needles
def g_claws2(): claws("claws2", C2, lambda t: (1, .9, .8), (14, 8, 6), (4, 3, 3), seed=3, frames=AC)
def seaA(x, y, t):
    s = t/30.; h = 3.2+1.5*np.sin(x*.055+y*.022-s*.75)+1.2*np.sin(-x*.031+y*.062-s*.62+1.)+1.0*fbm(np.stack(np.broadcast_arrays(x/21-s*.12, y/17, s*.10), -1), 4, 3)
    b = lambda cx, cy, rx, ry, a: a*np.exp(-(((x-cx)/rx)**2+((y-cy)/ry)**2)); r = np.hypot((x+27)*1.0, (y-41)*.85); h = h+19.5*np.exp(-np.maximum(np.sqrt(r*r+3)-1.7, 0)/12.)*(1-.55*smooth(-22, -8, x)); return h+b(66, 78, 34, 60, 24)+b(6, 64, 26, 13, 4.2)+b(-2, 25, 22, 8, .8)-b(-2, 42, 18, 9, 3.4)
def grid_ns(a, b, c, w, n): q = np.linspace(-1, 1, n); s = np.sinh(q*3.2)/np.sinh(3.2); return np.where(s < 0, c+(c-a)*s*(1-w)+(c-a)*w*q, c+(b-c)*s*(1-w)+(b-c)*w*q)
def g_seaA():
    gx = grid_ns(-420, 520, -2, .22, 640); gy = grid_ns(-120, 1500, 40, .10, 720); X, Y = np.meshgrid(gx, gy, indexing="ij"); K = np.stack([st3(X, Y, seaA(X, Y, t)*np.clip(1.35-np.hypot(X, Y-60)/1500, 0, 1)) for t in np.arange(A0, A1+1, 10)]); rp = np.hypot(X+27, (Y-41)*.85)
    cov = np.clip(.13+.72*np.exp(-(rp/7.5)**2)+.10*np.exp(-(rp/36)**2)+.55*smooth(-22, -44, X)*(Y > 20)*(Y < 200)+.12*vnoise(st3(X/38, Y/38, 0.), 77).reshape(X.shape), 0, .97); save("seaA", K=K, F=gf(640, 720), fc=st3(X, Y, 0.), foam=cov.ravel(), thin=(.5*np.exp(-(rp/9)**2)).ravel(), bc=((np.arctan2(Y-41, X+27)/(2*np.pi))*15+.55*np.log(rp+3)*np.sign(X+27.01)+.35*vnoise(st3(X/26, Y/26, 0.), 78).reshape(X.shape)).ravel(), ba=(.80*np.exp(-(rp/58)**2)*smooth(3, 10, rp)).ravel())
    bf = np.arange(118, 266, 3); save("boats", f=bf, b1=seaA(-1.8+0.*bf, 23.5+0.*bf, bf), b2=seaA(3+0.*bf, 63+0.*bf, bf))
NB, NP = 12000, 16; BF = np.arange(222, 324, 2)
def g_flock():
    R = np.random.default_rng(11); cv = C1.curves(228, grow1(228), (18, 12, 8, 6), aim1(228)); L = R.choice(4, NB, p=[.2, .3, .3, .2]); p0 = np.zeros((NB, 3)); d0 = np.zeros((NB, 3)); ts = np.zeros(NB)
    for l in range(4):
        k = np.where(L == l)[0]; i = R.integers(0, cv[l][0].shape[0], len(k)); s = R.random(len(k))**.6; j = np.minimum((s*(cv[l][0].shape[1]-1)).astype(int), cv[l][0].shape[1]-2); p0[k] = cv[l][0][i, j]+R.normal(0, .5, (len(k), 3)); d0[k] = cv[l][1][i, j]; ts[k] = 230+TS[l][i]+(1-s)*7+(3-l)*1.3
    cv = CH.curves(232, growH(232), (150, 18, 10)); hh = R.random(NB) < .50; L = np.where(hh, np.minimum(L, 2), L); L = np.where(hh & (R.random(NB) < .6), 0, L)
    for l in range(3): k = np.where((L == l) & hh)[0]; i = R.integers(0, cv[l][0].shape[0], len(k)); s = R.random(len(k)); j = np.minimum((s*(cv[l][0].shape[1]-1)).astype(int), cv[l][0].shape[1]-2); p0[k] = cv[l][0][i, j]+nrm(R.normal(0, 1, (len(k), 3)))*(1.05*cv[l][3][i, j]+.2)[:, None]+R.normal(0, 1.7, (len(k), 3)); d0[k] = cv[l][1][i, j]; ts[k] = 233+TH[l][i]+(1-s)*7.+(2-l)*.8
    c = np.array([-24., 104., 92.]); ax = nrm(np.array([.25, -.35, 1.])); pos = p0.copy(); vel = d0*9+np.array([5., -3., 2.]); out = []; spd = R.uniform(30, 52, NB); rad = R.uniform(18, 78, NB); hz = R.normal(6, 13, NB)
    esc = np.arange(NB) < 340; lead = R.uniform(5, 17, NB); a_ = R.uniform(0, 6.283, NB); rr_ = 3.6+9.5*R.random(NB)**.7; ofs = np.stack([np.cos(a_)*rr_, R.normal(0, 3, NB), np.sin(a_)*rr_*.8], -1); CF = np.stack([campos(f) for f in np.arange(200, 360)])
    for t in np.arange(BF[0], BF[-1]+1):
        if (t-BF[0]) % 2 == 0: out.append(pos.copy())
        on = (t >= ts)[:, None]; d = pos-c; h = d@ax; rr = d-h[:, None]*ax; rn = np.linalg.norm(rr, axis=1); tang = np.cross(ax, nrm(rr)); want = tang*spd[:, None]+nrm(rr)*((rad-rn)*.8)[:, None]+ax*((hz-h)*.8)[:, None]+9*np.stack([vnoise(pos/14+t*.02, 90+q) for q in range(3)], -1)
        if t > 236: q_ = np.clip(t+lead-200, 0, 158); i_ = q_.astype(int); aim = CF[i_]*(1-(q_-i_))[:, None]+CF[i_+1]*(q_-i_)[:, None]+ofs; aim[:, 2] = np.maximum(aim[:, 2], 5); w_ = (esc*smooth(236, 246, t))[:, None]; want = want*(1-w_)+((aim-pos)*4.5)*w_
        away = pos-campos(t); dist = np.linalg.norm(away, axis=1); want += nrm(away)*(60*np.exp(-(dist/6)**2))[:, None]; vel = vel+(want-vel)*(.10+.16*esc[:, None])*on; vel = np.where(on, vel, d0*3); pos = pos+vel/30*on
    K = np.stack(out); H_ = np.array([1.6, 418.5, 27.2]); pth = np.array([campos(f) for f in np.arange(318, 360, .5)]); e = K[-1]; y = np.clip(e[:, 1], 380, 418.5); axp = np.stack([np.interp(y, [368, 384, 404, 418.5], [2, 1, .5, 1.6]), y, np.interp(y, [368, 384, 404, 418.5], [20, 22, 25, 27.2])], -1); dv = e-axp; rho = np.hypot(dv[:, 0], dv[:, 2]); near = (e[:, 1] > 366) & (e[:, 1] < 432); need = np.interp(y, [380, 418.5], [3., 10.]); push = nrm(np.stack([dv[:, 0], 0*rho, dv[:, 2]], -1)+1e-3)*(np.maximum(need-rho, 0)*near)[:, None]
    K = K+push[None]*smooth(288, 322, BF.astype(float))[:, None, None]
    for j, t in enumerate(BF): d = K[j]-campos(t); r = np.linalg.norm(d, axis=1, keepdims=True); K[j] = campos(t)+d/np.maximum(r, 1e-3)*(r**4+5.4**4)**.25
    save("flock", K=K, ts=ts, ph=R.random(NB)*NP, sz=R.uniform(.75, 1.25, NB))
# ---------------------------------------------------------------- spray of set A (needs claws1, claws2)
def powr(R, n, a, b, p=2.4): u = R.random(n); return (a**(1-p)+u*(b**(1-p)-a**(1-p)))**(1/(1-p))
def around(V, F, n, R, spread, tip=None, s=None):
    w = np.ones(len(V)) if tip is None else .15+np.asarray(s)**tip; w = np.cumsum(w); vi = np.minimum(np.searchsorted(w, R.random(n)*w[-1]), len(V)-1); a, b, c = V[F[:, 0]], V[F[:, 1]], V[F[:, 2]]; fn = np.cross(b-a, c-a); N_ = np.stack([sum(np.bincount(F[:, i], fn[:, k], len(V)) for i in range(4)) for k in range(3)], -1); N_ = nrm(N_); return vi, N_[vi]*(np.abs(R.normal(0, 1, n))**1.6*spread)[:, None]+R.normal(0, .35*spread, (n, 3))
def fuzz(name, src, n, spread, r0, r1, tip=None, seed=1): R = np.random.default_rng(seed); d = load(src); K = d["K"]; vi, off = around(K[len(K)//2], d["F"], n, R, spread, tip, d["s"]); save(name, vi=vi, off=off, r=powr(R, n, r0, r1))
def line(name, src, nu, nv, n, where, spread, ys, seed=3, r0=.011, r1=.08):
    """a torn line of foam on a surface: drops bound to src where where(U, Y) is high, uneven along the crest"""
    R = np.random.default_rng(seed); d = load(src); K = d["K"]; V = K[len(K)//2].reshape(nu, nv, 3); U, Y = np.meshgrid(np.linspace(0, 1, nu), np.arange(nv), indexing="ij"); y = d["fc"].reshape(nu, nv, 3)[..., 0]; no = vnoise(np.stack([y/ys, U*14, 0*U], -1), 221)+.7*vnoise(np.stack([y/(ys*.3), U*40, 0*U], -1), 222)+.4*vnoise(np.stack([y/(ys*.1), U*90, 0*U], -1), 223); h = smooth(-.12, .55, no); w = (where(U, y)*h).ravel(); c = np.cumsum(w); vi = np.minimum(np.searchsorted(c, R.random(n)*c[-1]), nu*nv-1); N = nrm(np.cross(np.gradient(V, axis=0), np.gradient(V, axis=1))).reshape(-1, 3)
    if N[nu//3*nv+nv//2, 2] < 0: N = -N
    q = np.abs(R.normal(0, 1, n))**1.5*spread*(.35+1.1*h.ravel()[vi]); save(name, vi=vi, off=N[vi]*q[:, None]+R.normal(0, .28*spread, (n, 3)), r=powr(R, n, r0, r1))
def g_spray():
    if "ring" not in load("claws1"): g_claws1()
    if "ring" not in load("claws2"): g_claws2()
    line("fuzzL", "W1", 640, 640, 420000, lambda U, Y: np.exp(-((U-.503)/.010)**2)*(Y > 40)*(Y < 175), .75, 12.)
    fuzz("fuzz1", "claws1", 2300000, .42, .010, .060, .8); fuzz("fuzz2", "claws2", 420000, .22, .007, .035); R = np.random.default_rng(77); d = load("claws1"); V = d["K"][6]
    n = 380000; vi, off = around(V, d["F"], n, R, .8, 1.5, d["s"]); save("fall", p=V[vi]+off, v0=np.stack([R.normal(5, 4, n), R.normal(-1, 3, n), R.normal(-1, 3.5, n)], -1), t0=R.uniform(0, 120, n), life=R.uniform(70, 125, n), r=powr(R, n, .012, .075))
    compact("claws1", "fuzz1"); compact("claws2", "fuzz2"); n = 700000; a, tu, ty, nn = W1.frame(R.uniform(.20, .40, n), R.normal(W1.y0-8, 34, n), 169); save("plume", p=a+nn*.3, v0=nn*np.abs(R.normal(7, 5, n))[:, None]+np.stack([R.normal(-4, 5, n), R.normal(0, 4, n), R.normal(2, 3, n)], -1)+9*np.stack([vnoise(a/9., 81+q) for q in range(3)], -1), t0=R.uniform(0, 90, n), life=R.uniform(50, 100, n), r=powr(R, n, .010, .06, 2.8))
# ---------------------------------------------------------------- set B: the barrel
BAR = np.array([(0, 66, -4.), (.09, 36, .4), (.17, 14, 1.2), (.25, -5, 5), (.33, -19, 13), (.41, -27, 25), (.49, -26, 37), (.57, -17, 47), (.65, -3, 51.5), (.73, 11, 49), (.80, 22, 41), (.86, 28, 31.5), (.91, 31, 24)], float)
def barrel(q, y, t):
    q, y = np.broadcast_arrays(np.asarray(q, float), np.asarray(y, float)); p = catmull(BAR[:, 0], BAR[:, 1:], q); s = (t-262)/30.; w = np.stack([y/26-s*.9, q*5-s*.7, 0*y+s*.25], -1); r = 1+.045*vnoise(w, 61)+.02*vnoise(w*2.7, 62); ang = .10*np.sin(y*.013+s*.6); cx, cz = 1., 24.
    x, z = (p[..., 0]-cx)*r, (p[..., 1]-cz)*r; x, z = cx+x*np.cos(ang)-z*np.sin(ang)*(q > .2), cz+z*np.cos(ang); lip = smooth(.80, .91, q); z = np.maximum(z, np.where(q < .09, -5., -1.))+lip*3.4*vnoise(np.stack([y/7., 0*y+s*.5, 0*y], -1), 64)+lip*1.7*vnoise(np.stack([y/2.6, 0*y+s*.8, 0*y], -1), 65); op = smooth(330, 384, y)
    grw = smooth(108, 144, y); z = z*grw-6*(1-grw)*smooth(0, .15, q); return np.stack([x-op*4*smooth(.5, .9, q), y+lip*2.5*vnoise(np.stack([y/5., 0*y+s, 0*y+4], -1), 66), z+op*3*smooth(.6, .9, q)], -1)
class BarBr(Breaker):
    """the barrel as a wave the claws can sit on"""
    def g(s, y): return 1+0*y
    def P(s, u, y, t, rough=True): return barrel(u, y, t)
def g_clawsB():
    R = np.random.default_rng(83); m = 40; H = np.stack([R.uniform(.55, .70, m), R.uniform(116, 180, m), R.uniform(5., 11., m), R.uniform(.4, .9, m), R.normal(0, .3, m), R.uniform(1.9, 2.6, m), R.uniform(1.5, 2.1, m)], -1)
    cl = Claws(BarBr(H=50.), [(.70, 5.0, 24, .75), (.76, 6.0, 30, .65), (.82, 7.0, 36, .5), (.868, 7.5, 40, .3), (.903, 6.5, 44, -.05)], 112, 290, seed=81, heroes=H, kids=(4, 3), kscale=(.5, .5)); cl.uneven(231); claws("clawsB", cl, lambda t: (1, 1, 1), (14, 9, 6), (4, 3, 3), seed=11, frames=np.arange(240, 337, 12)); fuzz("fuzzB", "clawsB", 1300000, .36, .011, .07, .8, 25); compact("clawsB", "fuzzB"); inlip(); g_barrel(); line("fuzzC", "barrel", 260, 760, 900000, lambda U, Y: (np.exp(-((U*.91-.655)/.030)**2)+.8*np.exp(-((U*.91-.900)/.014)**2))*(Y < 330), .62, 16.)
def inlip():
    """what of the crest is still wanted once we are inside: only the hooks on the lip, none that poke through the roof"""
    f = load("fuzzB"); c = load("clawsB")["K"][3][f["vi"].astype(int)]; k = (c[:, 0] > 20) & (c[:, 2] < 45); save("fuzzB2", **{a: b[k] for a, b in f.items()}); print("    in the lip", k.mean().round(2))
    d = load("clawsB_sheet"); c = d["K"][3]; F = d["F"][((c[:, 0] > 20) & (c[:, 2] < 45))[d["F"].astype(int)].all(1)].astype(int); u, i = np.unique(F, return_inverse=True); w = d["when"]; save("clawsB_sheet2", when=(w[0], w[0]+w[1]), K=d["K"][:, u], F=i.reshape(-1, 4), **{a: d[a][u] for a in ("fc", "s", "w")})
def g_barrel():
    Q, Y = np.meshgrid(np.linspace(0, .91, 260), np.linspace(104, 384, 760), indexing="ij"); K = np.stack([barrel(Q, Y, t) for t in np.arange(240, 336, 6)]); s = arclen(K[0]); cov = np.clip(.16+.26*smooth(.74, .91, Q)+.12*smooth(.20, .10, Q)+.20*vnoise(np.stack([Y/33, Q*5, 0*Y], -1), 71)+.5*smooth(368, 384, Y)*smooth(.35, .6, Q)+.18*smooth(178, 140, Y)*smooth(.2, .35, Q)+.10*smooth(.62, .78, Q)+.62*np.exp(-((Q-.655)/.040)**2)*smooth(-.15, .5, vnoise(np.stack([Y/16., Q*13, 0*Y], -1), 221)+.6*vnoise(np.stack([Y/5., Q*36, 0*Y], -1), 222)), 0, .96)
    save("barrel", K=K.reshape(len(K), -1, 3), F=gf(260, 760), fc=st3(Y, s, 0.), foam=cov.ravel(), bc=(Y/7.6+.9*np.sin(Q*9+Y/50)).ravel(), s=smooth(.46, .91, Q).ravel(), ba=np.maximum(.50*smooth(.66, .78, Q), .66*smooth(182, 146, Y)*smooth(.2, .32, Q)).ravel(), thin=np.maximum(smooth(.24, .56, Q)*.95, .60*smooth(.0, .14, Q)).ravel()); f = np.arange(262, 332, 2); y = np.array([campos(k)[1] for k in f])+np.interp(f, [262, 272, 290, 312, 330], [34, 27, 21, 26, 60]); q = .262+.016*np.sin(f*.09); a, b = barrel(q, y, 290.), barrel(q+.01, y, 290.); n = nrm(np.stack([(b-a)[:, 2], 0*y, -(b-a)[:, 0]], -1)); save("boat3", f=f, p=a, n=n)
def g_curtain():
    """the lip falls into the trough as a sheet of torn white water; we punch through it at 265/266"""
    Y, S = np.meshgrid(np.linspace(110, 196, 420), np.linspace(0, 1, 110), indexing="ij"); K = []
    for t in np.arange(240, 300, 4):
        a = barrel(.91, Y, t); s = t/30.; f = vnoise(np.stack([Y/6., S*1.2-s*1.1, 0*Y+s*.3], -1), 141)+.5*vnoise(np.stack([Y/2.1, S*3.-s*2.4, 0*Y], -1), 142); x = a[..., 0]+S**1.6*3.2+f*S*1.5; z = a[..., 2]*(1-S)-1.2*S; K.append(np.stack([x, a[..., 1]+S*f*.9, z], -1).reshape(-1, 3))
    save("curtain", K=np.stack(K), F=gf(420, 110), fc=st3(Y, S*25., 0.), s=S.ravel(), w=np.clip(np.maximum(smooth(168, 196, Y), smooth(124, 110, Y)), 0, 1).ravel())
def seaC(x, y): r = np.hypot(x, y-430); z0 = 0*x; return -1.+(4.2*fbm(np.stack([x/34, y/34, z0+3], -1), 5, 15)+7*np.abs(vnoise(np.stack([x/60, y/60, z0], -1), 19))**1.5)*np.clip(1.5-r/900, 0, 1)-6*smooth(400, 360, y)*(1-smooth(58, 135, np.abs(x)))
def g_seaC(): X, Y = np.meshgrid(grid_ns(-900, 900, 0, .15, 460), grid_ns(60, 3000, 440, .12, 560), indexing="ij"); z = seaC(X, Y); save("seaC", V=st3(X, Y, z), F=gf(460, 560), fc=st3(X, Y, 0.), foam=np.clip(.16+.05*z+.2*vnoise(np.stack([X/50, Y/50, 0*X], -1), 23), 0, .9).ravel(), thin=np.clip(z*.06, 0, .5).ravel())
def g_dropsC():
    R = np.random.default_rng(57); n = 26000; y = 372+R.random(n)**1.25*230; P = np.stack([R.normal(0, 1, n)*(9+.20*(y-372)), y, 1.5+R.random(n)**1.1*(46+.12*(y-372))], -1); r = powr(R, n, .035, .75, 2.5); pth = np.array([campos(f) for f in np.arange(318, 366, .5)]); d = np.min(np.linalg.norm(P[:, None]-pth[None], axis=-1), 1); ok = (d > .8+1.6*r) & (np.linalg.norm(P-np.array([1.6, 418.5, 27.2]), axis=1) > 7.7+r) & (P[:, 2] > seaC(P[:, 0], P[:, 1])+r) & ~((P[:, 1] < 419) & (np.hypot(P[:, 0]-1.6, P[:, 2]-np.interp(P[:, 1], [385, 418], [23, 27.2])) < np.interp(P[:, 1], [380, 418], [1.5, 7.9]))) & ((P[:, 2] > 15) | (R.random(n) < .45)); P, r = P[ok], r[ok]; save("dropsC", p=P, r=r, off=np.stack([R.normal(0, 5, len(r)), R.normal(-6, 6, len(r)), -(P[:, 2]+3)*R.uniform(.8, 1.25, len(r))], -1))
    n = 300000; y = R.uniform(150, 384, n); q = np.where(R.random(n) < .75, R.uniform(.86, .91, n), R.uniform(.74, .9, n)); p = barrel(q, y, 290.); save("spitB", p=p+R.normal(0, .25, (n, 3)), v0=np.stack([R.normal(3, 3.5, n), R.normal(0, 2.5, n), R.normal(-3, 3, n)], -1)+5*np.stack([vnoise(p/5., 121+k) for k in range(3)], -1), t0=R.uniform(0, 90, n), life=R.uniform(36, 66, n), r=powr(R, n, .012, .11))
    lipfall()
def lipfall():
    """from 283 on the lip tears: ropes and clouds of drops come down in front of the lens, always a little ahead of it, down to the frame where the sea stands still"""
    R = np.random.default_rng(131); n = 2600000; y = R.uniform(222, 384, n); q = np.where(R.random(n) < .50, R.uniform(.80, .912, n), R.uniform(.58, .80, n)); roof = q < .80; fy = np.arange(270, 330); cy = np.array([campos(f)[1] for f in fy]); w = np.where(roof, .35, 1.)*vnoise(np.stack([y/7.5, q*22, 0*y], -1), 133)+.7*vnoise(np.stack([y/2.2, q*60, 0*y], -1), 134)+.6*vnoise(np.stack([y/.8, q*160, 0*y], -1), 135); k = w > np.where(roof, .42, .36); y, q, w = y[k], q[k], w[k]; n = len(y)
    roof = q < .80; t0 = np.maximum(np.interp(y, cy, fy)-np.where(roof, 21, 13)+4*vnoise(np.stack([y/9., q*9, 0*y], -1), 136)+R.uniform(-1, 5, n), np.where(roof, 279.5, 281.5)+R.uniform(0, 3, n)); p = barrel(q, y, 290.)+R.normal(0, .10, (n, 3)); v = np.stack([np.where(roof, R.normal(-1, 1.6, n), R.normal(-11, 3, n)), R.normal(-3, 1.6, n), np.where(roof, R.normal(-27, 3, n), R.normal(-13, 2.5, n))], -1)+7*np.stack([vnoise(p/6., 137+k_) for k_ in range(3)], -1)+3*np.stack([vnoise(p/1.7, 141+k_) for k_ in range(3)], -1); life = np.minimum(R.uniform(18, 36, n), 321-t0); r = powr(R, n, .010, .085, 2.5); vt = np.array([0., 0, -44]); dm = np.full(n, 1e9)
    for f in np.arange(282, 321, .5): a = (f-t0)/30; ok = (a > 0) & (a*30 < life); e = (1-np.exp(-.5*a[ok]))/.5; d = p[ok]+(v[ok]-vt)*e[:, None]+vt*a[ok][:, None]-campos(f); dm[ok] = np.minimum(dm[ok], np.linalg.norm(d, axis=1))
    k = (dm > .7+9*r) & (life > 5); print("   lipfall", k.sum()); save("lipfall", p=p[k], v0=v[k], t0=t0[k], life=life[k], r=r[k])
def g_bub():
    """bubbles in the sheet of water we punch through at 264..266"""
    R = np.random.default_rng(151); n = 5200; c = np.array([29., 147., 13.5]); d = nrm(np.array(campos(268))-campos(263)); a = nrm(np.cross(d, [0, 0, 1.])); b = np.cross(a, d); P = c+d*R.uniform(-3.5, 7, n)[:, None]+a*R.normal(0, 5.5, n)[:, None]+b*R.normal(0, 6.5, n)[:, None]; r = powr(R, n, .018, .42, 2.0); pth = np.array([campos(f) for f in np.arange(262, 274, .25)]); dm = np.min(np.linalg.norm(P[:, None]-pth[None], axis=-1), 1); k = dm > r*1.6+.25; save("bub", p=P[k], r=r[k])
TK = np.arange(292, 323, 6)
def g_still():
    """the Great Wave itself, twice (left, and mirrored right, see STILLS in wv_cam): grows 292..322, then the sea stops"""
    q = (TK-292)/30.; tt = np.interp(q, [0, 1], [117, 169]); kz = np.array([1, 1, 1.])[None, None]*np.ones((len(q), 1, 1)); kz[..., 2] = (q**.85)[:, None]; dz = np.zeros((len(q), 1, 3)); dz[..., 2] = (-14*(1-q)-3)[:, None]
    U, Y = np.meshgrid(np.linspace(0, 1, 340), np.linspace(-10, 230, 440), indexing="ij"); P = np.stack([W1.P(U, Y, t).reshape(-1, 3) for t in tt])*kz+dz; s = arclen(W1.P(U, Y, 169)); save("still0", when=TK, K=P, F=gf(340, 440), fc=st3(Y, s, 0.), foam=foam_cover(U, Y, W1).ravel(), thin=thin_(U).ravel(), bc=bands(U, Y)[0].ravel(), ba=bands(U, Y)[1].ravel())
    claws("stillclaw0", C1, grow1, (14, 8, 5, 3), (3, 3, 3, 3), aim1, seed=0, frames=tt, fl=(kz, dz), when=(292, 298)); fuzz("stillfuzz0", "stillclaw0", 900000, .5, .02, .13, 1., 5); compact("stillclaw0", "stillfuzz0")
# ---------------------------------------------------------------- set D and E
tw = lambda t: t+np.interp(t, [354, 360, 367, 376], [0, 0, 4., 6.])       # runs a little faster than it was planned
def mix_len(a, b, U): m = np.argmin(np.abs(U[:, 0]-.47)); return np.where(U <= U[m, 0], b, b[m][None]+a-a[m][None])      # the back stretches while the wave falls: its texture is measured later than the front's
def gone(U, Y):
    """the frame at which each place of the wave over the mountain turns into snow: from the crest down to the foot, in torn patches, 361..366.5"""
    z = dstate(U, Y, float(tw(363.5)))[0][..., 2]; h = np.clip(z/np.percentile(z, 99.5), 0, 1); return 361.2+4.4*(1-h)**.9+1.0*vnoise(np.stack([Y/210., U*9, 0*U], -1), 241)+.5*vnoise(np.stack([Y/70., U*27, 0*U], -1), 242)
def g_mount():
    U, Y = np.meshgrid(np.linspace(0, 1, 560), np.linspace(-1100, 1100, 560), indexing="ij"); K = np.stack([dstate(U, Y, float(tw(t)))[0] for t in np.arange(354, 370, 2)]); E = dstate(U, Y, 382.)[0].reshape(-1, 3); save("mountF", V=E, F=gf(560, 560), fc=st3(Y, U*2000, 0.), foam=0*U.ravel(), bc=0*U.ravel(), ba=0*U.ravel(), loc=E/np.array([MR, MR, MH])); save("mount", td=gone(U, Y).ravel()-360, K=K.reshape(len(K), -1, 3), F=gf(560, 560), fc=st3(Y, mix_len(arclen(K[3]), arclen(K[6]), U), 0.), foam=np.clip(foam_cover(U, Y, DWAVE)*.62+np.where(U < .43, .03, .16)+np.where(U < .43, .05, .16)*vnoise(np.stack([Y/260, U*7, 0*U], -1), 191), 0, .9).ravel(), bc=bands(U, Y, 11.)[0].ravel(), ba=(bands(U, Y)[1]*np.where(U < .5, .10, 1.)).ravel(), loc=E/np.array([MR, MR, MH]))
def g_clawsD():
    k = 1180/131.; cl = Claws(DWAVE, [(a, b*k*1.15, int(c*.8), d) for a, b, c, d in ROWS[4:]], -560, 480, seed=61, heroes=heroes(DWAVE, n=16, seed=6, L0=130, L1=270, dy=(-380, 300)), kids=(4, 3), kscale=(.5, .5)); T_ = [np.random.default_rng(70+l).uniform(0, 3.5, len(L["L"])) for l, L in enumerate(cl.lv)]
    claws("clawsD", cl, lambda t: (1.05, 1., .95), (16, 9, 7), (5, 4, 3), None, lambda t, l, s, i: 1-smooth(0, 1, (t-361.4-.7*T_[l][i])/2.4-(1-s)*.7+(2-l)*-.12)*.999, seed=8, frames=tw(np.arange(354, 370, 2)), when=(354, 356)); fuzz("fuzzD", "clawsD", 700000, 5.5, .10, 1.5, 1., 9)
    R = np.random.default_rng(91); d = load("clawsD"); V = d["K"][min(4, len(d["K"])-1)]; n = 600000; vi, off = around(V, d["F"], n, R, 14., .6, d["s"]); w = np.stack([vnoise(V[vi]/150., 95+q) for q in range(3)], -1); save("powderD", p=V[vi]+off, v0=np.stack([R.normal(330, 90, n), R.normal(0, 60, n), R.normal(40, 80, n)], -1)+w*160, t0=R.uniform(361, 367, n), life=R.uniform(14, 38, n), r=powr(R, n, .25, 3.2, 2.6))
    # the crash: at the first touch the whole wave breaks up into snow (364..366, then its mesh is gone); the cloud keeps its shape, drifts on over the mountain, sinks and is gone at 376
    R = np.random.default_rng(93); n = 2600000; nb = int(n*.80); U, Y = np.meshgrid(np.linspace(.03, 1, 420), np.linspace(-1050, 1050, 420), indexing="ij"); ST = np.arange(360, 368.1, 1.); S = np.stack([dstate(U, Y, float(tw(t)))[0] for t in ST]); G_ = dstate(U, Y, 382.)[0]; TD = gone(U, Y); P, V0, T0, LF = [], [], [], []; v_ = lambda d: np.clip(d*30, -300, 300)*np.array([.5, .3, .2]); ek = lambda life: (1-np.exp(-1.3*life/30))/1.3
    A = S[4]; q = np.linalg.norm(np.cross(A[1:, :-1]-A[:-1, :-1], A[:-1, 1:]-A[:-1, :-1]), axis=-1)*(A[:-1, :-1, 2] > -6); q = q*(1+1.2*(U[:-1, :-1] < .55)); c = np.cumsum(q.ravel()); a, b = np.unravel_index(np.minimum(np.searchsorted(c, R.random(nb)*c[-1]), q.size-1), q.shape); x, y = R.random((nb, 1)), R.random((nb, 1)); f = lambda A: (A[a, b]*(1-x)+A[a+1, b]*x)*(1-y)+(A[a, b+1]*(1-x)+A[a+1, b+1]*x)*y
    t0 = f(TD[..., None])[:, 0]-.35+R.normal(0, .35, nb); k = np.clip(t0-ST[0], 0, len(ST)-1.001); i0 = k.astype(int); w = (k-i0)[:, None]; e0, e1 = np.zeros((nb, 3)), np.zeros((nb, 3))
    for z_ in range(len(ST)-1): m0 = i0 == z_; F0, F1_ = f(S[z_]), f(S[z_+1]); e0[m0] = F0[m0]; e1[m0] = F1_[m0]
    g_ = f(G_)*.97+st3(0*x, 0*x, 10+70*np.abs(R.normal(0, 1, nb))[:, None]); g_[:, 2] = np.maximum(g_[:, 2], 6); lf = np.clip(R.normal(10.6, 1.3, nb), 7, 376.4-t0); p_ = e0*(1-w)+e1*w; LF.append(lf); P.append(p_); V0.append((g_-p_)/ek(lf)[:, None]*np.clip(R.normal(.86, .12, nb), .45, 1.05)[:, None]+v_(e1-e0)); T0.append(t0)
    m = n-nb; u = R.uniform(.34, .55, m); y = R.uniform(-600, 560, m); t = 360.6+R.random(m)*3.; e = np.zeros((m, 3))
    for a in (360, 361, 362, 363): k = np.floor(t) == a; e[k] = dstate(u[k], y[k], float(tw(a+.5)))[0]
    LF = np.concatenate(LF+[np.minimum(R.uniform(4, 9, m), 374-t)]); P = np.concatenate(P+[e]); T0 = np.concatenate(T0+[t]); V0 = np.concatenate(V0+[np.tile([-60., 0, 120.], (m, 1))]); w = np.stack([vnoise(P/170., 195+q) for q in range(3)], -1)+.5*np.stack([vnoise(P/60., 198+q) for q in range(3)], -1); hot = np.abs(R.normal(0, 1, n))**1.3
    v = V0+w*190+R.normal(0, 1, (n, 3))*(70*hot)[:, None]+st3(0*hot, 0*hot, 90*hot); v[:, 1] = np.maximum(v[:, 1], -260); save("burstD", p=P+R.normal(0, 5, (n, 3)), v0=v, t0=T0, life=LF, r=powr(R, n, .14, 1.25, 2.2))
def pool_f(R, T):
    def f(t): d = smooth(368, 393, t); wob = fbm(np.stack([R*np.cos(T)/60, R*np.sin(T)/60, 0*R+t*.01], -1), 4, 51); z = -92*d/(1+(R/74)**1.7)*(1+(14/74)**1.7)+(2.2*wob+5.5*np.sin(7*(T+2.6*np.log(R/14)-.055*(t-400)))*d*np.exp(-((R-90)/110)**2)*.6)*np.clip(1.3-R/3500, 0, 1); return st3(R*np.cos(T), R*np.sin(T), z)
    return f
def g_well():
    """the throat of the whirlpool, only seen in 358..390: lies on the pool from r = 27 on, a smooth round rim over its seven bumps, then walls that fall ever steeper"""
    R0, NT = 13.8, 361; ro = np.linspace(R0, 27, 30); ri = np.concatenate([[.02, 1.5, 3.], np.linspace(4.2, R0, 71)[:-1]]); th = np.linspace(0, 2*np.pi, NT); Ro, To = np.meshgrid(ro, th, indexing="ij"); f = pool_f(Ro, To); x = R0/np.maximum(ri, 4.2); dep = 40*(x-1)**1.5; w = smooth(25.5, 18, ro)[:, None]; K = []
    for t in np.arange(356, 429, 4):
        z = f(t)[:, 2].reshape(Ro.shape); mz = z.mean(1); up = (z-mz[:, None])[ro < 25].max()+.10; zo = z*(1-w)+(mz[:, None]+up)*w+np.interp(ro, [23.5, 27], [.10, -.22])[:, None]; sl = (mz[1]-mz[0])/(ro[1]-ro[0]); zi = zo[0].mean()-dep-sl*(R0-ri)
        wa = 1+.05*vnoise(np.stack([np.cos(th)*1.7, np.sin(th)*1.7, 0*th+t*.05], -1), 58)[None]*smooth(R0, 9, ri)[:, None]; K.append(np.concatenate([st3(ri[:, None]*np.cos(th)*wa, ri[:, None]*np.sin(th)*wa, zi[:, None]+0*th), st3(Ro*np.cos(To), Ro*np.sin(To), zo)])); assert (zo-z)[:24].min() > .02, (zo-z)[:24].min()
    rr = np.concatenate([ri, ro]); dd = np.concatenate([dep, 0*ro]); ds = np.hypot(np.diff(ri, append=R0), np.diff(dep, append=0.)); lv = np.concatenate([np.log(R0)-np.cumsum((np.maximum(.4*ds, np.diff(ri, append=R0))/np.maximum(ri, 4.2))[::-1])[::-1], np.log(ro)]); q = lambda v: np.repeat(v, NT)
    save("well", K=np.stack(K), F=gf(len(rr), NT), pol=np.stack([np.tile(th/(2*np.pi), len(rr)), q(lv), q(np.maximum(rr, 4.2))], -1), dk=q(dd)); print("    well: ln r", lv[0].round(2), "at rim", np.log(R0).round(2), "depth", dep[3].round(1))
def g_pool():
    r = np.concatenate([np.linspace(14, 60, 90), np.geomspace(61, 5000, 200)]); R, T = np.meshgrid(r, np.linspace(0, 2*np.pi, 721), indexing="ij"); f = pool_f(R, T)
    Rg = np.random.default_rng(97); n = 420000; q = 46+Rg.gamma(1.6, 52, n); arm_ = np.round(Rg.random(n)*7)/7; save("swirl", rr=q, th=arm_-2.9/7*np.log(q)+Rg.normal(0, .035, n), h=np.abs(Rg.normal(0, 1, n))**1.7*(1.2+.018*q)+.1, r=powr(Rg, n, .04, .20, 2.2))
    save("pool", K=np.stack([f(t) for t in np.arange(356, 429, 4)]), F=gf(290, 721), pol=st3(T/(2*np.pi), np.log(R), R))
# ---------------------------------------------------------------- escape pieces for the hall
PNK = 12
def g_pieces():
    TT = np.linspace(0, 1, PNK); br = Breaker(y0=0., x0=-5., near=60., far=60., bend=.1, curl=lambda t: np.interp(t, [0, .5, 1], [.78, 1., 1.12])); breaker("pc_sheet", br, 460, 460, -95, 95, TT)
    cl = Claws(br, ROWS, -62, 62, seed=3, heroes=np.concatenate([heroes(br), heroes(br, seed=8, dy=(-48, 46))]), kids=(4, 3), kscale=(.50, .50)); gr = lambda t: (np.interp(t, [0, .5, 1], [.7, 1, 1.35]), np.interp(t, [0, .5, 1], [.55, 1., 1.3]), np.interp(t, [0, .5, 1], [.4, .9, 1.35]))
    claws("pc_claws", cl, gr, (20, 12, 8), (6, 4, 3), frames=TT); fuzz("pc_fuzz", "pc_claws", 900000, .55, .018, .17, 1., 7)
    b0 = Breaker(H=8., y0=0, x0=0)
    for i in range(12): claws("pc_lump%02d" % i, Claws(b0, [(.45, 1.0, 1, .5)], -.1, .1, seed=100+i, kids=(4, 3), kscale=(.55, .5)), lambda t: (1, 1, 1), (18, 10, 7), (8, 6, 5), seed=i, frames=[0.])
STAGE = [["W1", "W2", "claws1", "hand", "claws2", "seaA", "flock", "clawsB", "curtain", "bub", "seaC", "dropsC", "still", "mount", "clawsD", "pool", "well"], ["spray"]]
if __name__ == "__main__":
    os.makedirs(DATA, exist_ok=True); a = sys.argv[1:]
    if len(a) == 1: t = time.time(); globals()["g_"+a[0]](); print("%-8s %.1fs" % (a[0], time.time()-t), flush=True)
    else:
        t = time.time(); bad = []
        for st in STAGE:
            todo = [n for n in st if not a or n in a]; run = []
            while todo or run:
                while todo and len(run) < 3: run.append(subprocess.Popen([sys.executable, "-W", "ignore", __file__, todo.pop(0)]))
                time.sleep(.1); bad += [p.args[-1] for p in run if p.poll() not in (None, 0)]; run = [p for p in run if p.poll() is None]
        print("GEO %.0fs, data %.0f MB" % (time.time()-t, sum(os.path.getsize(os.path.join(DATA, f)) for f in os.listdir(DATA))/1e6))
        if bad: print("GEO FAILED:", bad); sys.exit(1)
