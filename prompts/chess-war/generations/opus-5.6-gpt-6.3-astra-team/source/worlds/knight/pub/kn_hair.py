"""locks of carved stone: mane, forelock and tail. Simulated chains (numpy), baked as one mesh that follows the horse"""
import numpy as np, kn_rig as K
from kn_const import Q
KN = 12
CREST = np.array([[.585, 1.815], [.50, 1.79], [.40, 1.72], [.31, 1.62], [.23, 1.51], [.16, 1.41], [.085, 1.345]]); NM, NF, NT, NG = 64, 8, 58, 9     # mane, forelock, tail locks, mane guides
def _bone(u): return "head" if u < .10 else "spine_6" if u < .42 else "spine_5" if u < .78 else "spine_4"
def _pack(L): return dict(b=np.array([K.IX[l[0]] for l in L]), r=np.array([l[1] for l in L], float), d=np.array([np.array(l[2])/np.linalg.norm(l[2]) for l in L]), l=np.array([l[3] for l in L]), w=np.array([l[4] for l in L]), c=np.array([l[5] for l in L]), tail=np.array([l[0] == "hips" for l in L]))
def spec(seed=3, kind="hero"):
    """visible locks + the few guide chains they follow"""
    g = np.random.default_rng(seed); L = []; t = np.linspace(0, 1, len(CREST)); U = []; X = []
    for i in range(NM):
        u = (i+.5+g.uniform(-.4, .4))/NM; f, z = np.interp(u, t, CREST[:, 0]), np.interp(u, t, CREST[:, 1]); sd = g.uniform(-.55, 1.); L.append((_bone(u), (sd*.030, f-.02, z-.035), (.25+.5*sd, -.8, .5), g.uniform(.44, .74)*(1.10-.5*abs(u-.45)), g.uniform(.015, .030), g.uniform(-1, 1))); U.append(u); X.append((sd, g.uniform(-1, 1)))
    for i in range(NF): L.append(("head", (g.uniform(-.022, .022), .635, 1.80), (g.uniform(-.5, .5), .25, .5), g.uniform(.20, .32), g.uniform(.010, .017), g.uniform(-1, 1))); U.append(0.); X.append((g.uniform(-1, 1), g.uniform(-1, 1)))
    for i in range(NT):
        a = g.uniform(0, 6.28); r = np.sqrt(g.random()); L.append(("hips", (.040*r*np.cos(a), -.69+.02*g.random(), 1.215+.040*r*np.sin(a)), (0, -1., .4), g.uniform(.52, 1.)*1.24, g.uniform(.014, .030), g.uniform(-1, 1))); U.append(1.); X.append((r*np.cos(a), r*np.sin(a)))
    S = _pack(L); S["u"] = np.array(U); S["x"] = np.array(X); G = []
    for i in range(NG): u = i/(NG-1)*.98+.01; f, z = np.interp(u, t, CREST[:, 0]), np.interp(u, t, CREST[:, 1]); G.append((_bone(u), (.008, f-.02, z-.035), (.42, -.80, .62), .74*(1.10-.5*abs(u-.45)), .02, .25*np.sin(u*9)))
    G.append(("head", (0, .635, 1.80), (.15, .30, .60), .32, .02, .2)); G.append(("hips", (0, -.69, 1.215), (0, -1., .42), 1.36, .03, 0.)); S["G"] = _pack(G); return S
def rest_curve(S):
    """rest shape in horse units: starts along d, sinks with its own weight"""
    M = len(S["l"]); s = np.linspace(0, 1, KN); d = S["d"][:, None]*np.ones((1, KN, 1)); sag = np.where(S["tail"], 1.55, 1.05)[:, None]*s[None]**1.2; d = d+np.stack([0*sag, 0*sag, -sag], -1); side = np.stack([np.ones(M), 0*S["c"], 0*S["c"]], -1); d = d+side[:, None]*(S["c"][:, None]*.34*np.sin(s[None]*4.2+S["c"][:, None]*2))[..., None]
    d /= np.linalg.norm(d, axis=-1)[..., None]; seg = (S["l"]/(KN-1))[:, None, None]; return S["r"][:, None]+np.concatenate([np.zeros((M, 1, 3)), np.cumsum(d[:, :-1]*seg, 1)], 1)
def simulate(S, body, f0, f1, pre=30, sub=5, grav=13., stiff=1., wind=None, seed=1, drag=2.6, calm=None):
    """body(f) -> D, P (joints, horse units), root, R. returns node positions (T, M, K, 3) in world units. Only the guides are simulated, the locks flow along them"""
    A_ = S; S = S["G"]; C = rest_curve(S); b = S["b"]; M = len(b); seg = S["l"]*Q/(KN-1); s = np.linspace(0, 1, KN); k0 = (np.where(S["tail"], 52., 46.)[:, None]*(1-s[None])**np.where(S["tail"], 1.7, 2.2)[:, None]+np.where(S["tail"], 1.4, 2.0)[:, None])*stiff; k0[:, :2] = 4000; g = np.random.default_rng(seed); ph = np.arange(M)[:, None]*np.array([[.55, .7, .4]]); dt = 1/30/sub
    def rootpos(D, P, r, R, q, bb): return np.einsum("ij,mj->mi", R, (np.einsum("mij,mj->mi", D[bb], q-K.HEAD[bb])+P[bb])*Q)+r
    def goal(f):
        D, P, r, R = body(f); return np.einsum("ij,mkj->mki", R, (np.einsum("mij,mkj->mki", D[b], C-K.HEAD[b][:, None])+P[b][:, None])*Q)+r, (D, P, r, R)
    G0, _ = goal(f0); p = G0.copy(); v = np.zeros_like(p); out = []; sts = []
    for f in range(f0-pre, f1+1):
        A, _s = goal(max(f0, f-1)); B, st = goal(max(f0, f)); D, P, r, R = st; J = lambda n: R@(P[K.IX[n]]*Q)+r
        cl = calm(f) if calm else 0.              # hard landing: the locks hold their shape instead of tangling into a ball
        caps = [(J("spine_5"), J("spine_6"), .118*Q), (J("spine_6"), J("head"), .100*Q), (J("hips"), J("spine_4"), .205*Q)]
        for i in range(sub):
            u = (i+1)/sub; Gt = A+(B-A)*u; t = (f+u)/30; w = np.stack([np.sin(t*5.1+ph[:, 0:1]+s*3), np.sin(t*6.3+ph[:, 1:2]+s*4), np.sin(t*4.4+ph[:, 2:3]+s*3.4)], -1)*4.6*s[None, :, None]
            a = (Gt-p)*np.minimum(k0*(1+7*cl), .55/dt**2/8)[..., None]*3.-(v-(Gt-(A+(B-A)*(i/sub)))/dt*min(1., cl))*drag*(1+4*cl)+w; a[..., 2] -= grav*s[None]**.5
            for m0, m1 in ((0, NG),): a[m0+1:m1-1, 2:] += ((p[m0:m1-2]-p[m0:m1-2, :1]+p[m0+2:m1]-p[m0+2:m1, :1])/2-(p[m0+1:m1-1]-p[m0+1:m1-1, :1]))[:, 2:]*22.
            if wind is not None: a = a+np.asarray(wind(f))*s[None, :, None]
            v = v+a*dt; q = p+v*dt; q[:, :2] = Gt[:, :2]
            for a_, b_, rad in caps:                    # stay outside neck and trunk
                ab = b_-a_; h = np.clip(((q-a_)@ab)/(ab@ab), 0, 1); n = q-(a_+h[..., None]*ab); dd = np.linalg.norm(n, axis=-1); m = (dd < rad) & (s[None] > .15); q = np.where(m[..., None], a_+h[..., None]*ab+n/np.maximum(dd, 1e-6)[..., None]*rad, q)
            fw = R[:, 1]; ti = NG+1; ex = np.maximum(0, (q[ti]-q[ti, :1])@fw+.42*s*S["l"][ti]*Q); q[ti] -= fw*(ex*.6)[:, None]     # the tail never folds over the back
            e = q[:, 2:]-2*q[:, 1:-1]+q[:, :-2]; q[:, 1:-1] += e*.10*(s[1:-1] > .12)[None, :, None]     # bends, never kinks
            for j in range(2, KN):                      # no stretch
                e = q[:, j]-q[:, j-1]; e /= np.maximum(1e-6, np.linalg.norm(e, axis=-1))[:, None]; q[:, j] = q[:, j-1]+e*seg[:, None]
            v = np.clip((q-p)/dt, -90, 90)*.997; p = q
        if f >= f0: out.append(p.copy()); sts.append(st)
    out = np.array(out); T = len(out); M2 = len(A_["l"]); N = np.zeros((T, M2, KN, 3)); fr = np.arange(T)
    for i in range(M2):
        tl = A_["tail"][i]; fo = NM <= i < NM+NF; x0, x1 = A_["x"][i]; lag = (4.6*(x1*.5+.5) if tl else .9*(x1*.5+.5))                # locks trail each other by up to a frame or two
        if tl: g0 = out[:, NG+1]; Lg = S["l"][NG+1]
        elif fo: g0 = out[:, NG]; Lg = S["l"][NG]
        else: q = np.clip((A_["u"][i]-.01)/.98, 0, 1)*(NG-1); j = min(int(q), NG-2); q -= j; g0 = out[:, j]*(1-q)+out[:, j+1]*q; Lg = S["l"][j]*(1-q)+S["l"][j+1]*q
        rel = g0-g0[:, :1]; k_ = (1. if fo else float(np.clip(1.-A_["u"][i]/.24, 0, 1)))*np.ones((T, 1, 1)); k_ = np.maximum(k_, np.interp(fr+f0, [594, 600, 609, 617], [0, 1., 1., 0])[:, None, None])
        if not tl:                                  # a lock on the forehead that flies straight up looks like a horn: it lies back over the crest instead
            sg = np.diff(rel, axis=1); ln_ = np.linalg.norm(sg, axis=-1, keepdims=True); c_ = np.clip((sg[..., 2:]/np.maximum(ln_, 1e-6)-.15)/.75, 0, 1); fw_ = np.einsum("tkj,tj->tk", sg, np.array([R[:, 1] for D, P, r, R in sts]))[..., None]/np.maximum(ln_, 1e-6); fw_ = np.clip((fw_+.15)/.6, 0, 1)*float(np.clip((.13-A_["u"][i])/.06, 0, 1))*(not fo); c_ = np.maximum(k_*c_*c_*(3-2*c_), fw_*fw_*(3-2*fw_))*np.linspace(.45, 1., KN-1)[None, :, None]; bk = np.array([-R[:, 1]*.92+np.array([0, 0, .30]) for D, P, r, R in sts])[:, None]; sg = sg/np.maximum(ln_, 1e-6)*(1-.88*c_)+bk*c_; sg = sg/np.maximum(np.linalg.norm(sg, axis=-1, keepdims=True), 1e-6)*ln_; rel = np.concatenate([rel[:, :1], np.cumsum(sg, 1)], 1)
        f_ = np.maximum(0, fr-lag*1.); i0 = np.floor(f_).astype(int); w_ = (f_-i0)[:, None, None]; late = rel[i0]*(1-w_)+rel[np.minimum(i0+1, T-1)]*w_; rel = rel+(late-rel)*s[None, :, None]
        ss_ = s*min(1., A_["l"][i]/Lg)*(KN-1); a0 = np.minimum(np.floor(ss_).astype(int), KN-2); aw = (ss_-a0)[None, :, None]; crv = rel[:, a0]*(1-aw)+rel[:, a0+1]*aw
        tan = np.gradient(crv, axis=1); tan /= np.maximum(1e-9, np.linalg.norm(tan, axis=-1))[..., None]; side = np.array([(R@D[A_["b"][i]])[:, 0] for D, P, r, R in sts])[:, None]*np.ones((1, KN, 1)); side = side-(side*tan).sum(-1, keepdims=True)*tan; side /= np.maximum(1e-6, np.linalg.norm(side, axis=-1))[..., None]; up = np.cross(tan, side); wv = np.sin(s[None]*(5.+2*x1)-(fr[:, None])*.38+x0*5+x1*9)
        env = (.045+.25*s**.75) if tl else (.02+.11*s) if not fo else .06*s; am = 2.6 if tl else 1.; o = side*(x0*env+.030*am*s*wv)[..., None]+up*(x1*env*.8+.022*am*s*np.roll(wv, 2, 1))[..., None]; o = o-o[:, :1]
        root = np.array([rootpos(D, P, r, R, A_["r"][i][None], A_["b"][i:i+1])[0] for D, P, r, R in sts]); N[:, i] = root[:, None]+crv+o*Q
    return N
RING = 10
def tubes(S, N, scale=.80):
    """nodes (..., M, K, 3) -> vertices (..., M*K*RING, 3): flat grooved locks, thick in the middle, sharp at the tip"""
    T = np.gradient(N, axis=-2); T /= np.maximum(1e-9, np.linalg.norm(T, axis=-1))[..., None]; up = np.zeros_like(T); up[..., 0] = 1.; O = np.cross(T, up); O /= np.maximum(1e-6, np.linalg.norm(O, axis=-1))[..., None]; B = np.cross(T, O)
    s = np.linspace(0, 1, KN); prof = (.55+.45*np.sin(np.pi*np.minimum(1, s*1.15+.05)))*(1-s**2.6)**.8+.012; w = S["w"][:, None]*prof[None]*Q*scale; tw = S["c"][:, None]*1.5*s[None]+S["c"][:, None]*3; a = np.arange(RING)/RING*2*np.pi; gr = 1+.20*np.cos(3*a)
    ca, sa = np.cos(a)*1.45*gr, np.sin(a)*.72*gr; c, q = np.cos(tw), np.sin(tw); U = B*c[..., None]+O*q[..., None]; W_ = -B*q[..., None]+O*c[..., None]
    V = N[..., None, :]+(U[..., None, :]*ca[:, None]+W_[..., None, :]*sa[:, None])*w[..., None, None]; return V.reshape(*N.shape[:-3], -1, 3)
def faces(M):
    i, j = np.meshgrid(np.arange(KN-1), np.arange(RING), indexing="ij"); q = np.stack([i*RING+j, i*RING+(j+1) % RING, (i+1)*RING+(j+1) % RING, (i+1)*RING+j], -1).reshape(-1, 4); return np.concatenate([q+m*KN*RING for m in range(M)])
def rest_attr(S): return tubes(S, rest_curve(S)*Q)/Q

PER = 34                                                    # threads per lock
def _spec_strands(S, seed=6):
    g = np.random.default_rng(seed); M = len(S["l"]); a = g.uniform(0, 6.28, (M, PER)); r = np.sqrt(g.uniform(.25, 1., (M, PER)))*np.where(g.random((M, PER)) < .16, g.uniform(1.3, 2.4, (M, PER)), 1.12); return a, r, g.uniform(.72, 1.10, (M, PER)), g.uniform(0, 6.28, (M, PER)), g.uniform(-1, 1, (M, PER)), g.random((M, PER))
def strands(S, N, seed=6):
    """nodes (T, M, K, 3) -> threads (T, M*PER*K, 3): every lock is a bundle of threads that fan out and close again at the tip"""
    a, r, ln, ph, wv, _ = _spec_strands(S, seed); M = len(S["l"]); s = np.linspace(0, 1, KN); out = np.zeros((len(N), M, PER, KN, 3), np.float32); T = np.gradient(N, axis=-2); T /= np.maximum(1e-9, np.linalg.norm(T, axis=-1))[..., None]; up = np.zeros_like(T); up[..., 0] = 1.; O = np.cross(T, up); O /= np.maximum(1e-6, np.linalg.norm(O, axis=-1))[..., None]; B = np.cross(T, O)
    prof = (.55+.45*np.sin(np.pi*np.minimum(1, s*1.15+.05)))*(1-.80*s**1.6); w = S["w"][:, None]*prof[None]*Q; tw = S["c"][:, None]*1.5*s[None]+S["c"][:, None]*3
    for j in range(PER):
        q = np.minimum(s[None]*ln[:, j:j+1], 1.)*(KN-1); i0 = np.minimum(np.floor(q).astype(int), KN-2); f = (q-i0)[None, ..., None]; m = np.arange(M)[:, None]; C = N[:, m, i0]*(1-f)+N[:, m, i0+1]*f; an = a[:, j:j+1]+tw+wv[:, j:j+1]*1.1*s[None]; e = r[:, j:j+1]*w*(1+.10*np.sin(s[None]*7+ph[:, j:j+1])); fly = np.where(r[:, j:j+1] > 1.25, 1., 0.)*s[None]**1.5*.10*Q*.32; u, v = np.cos(an)*1.45*(e+fly), np.sin(an)*.80*(e+fly); out[:, :, j] = C+B*u[None, ..., None]+O*v[None, ..., None]
    return out.reshape(len(N), -1, 3)
