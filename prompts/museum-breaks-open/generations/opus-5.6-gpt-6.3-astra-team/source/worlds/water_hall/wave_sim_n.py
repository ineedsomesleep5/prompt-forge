"""The great wave bursts out of its picture, falls, floods the hall: one simulation, seconds S0 (still in the picture) .. 0 (film frame 1) .. tau(150).
python wave_sim.py dx tag [look frames] [last film frame] [y end of the box] [export 0|1] [resume 0|1]"""
import sys; A = sys.argv[1:]; sys.argv = sys.argv[:1]
from liq_n import *
import json
HERE = os.path.dirname(os.path.abspath(__file__)); CACHE = "C:/Users/Guest/museum_water_cache/water_hall"
SPEED = [(1, .3), (14, 1.05), (44, 1.3), (50, 1.15), (57, .13), (71, .10), (78, 1.45), (150, 1.45)]; EARLY = [(-27, 2.95), (-14, 2.95), (-5, 2.0), (1, .3)]
def speed(f): return float(np.interp(f, [k[0] for k in SPEED], [k[1] for k in SPEED]))
def tau(f):
    """seconds of water time at film frame f, 0 at frame 1 (below 1: the frames of the plates)"""
    if f >= 1: n = int(f); return sum(speed(i+.5) for i in range(1, n))/30.+(f-n)*speed(n+.5)/30.
    return -sum(float(np.interp(i-.5, [k[0] for k in EARLY], [k[1] for k in EARLY])) for i in range(int(f)+1, 2))/30.
Z0, WHH = 2.4, 9.488; S0 = tau(-26)
@wp.kernel
def k_rnd(X: F1, Z: F1, k: V1, n: int, o: F1):
    p = wp.tid(); s = float(0.0)
    for i in range(n): s += wp.cos(k[i][0]*X[p]+k[i][1]*Z[p]+k[i][2])
    o[p] = s
class Rnd:
    """smooth random field over x, z, t: sum of waves"""
    def __init__(s, seed, scale, n=28, tscale=None):
        r = np.random.default_rng(seed); a = r.normal(0, 1, (n, 2)); a /= np.linalg.norm(a, axis=1)[:, None]; k = 2*np.pi/scale*r.uniform(.6, 1.5, n); s.k = a*k[:, None]; s.w = r.normal(0, 1, n)*2*np.pi/(tscale or scale/9.); s.p = r.uniform(0, 2*np.pi, n); s.n = n
    def __call__(s, X, Z, t):
        if np.size(X) > 3000 and np.ndim(X) == 1 and np.ndim(Z) == 1:
            X = np.asarray(X, np.float32); Z = np.asarray(Z, np.float32); a = [wp.array(np.ascontiguousarray(q), dtype=float) for q in (X, Z)]; o = wp.zeros(len(X), dtype=float); wp.launch(k_rnd, len(X), [*a, wp.array(np.stack([s.k[:, 0], s.k[:, 1], s.w*t+s.p], 1).astype(np.float32), dtype=wp.vec3), s.n, o]); return o.numpy()*(2/s.n)**.5
        o = 0
        for i in range(s.n): o = o+np.cos(s.k[i, 0]*X+s.k[i, 1]*Z+s.w[i]*t+s.p[i])
        return o*(2/s.n)**.5
R3 = [Rnd(10+i, 3.2) for i in range(4)]; R1 = [Rnd(20+i, 1.1) for i in range(4)]; R0 = [Rnd(30+i, .45) for i in range(4)]; RS = [Rnd(40+i, .22) for i in range(4)]
sm = lambda a, b, x: (lambda u: u*u*(3-2*u))(np.clip((x-a)/(b-a), 0, 1))
P = dict(U=7.2, g0=4., g1=12.5, ay=8., nz=.28, sq=.15, edge=1., rel=-.45, lipw=.8, liptb=5., lipa=.8, lipv=1.6, footv=2., clear=.75, slope=.38, jt=1., t0=.2, su=12.5, sh=4.3, pool=.75, pv=5.5, fa=2.6, fb=1.4, fc=.8)
P.update({k.split("=")[0]: float(k.split("=")[1]) for k in os.environ.get("WV", "").split(",") if "=" in k})
VER = 2; RP = .6      # RP: the texture forgets its stretch after so many seconds
def curtain(p):
    """ragged sheets that hang down from the edge of the lip: True = water"""
    import sculpt as sc
    g_ = np.arange(-8, 11.7, .1); c = np.array([sc._outline(q)[7] for q in g_], np.float32); x, D, z = p.T; lx = np.interp(D, g_, c[:, 0]); lz = np.interp(D, g_, c[:, 1]); u = lz+.25-z; m = (u > 0) & (u < 3.4) & (np.abs(x-lx) < 1.3) & (D > 1.8) & (D < 10.6); o = np.zeros(len(p), bool)
    if not m.any(): return o
    x, D, z, lx, u = x[m], D[m], z[m], lx[m], u[m]; n = lambda k, a, b, t=0.: R1[k](D*a, z*b, t); L = 3.1*np.clip(.30+.42*R3[0](D*1.3, 0*D, 2.)+.34*n(0, 1.1, .0)+.20*R0[0](D*.9, 0*D, 1.), .04, 1.)*np.clip((D-.3)/1.2, 0, 1)*np.clip((10.6-D)/1.5, 0, 1)
    xc = lx+.16*u+.16*n(1, .8, .25)*np.minimum(u, 1.); w = .13*(1-.6*u/np.maximum(L, .1)); hole = .62*n(2, 2.2, .35)+.55*R0[2](D*1.7, z*.22, 0.); o[m] = (u < L) & (np.abs(x-xc) < w) & (hole > -.55+1.25*u/np.maximum(L, .1)); return o
def tongue(p):
    """thin water that runs ahead on the marble: uneven edge"""
    x, D, z = p.T; E = 10.1+1.15*R3[1](x*.9, 0*x, 3.)+.75*R1[1](x*.7, 0*x, 1.)+.25*R0[1](x*.8, 0*x, 1.)-.9*np.exp(-(x/1.1)**2)-1.2*np.clip((x-2.)/3., 0, 1); h = .20*np.clip((E-D)/1.4, 0, 1)**.6*(1+.35*R1[3](x, D, 0.)); return (z < h) & (z > -.02) & (D > 5.) & (x > -8.6) & (x < 5.6)
def foot_edge(x, D, z):
    """the foot of the wave is no straight line: it lags and runs ahead by a metre, and leaves the bench free"""
    w = float(sm(7., 10., D))*np.clip((3.-z)/2., 0, 1); return (w*(1.0*np.clip(R3[0](x*.8, 0*x, 1.5), -1.2, 1.2)+.55*R1[0](x*.8, 0*x, 1.5)+.35+1.0*np.exp(-((x-.1)/1.2)**2))).astype(np.float32)
V4 = wp.array(dtype=wp.vec4)
@wp.func
def rnd(k: V4, x: float, z: float, t: float) -> float:
    s = float(0.0); n = k.shape[0]
    for i in range(n): q = k[i]; s += wp.cos(q[0]*x+q[1]*z+q[2]*t+q[3])
    return s*wp.sqrt(2.0/float(n))
@wp.kernel(module="unique")
def k_path(a: V1, v0: V1, c: V1, W: V1, tex: V1, t: float, g: float, nz: float, lipa: float, liptb: float, lipv: float, footv: float, r31: V4, r32: V4, r33: V4, r11: V4, r12: V4, r13: V4, r02: V4, X: V1, V: V1, tb: F1, ae: F1, sd: F1, C: M1, q0: V1, q1: V1):
    """Birth.at + Birth.dress on the card.  a = (x, z, second of birth), c = (number, white of the lip, noise)"""
    p = wp.tid(); q = t-a[p][2]; w = wp.min(q*2.5, 1.0); v = v0[p]; x = wp.vec3(a[p][0]+v[0]*q, v[1]*q, a[p][1]+v[2]*q-.5*g*q*q); A = x[0]+.6*x[1]; B = x[2]-.5*x[1]; e = nz*w
    u = wp.vec3(v[0]+e*(.60*rnd(r31, A, B, t)+.05*rnd(r11, A, B, t)), v[1]+e*(.60*rnd(r32, A, B, t)+.05*rnd(r12, A, B, t)), v[2]-g*q+e*(.60*rnd(r33, A, B, t)+.05*rnd(r13, A, B, t))); al = c[p][1]; qn = c[p][2]; foot = 0.0
    if t < -.05 and x[1] < -6.0 and x[2] < .95: fp = rnd(r32, x[0]*1.1, x[1]*.6, 0.0)*.5+rnd(r12, x[0]*.9, x[1]*.5, 0.0)*.4+rnd(r02, x[0], x[1]*.6, 0.0)*.25; foot = wp.clamp((.95-x[2])/.8, 0.0, 1.0)*wp.clamp((-x[1]-6.0)/3.0, 0.0, 1.0)*wp.clamp(.25+1.5*fp, 0.0, 1.0)*wp.clamp((x[2]-.02)/.10, .25, 1.0)
    b = wp.max(al, foot*wp.clamp(.55+.5*qn, 0.0, 1.0)); u = u+W[p]*(b*b*lipv); u = wp.vec3(u[0], u[1], u[2]+foot*wp.max(W[p][0], 0.0)*footv)
    X[p] = x; V[p] = u; ae[p] = wp.max(al, foot*wp.clamp(.5+.4*qn, 0.0, .8))*lipa; tb[p] = b*liptb; sd[p] = c[p][0]; C[p] = wp.mat33h(); q0[p] = tex[p]; q1[p] = tex[p]
@wp.kernel(module="unique")
def k_num(c: V1, key: I1, val: I1): p = wp.tid(); key[p] = int(c[p][0]*1.0e9); val[p] = p
@wp.kernel(module="unique")
def k_cellof(x: V1, val: I1, lo: wp.vec3, idx: float, n: wp.vec3, key: I1): p = wp.tid(); g = (x[val[p]]-lo)*idx; key[p] = (int(wp.clamp(g[0], 0.0, n[0]-1.0))*int(n[1])+int(wp.clamp(g[1], 0.0, n[1]-1.0)))*int(n[2])+int(wp.clamp(g[2], 0.0, n[2]-1.0))
@wp.kernel(module="unique")
def k_first8(x: V1, val: I1, key: I1, z0: float, m: I1, l: I1):
    p = wp.tid(); l[p] = val[p]; k = 1
    if p >= 8:
        if key[p-8] == key[p]: k = 0
    m[p] = k if x[val[p]][2] > z0 else 0
@wp.kernel(module="unique")
def k_pick(m: I1, off: I1, l: I1, o: I1):
    p = wp.tid()
    if m[p] == 1: o[off[p]] = l[p]
class Birth:
    """every drop of the great wave: where and when it comes through the picture so that at second 0 the wave of sculpt.py stands in the hall (paths of thrown water; the solver does the rest)"""
    def __init__(s, dx, seed=5):
        import sculpt as sc, hashlib; ks = ("x", "z", "vx", "vy", "vz", "t", "lip", "tex"); fn = CACHE+"/birth_%s.npz" % hashlib.md5((open(HERE+"/sculpt.py").read()+open(__file__).read().split('def curtain')[1].split('def at(')[0]+repr((dx, seed, VER, [P[q] for q in ("U", "g0", "ay", "sq")]))).encode()).hexdigest()[:10]; s.Y0 = 0.; s.i = 0
        if os.path.exists(fn): q = np.load(fn); [setattr(s, k, q[k]) for k in ks]; s.num = np.random.default_rng(9).random(len(s.t)).astype(np.float32); print("BIRTH from cache %.2f M" % (len(s.t)/1e6), flush=True); return
        r = np.random.default_rng(seed); O = np.array([(a, b, d) for a in (.25, .75) for b in (.25, .75) for d in (.25, .75)], np.float32); xs = np.arange(-9.7, 9.7, dx, np.float32); zs = np.arange(-2.6, 20.2, dx, np.float32); X, Z = [q.ravel() for q in np.meshgrid(xs, zs, indexing="ij")]; L = []; sc.volume()
        for D in np.arange(-6., 12.6, dx):
            C_ = np.stack([X+dx/2, np.full_like(X, D+dx/2), Z+dx/2], 1); sh_ = foot_edge(C_[:, 0], D, C_[:, 2]); d = sc.sdf(C_[:, 0], C_[:, 1]+sh_, C_[:, 2]); ex = (curtain(C_) | tongue(C_)) & (d > -.02); d = np.where(ex, -dx*3, d); k = d < dx*.9
            if not k.any(): continue
            c = np.stack([X[k], np.full(k.sum(), D, np.float32), Z[k]], 1); p = (c[:, None]+O[None]*dx).reshape(-1, 3)+r.uniform(-.2*dx, .2*dx, (len(c)*8, 3)).astype(np.float32); q = np.repeat((d[k] > -dx) & ~ex[k], 8); q[q] = sc.sdf(p[q, 0], p[q, 1]+foot_edge(p[q, 0], D, p[q, 2]), p[q, 2]) > 0; u = r.random(len(p)); q |= u > np.where(np.repeat(d[k] < -1.0, 8), .40, .80); L.append(p[~q].astype(np.float32))
        p = np.concatenate(L); x, D, z = p.T; g_ = np.arange(-8, 11.7, .1); lipc = np.array([sc._outline(q)[7] for q in g_], np.float32); k_ = [np.interp(D, g_, lipc[:, 0]), np.interp(D, g_, lipc[:, 1])]; sl = [np.interp(D, g_, np.gradient(lipc[:, i], .1)) for i in (0, 1)]; e2 = (x-k_[0])**2+(z-k_[1])**2; s.lip = np.sqrt(e2/(1+sl[0]**2+sl[1]**2)).astype(np.float32); s.lip = np.where(curtain(p), 0., s.lip).astype(np.float32); cx = np.interp(D, [-8, 6.4, 9.6, 11.7], [1.6, 1.2, -2.2, -5.4]); cz = np.interp(D, [-8, 6.4, 9.6, 11.7], [6.6, 7.4, 6.2, 1.6]); th_ = np.arctan2(x-cx, z-cz); th_ = th_+np.where(th_ > 2.6, -2*np.pi, 0.); rh = np.hypot(x-cx, z-cz); s.tex = np.stack([th_*4.2*.20+40, D*1.0, rh*.7], 1).astype(np.float32); U, g, ay = P["U"], P["g0"], P["ay"]; a = D/U; sD = (U-np.sqrt(np.maximum(U*U-4*.5*ay*D, 0.)))/ay; te = np.where(D > 0, -a, -sD); a = np.maximum(a, 1e-3)      # te: second of its birth
        b = sm(0, .75, a); xe = np.clip(x/(1+P["sq"]*a), -6.85, 6.85); ze = np.clip((1-b)*z+b*(2.75+8.45*np.clip((z+.6)/20.2, -.05, 1)), 2.48, 11.55); on = D > 0
        vx = np.where(on, (x-xe)/a, .12*x*0); vz = np.where(on, (z-ze)/a-.5*g*a, 0.); vz = np.maximum(vz, -9.)      # velocity at second 0
        s.x = xe.astype(np.float32); s.z = ze.astype(np.float32); s.vx = vx.astype(np.float32); s.vz = np.where(on, vz+g*a, 0.).astype(np.float32); s.vy = np.where(on, -U, -(U+ay*te)).astype(np.float32); s.t = te.astype(np.float32)
        o = np.argsort(s.t); [setattr(s, k, getattr(s, k)[o]) for k in ("x", "z", "vx", "vy", "vz", "t", "lip", "tex")]; s.i = 0; s.num = np.random.default_rng(9).random(len(o)).astype(np.float32); os.makedirs(CACHE, exist_ok=True); np.savez(fn+".tmp.npz", **{q: getattr(s, q) for q in ks}); os.replace(fn+".tmp.npz", fn); print("BIRTH %.2f M drops = %.0f m3, seconds %.2f .. %.2f" % (len(o)/1e6, len(o)*dx**3/8, s.t[0], s.t[-1]), flush=True)
    def at(s, t, j=None):
        """places and velocities on the thrown paths at second t (t before the release)"""
        j = np.searchsorted(s.t, t) if j is None else j; q = (t-s.t[:j]).astype(np.float32); g = P["g0"]; w = np.minimum(q*2.5, 1.); X = np.stack([s.x[:j]+s.vx[:j]*q, s.Y0+s.vy[:j]*q, s.z[:j]+s.vz[:j]*q-.5*g*q*q], 1); V = np.stack([s.vx[:j], s.vy[:j], s.vz[:j]-g*q], 1)
        N = [.60*R3[k](X[:, 0]+.6*X[:, 1], X[:, 2]-.5*X[:, 1], t)+.05*R1[k](X[:, 0]+.6*X[:, 1], X[:, 2]-.5*X[:, 1], t) for k in (1, 2, 3)]; V += np.stack(N, 1).astype(np.float32)*(P["nz"]*w)[:, None]; return X.astype(np.float32), V.astype(np.float32)
    def dry(s, E):
        """takes the foot of the wave away beyond E metres from the wall (uneven edge), the wave above it stays"""
        a = np.maximum(-s.t, 0); D = P["U"]*a; x = s.x+s.vx*a; z = s.z+s.vz*a-.5*P["g0"]*a*a; e = E+.30*R3[0](x*.35, z*.9, 1.5)+.12*R1[0](x*.5, z*1.3, 1.5); k = ~((s.t < 0) & (D > e+.9*np.maximum(.9-z, 0)) & (z < 3.2+.4*(D-e))); P["footv"] = 0.; [setattr(s, q, getattr(s, q)[k]) for q in ("x", "z", "vx", "vy", "vz", "t", "lip", "tex", "num")]; print("DRY FLOOR: %.2f M of %.2f M drops left" % (k.sum()/1e6, len(k)/1e6), flush=True)
    def dress(s, S, N0, k, X, t):
        """white water along the edge of the lip, texture combed round the barrel"""
        n = S.N-N0; k = k[:n]; X = X[:n]; wp.copy(S.sd, wp.array(s.num[k], dtype=float), N0, 0, n); l = s.lip[k]; T = s.tex[k]; q = R1[0](T[:, 0]*1.4, T[:, 1], 0.)*.5+R0[0](T[:, 0]*1.4, T[:, 1], 0.)*.4+R3[0](T[:, 0]*1.4, T[:, 1], 0.)*.4; lw = P["lipw"]*(1.15+.55*sm(6.5, 9.5, T[:, 1])); a = (np.clip((lw*(1+.8*q)-l)/(P["lipw"]*1.2), 0, 1)*sm(.3, 1.5, T[:, 1])).astype(np.float32); fp = R3[2](X[:, 0]*1.1, X[:, 1]*.6, 0.)*.5+R1[2](X[:, 0]*.9, X[:, 1]*.5, 0.)*.4+R0[2](X[:, 0], X[:, 1]*.6, 0.)*.25; foot = np.clip((.95-X[:, 2])/.8, 0, 1)*np.clip((-X[:, 1]-6.)/3., 0, 1)*(t < -.05)*np.clip(.25+1.5*fp, 0, 1)*np.clip((X[:, 2]-.02)/.10, .25, 1); b = np.maximum(a, foot*np.clip(.55+.5*q, 0, 1)); wp.copy(S.ae, wp.array(np.maximum(a, foot*np.clip(.5+.4*q, 0, .8)).astype(np.float32)*P["lipa"], dtype=float), N0, 0, n); wp.copy(S.tb, wp.array(b.astype(np.float32)*P["liptb"], dtype=float), N0, 0, n)
        # the water of the edge is torn: knots of half a metre fly on their own
        if P["lipv"] > 0:
            W = np.stack([.55*R0[i](T[:, 1]*1.1, T[:, 0]*.5, 3.)+.30*R1[i](T[:, 1], T[:, 0]*.7, 3.)+.75*RS[i](T[:, 1]*1.1, T[:, 0]*.35, 3.) for i in (0, 1, 2)], 1); W[:, 2] = -np.abs(W[:, 2])*1.1+.25; V = S.pv[N0:N0+n].numpy(); V += (W*(b*b)[:, None]*P["lipv"]).astype(np.float32); V[:, 2] += foot*np.maximum(W[:, 0], 0)*P["footv"]; wp.copy(S.pv, wp.array(V, dtype=wp.vec3), N0, 0, n)
        h = wp.array(s.tex[k].astype(np.float32), dtype=wp.vec3); wp.copy(S.r0, h, N0, 0, n); wp.copy(S.r1, h, N0, 0, n)
    def stand_old(s, S):
        """all drops on their paths at this second; over-full cells are thinned, so nothing bursts when the solver takes over"""
        t = S.t; X, V = s.at(t); j = len(X); c = np.floor((X-S.lo)/S.dx).astype(np.int64); n = S.nn; key = (c[:, 0]*n[1]+c[:, 1])*n[2]+c[:, 2]; r = s.num[:j]; o = np.lexsort((r, key)); k = key[o]; first = np.r_[True, k[1:] != k[:-1]]; st = np.maximum.accumulate(np.where(first, np.arange(j), 0)); rank = np.arange(j)-st; keep = np.sort(o[rank < 8]); X, V = X[keep], V[keep]; ok = X[:, 2] > S.lo[2]+2.1*S.dx
        S.N = 0; kk = keep[ok]; S.add(X[ok], V[ok]); s.dress(S, 0, kk, X[ok], t); return j
    def upload(s):
        """what never changes about the drops born before the release"""
        T0 = time.time(); j = np.searchsorted(s.t, P["rel"]+.01); T = s.tex[:j]; l = s.lip[:j]; q = R1[0](T[:, 0]*1.4, T[:, 1], 0.)*.5+R0[0](T[:, 0]*1.4, T[:, 1], 0.)*.4+R3[0](T[:, 0]*1.4, T[:, 1], 0.)*.4; lw = P["lipw"]*(1.15+.55*sm(6.5, 9.5, T[:, 1])); a = np.clip((lw*(1+.8*q)-l)/(P["lipw"]*1.2), 0, 1)*sm(.3, 1.5, T[:, 1])
        W = np.stack([.55*R0[i](T[:, 1]*1.1, T[:, 0]*.5, 3.)+.30*R1[i](T[:, 1], T[:, 0]*.7, 3.)+.75*RS[i](T[:, 1]*1.1, T[:, 0]*.35, 3.) for i in (0, 1, 2)], 1); W[:, 2] = -np.abs(W[:, 2])*1.1+.25; v = lambda *c: wp.array(np.stack(c, 1).astype(np.float32), dtype=wp.vec3)
        s.G = (v(s.x[:j], s.z[:j], s.t[:j]), v(s.vx[:j], s.vy[:j], s.vz[:j]), v(s.num[:j], a, q), v(*W.T), v(*T.T)); f = lambda r: wp.array(np.concatenate([r.k, r.w[:, None], r.p[:, None]], 1).astype(np.float32), dtype=wp.vec4); s.K = [f(r) for r in (R3[1], R3[2], R3[3], R1[1], R1[2], R1[3], R0[2])]; print("UPLOAD %.1f M drops %.1fs" % (j/1e6, time.time()-T0), flush=True)
    def stand(s, S):
        """all drops on their paths at this second; at most 8 in a cell (the 8 with the smallest numbers), so nothing bursts when the solver takes over"""
        if getattr(s, "G", None) is None: s.upload()
        t = S.t; j = min(int(np.searchsorted(s.t, t)), len(s.G[0]), S.cap); S.N = 0
        if j < 1: return 0
        wp.launch(k_path, j, [*s.G, float(t), P["g0"], P["nz"], P["lipa"], P["liptb"], P["lipv"], P["footv"], *s.K, S.x, S.pv, S.tb, S.ae, S.sd, S.C, S.r0, S.r1]); wp.launch(k_num, j, [s.G[2], S.key, S.val]); wp.utils.radix_sort_pairs(S.key, S.val, j); wp.launch(k_cellof, j, [S.x, S.val, S.vlo, S.idx, S.vn, S.key]); wp.utils.radix_sort_pairs(S.key, S.val, j)
        m, l, o = [wp.zeros(j, dtype=wp.int32) for _ in range(3)]; wp.launch(k_first8, j, [S.x, S.val, S.key, float(S.lo[2]+2.1*S.dx), m, l]); wp.utils.array_scan(m, o, inclusive=False); n = int(o[-1:].numpy()[0]+m[-1:].numpy()[0]); i = wp.zeros(max(1, n), dtype=wp.int32); wp.launch(k_pick, j, [m, o, l, i]); S._order(i, n); S.N = n; return j
    def release(s, S): j = s.stand(S); s.G = None; print("RELEASE at %.2f s: %.2f M of %.2f M drops, %.0f m3" % (S.t, S.N/1e6, j/1e6, S.N*S.dx**3/8), flush=True); return j
    def early(s, S, T, h=1/36.):
        """before the solver: the wave grows out of the picture on its paths, only spray is worked out"""
        while S.t < T-1e-6: dt = min(h, T-S.t); S.t += dt; s.stand(S); S.A = wp.vec3(*pull(S.t)); S.ghost(dt)
    def hook(s, S, dt):
        if S.t < P["rel"]-1e-4: return
        if s.i == 0: s.i = s.release(S)
        j = np.searchsorted(s.t, S.t+dt); i = s.i; s.i = j
        if j <= i: return
        x, z, t = s.x[i:j], s.z[i:j], s.t[i:j]; q = (S.t+dt-t); n3 = [r(x, z, S.t+dt) for r in R3]; n1 = [r(x, z, S.t+dt) for r in R1]; n0 = [r(x, z, S.t+dt) for r in R0]; e = P["nz"]; N = [e*(.60*n3[k]+.05*n1[k]) for k in (1, 2, 3)]
        v = np.stack([s.vx[i:j]+N[0], s.vy[i:j]+N[1], s.vz[i:j]+N[2]], 1); p = np.stack([x, S.dx*2-q*7., z], 1); N0 = S.N; S.add(p, v); s.dress(S, N0, np.arange(i, j), p, S.t)
class Surge:
    """the second surge: thrown freely out of the picture, layer by layer, nothing pushes it"""
    def __init__(s, dx): s.h = dx/2; s.a = 0.; s.r = np.random.default_rng(8); x = np.arange(-6.95, 6.95, s.h); z = np.arange(2.48, 9.4, s.h); s.X, s.Z = [q.ravel().astype(np.float32) for q in np.meshgrid(x, z, indexing="ij")]
    def hook(s, S, dt):
        t1 = S.t+dt; U = P["su"]
        if t1 < P["jt"] or S.t > TEND: return
        t0 = max(S.t, P["jt"]); n = int((t1-P["jt"])*U/s.h)-int((t0-P["jt"])*U/s.h); k0 = int((t0-P["jt"])*U/s.h)
        for k in range(k0+1, k0+n+1):
            tb = P["jt"]+k*s.h/U; q = (tb-P["jt"]); up = min(1., q/.30); e = np.clip((TEND-tb)/.6, 0, 1); H = (P["sh"]*(up**.6)*(1.-.45*float(sm(.9, 1.9, q)))+.2)*e; c = np.clip((6.95-np.abs(s.X))/1.3, 0, 1)**.5; T_ = tb*U
            top = Z0+H*(1+.13*R3[0](s.X*.8, 0*s.X+T_*.6, 0.)+.045*R1[0](s.X, 0*s.X+T_*.7, 0.)+.018*R0[0](s.X, 0*s.X+T_, 0.))*(.45+.55*c); m = s.Z < top
            if not m.any(): continue
            x, z = s.X[m], s.Z[m]; g = np.clip((z-Z0)/5., 0, 1); j = s.r.uniform(-.2, .2, (len(x), 3)).astype(np.float32)*s.h
            v = np.stack([.9*R3[1](x, z+T_, 0.)+.5*R1[1](x, z+T_, 0.), -U*(1+.10*g+.05*R3[2](x, z+T_, 0.)+.03*R1[2](x, z+T_, 0.)), (1.6-2.2*(1-g))*np.exp(-q*1.2)+.7*R3[3](x, z+T_, 0.)+.45*R1[3](x, z+T_, 0.)], 1).astype(np.float32); a = t1-tb; p = np.stack([x, np.full_like(x, S.dx*1.5), z], 1)+j; p += v*a; N0 = S.N; S.add(p.astype(np.float32), v)
            if S.N > N0: d = np.clip(1-(top[m]-z)/(.5+.4*R1[0](x, z*0+T_, 1.)).clip(.15), 0, 1); wp.copy(S.ae, wp.array((d[:S.N-N0]*.35).astype(np.float32), dtype=float), N0, 0, S.N-N0)
@wp.kernel(module="unique")
def k_kick(x: V1, v: V1, tb: F1, ae: F1, xw: float, w: float, y0: float, y1: float, vk: float, g: float):
    """the water in the corner is thrown up the wall: torn along the wall, so that it opens into sheets and threads"""
    i = wp.tid(); p = x[i]; d = (xw-p[0])/w
    if d > 1.0 or p[1] < y0 or p[1] > y1: return
    s = wp.uint32(55); y = p[1]; e = wp.smoothstep(y0, y0+2.2, y)*wp.smoothstep(y1, y1-2.0, y); n = .80+.80*wp.noise(s, wp.vec3(y*.42, 1.5, 0.0))+.55*wp.noise(s, wp.vec3(y*1.3, 7.5, 0.0))+.42*wp.noise(s, wp.vec3(y*3.9, 3.5, d*1.2))+.26*wp.noise(s, wp.vec3(y*8.5, 5.5, d*2.0)); t = vk*e*wp.clamp(n, 0.0, 1.2)*(1.0-.35*d*d)
    if v[i][2] < t: u = v[i]; v[i] = wp.vec3(u[0]*(1.0-g)-g*(.55+1.5*wp.max(0.0, wp.noise(s, wp.vec3(y*1.1, 11.5, 0.0)))+.7*d), u[1]*(1.0-.6*g)+g*2.2*wp.noise(s, wp.vec3(y*1.7, 14.5, d)), u[2]+(t-u[2])*g); tb[i] = wp.max(tb[i], 7.0*g); ae[i] = wp.max(ae[i], .55*g)
WK = dict(t0=1.28, t1=1.62, w=.60, y0=-16.6, y1=-6.6, v=11.); WK.update({k.split("=")[0]: float(k.split("=")[1]) for k in os.environ.get("KICK", "").split(",") if "=" in k})
def kick(S, dt):
    if WK["t0"] <= S.t < WK["t1"] and WK["v"] > 0: wp.launch(k_kick, S.N, [S.x, S.pv, S.tb, S.ae, 10., WK["w"], WK["y0"], WK["y1"], WK["v"], float(1-np.exp(-dt*28.))])
@wp.kernel(module="unique")
def k_age(l: wp.array(dtype=wp.vec2), d: float): p = wp.tid(); l[p] = wp.vec2(l[p][0]-d, l[p][1])
@wp.kernel(module="unique")
def k_slab(x: V1, v: V1, y0: float, h: float, n: wp.array(dtype=float), s: wp.array(dtype=float)): p = wp.tid(); i = wp.clamp(int((x[p][1]-y0)/h), 0, s.shape[0]-1); wp.atomic_add(s, i, v[p][1]); wp.atomic_add(n, i, 1.0)
@wp.kernel(module="unique")
def k_brake(x: V1, v: V1, y0: float, h: float, m: wp.array(dtype=float), g: float): p = wp.tid(); a = (x[p][1]-y0)/h-.5; i = wp.clamp(int(a), 0, m.shape[0]-2); u = wp.clamp(a-float(i), 0.0, 1.0); q = v[p]; v[p] = wp.vec3(q[0], q[1]-g*(m[i]*(1.0-u)+m[i+1]*u), q[2])
def brake(S, dt):
    """after the last surge the current through the hall comes to rest, slice by slice; the waves on it go on.  So the water still stands before the picture when we dive"""
    k = 3.2*float(sm(TEND-.15, TEND+.35, S.t))
    if k <= 0 or S.N < 1: return
    y0 = float(S.lo[1]); h = 1.5; m = int(-y0/h)+2; n_, s_ = [wp.zeros(m, dtype=float) for _ in range(2)]; wp.launch(k_slab, S.N, [S.x, S.pv, y0, h, n_, s_]); a = s_.numpy()/np.maximum(n_.numpy(), 1.); a = np.convolve(np.pad(a, 1, mode="edge"), (.25, .5, .25), "valid"); wp.launch(k_brake, S.N, [S.x, S.pv, y0, h, wp.array(a.astype(np.float32), dtype=float), float(1-np.exp(-k*dt))])
@wp.kernel(module="unique")
def k_occ(x: V1, lo: wp.vec3, h: float, nx: int, ny: int, nz: int, o: wp.array(dtype=wp.int32)):
    p = wp.tid(); a = (x[p]-lo)/h; i = int(a[0]); j = int(a[1]); k = int(a[2])
    if a[1] >= 0.0 and i >= 0 and i < nx and j < ny and k >= 0 and k < nz: o[(i*ny+j)*nz+k] = 1
WELL = dict(on=1., t0=.12, t1=.75, h=2.0, y=-10., every=.03, last=-9., n=0); WELL.update({k.split("=")[0]: float(k.split("=")[1]) for k in os.environ.get("WELL", "").split(",") if "=" in k})
def well(S, dt):
    """behind the last surge no bare floor may open before the picture: empty places near the floor are filled up again, out of sight behind the waves, with water that moves like its neighbours"""
    W = WELL; t = S.t; d = S.dx
    if not W["on"] or not TEND-W["t0"] < t < TEND+W["t1"] or t < W["last"]+W["every"] or S.N < 1: return
    W["last"] = t; j0 = int(round((W["y"]-S.lo[1])/d)); j1 = int(round((-2*d-S.lo[1])/d)); lo = np.array([S.lo[0], S.lo[1]+j0*d, S.lo[2]]); nx, ny, nz = int(S.nn[0]), j1-j0, int((W["h"]*1.5-S.lo[2])/d)
    o = wp.zeros(nx*ny*nz, dtype=wp.int32); wp.launch(k_occ, S.N, [S.x, wp.vec3(*map(float, lo)), float(d), nx, ny, nz, o]); o = o.numpy().reshape(nx, ny, nz) > 0
    n_, s_ = [wp.zeros(ny+1, dtype=float) for _ in range(2)]; wp.launch(k_slab, S.N, [S.x, S.pv, float(lo[1]), float(d), n_, s_]); v = (s_.numpy()/np.maximum(n_.numpy(), 1.))[:ny]; v = np.convolve(np.pad(v, 10, mode="edge"), np.ones(21)/21, "valid")
    X, Y, Z = [lo[a]+(np.arange(k)+.5)*d for a, k in ((0, nx), (1, ny), (2, nz))]; XX, YY = np.meshgrid(X, Y, indexing="ij"); k = np.clip((Y-W["y"])/3.5, 0, 1); H = (W["h"]*(1+.16*R3[0](XX.ravel(), YY.ravel(), 1.)+.05*R1[0](XX.ravel(), YY.ravel(), 1.))).reshape(nx, ny)*(k*k*(3-2*k))
    m = ~o & (Z[None, None] < H[:, :, None]) & (S.solid_np[:, j0:j1, :nz] == 0); c = np.argwhere(m)
    if not len(c): return
    q = np.array([(a, b, e) for a in (.25, .75) for b in (.25, .75) for e in (.25, .75)]); p = (c[:, None]+q[None]).reshape(-1, 3)+S.rng.uniform(-.2, .2, (len(c)*8, 3)); u = np.zeros((len(p), 3), np.float32); u[:, 1] = np.repeat(v[c[:, 1]], 8); S.add((lo+p*d).astype(np.float32), u); W["n"] += len(p); print("WELL t %.2f  +%.2fM drops" % (t, len(p)/1e6), flush=True)
STAY = dict(on=1., t0=1.72, tu=2.45, t1=3.9, h=1.25, y0=-45., y1=-5., every=.03, last=-9., n=0, a=.12, b=.38); STAY.update({k.split("=")[0]: float(k.split("=")[1]) for k in os.environ.get("STAY", "").split(",") if "=" in k})
def stay(S, dt):
    """backward flood: the water of the slam stays in the hall.  Without this it ran out of the open end, the floor was dry in 1710..1716 and the wave shot in from behind the camera at 1717.  Empty places near the floor are filled from below, hidden under the breaking wave, until the second surge has come"""
    W = STAY; t = S.t; d = S.dx
    if not W["on"] or not W["t0"] < t < W["t1"] or t < W["last"]+W["every"] or S.N < 1: return
    W["last"] = t; h0 = W["h"]*float(sm(W["t0"], W["tu"], t)); j0 = int(round((W["y0"]-S.lo[1])/d)); j1 = int(round((W["y1"]-S.lo[1])/d)); j0 = max(j0, 1); lo = np.array([S.lo[0], S.lo[1]+j0*d, S.lo[2]]); nx, ny, nz = int(S.nn[0]), j1-j0, int((W["h"]*1.5-S.lo[2])/d)
    o = wp.zeros(nx*ny*nz, dtype=wp.int32); wp.launch(k_occ, S.N, [S.x, wp.vec3(*map(float, lo)), float(d), nx, ny, nz, o]); o = o.numpy().reshape(nx, ny, nz) > 0
    n_, s_ = [wp.zeros(ny+1, dtype=float) for _ in range(2)]; wp.launch(k_slab, S.N, [S.x, S.pv, float(lo[1]), float(d), n_, s_]); v = (s_.numpy()/np.maximum(n_.numpy(), 1.))[:ny]; v = np.clip(.30*np.convolve(np.pad(v, 20, mode="edge"), np.ones(41)/41, "valid"), -5., 5.)
    X, Y, Z = [lo[a]+(np.arange(k)+.5)*d for a, k in ((0, nx), (1, ny), (2, nz))]; XX, YY = np.meshgrid(X, Y, indexing="ij"); k = np.clip((W["y1"]-Y)/4., 0, 1); a3 = R3[0](XX.ravel(), YY.ravel(), t*.8).reshape(nx, ny); a1 = R1[0](XX.ravel(), YY.ravel(), t).reshape(nx, ny); H = h0*(1+.22*a3+.09*a1)*(k*k*(3-2*k))
    m = ~o & (Z[None, None] < H[:, :, None]) & (S.solid_np[:, j0:j1, :nz] == 0); c = np.argwhere(m)
    if not len(c): return
    q = np.array([(a, b, e) for a in (.25, .75) for b in (.25, .75) for e in (.25, .75)]); p = (c[:, None]+q[None]).reshape(-1, 3)+S.rng.uniform(-.2, .2, (len(c)*8, 3)); u = np.zeros((len(p), 3), np.float32); u[:, 1] = np.repeat(v[c[:, 1]], 8); N0 = S.N; S.add((lo+p*d).astype(np.float32), u); W["n"] += len(p)
    if S.N > N0: e = np.repeat(np.clip(W["a"]+W["b"]*a1[c[:, 0], c[:, 1]]+W["b"]*.6*a3[c[:, 0], c[:, 1]], 0, .8), 8)*(1-.6*float(sm(2.4, 3.1, t))); wp.copy(S.ae, wp.array(e[:S.N-N0].astype(np.float32), dtype=float), N0, 0, S.N-N0)      # churned, white in patches
    print("STAY t %.2f  +%.2fM drops, %.1fM in all, N %.1fM" % (t, len(p)/1e6, W["n"]/1e6, S.N/1e6), flush=True)
RATE0 = float(os.environ.get('RATE', '60')); CALMR = float(os.environ.get('CALMR', '.12'))
def quiet(S, dt):
    """behind the great surge the sea throws less spray, and what hangs in the air comes down"""
    if S.t < P["rel"]: return
    k = float(sm(1.90, 2.06, S.t)); S.emit["rate"] = RATE0*(S.dx/.1)**3*(1-(1-CALMR)*k)
    if k > 0 and S.F: wp.launch(k_age, S.F, [S.flf, float(1.1*k*dt)])
def pull(t):
    """gravity: hangs before second 0, then falls hard and towards us, normal again after the slam"""
    k = float(sm(-.05, .35, t)); e = float(sm(1.45, 1.05, t)); return (0., -P["ay"]*float(sm(0., .12, t))*e, -(P["g0"]+(P["g1"]-P["g0"])*k)*e-9.81*(1-e))
TEND = tau(119); JT = .62
def jet(X, Z, t):
    """after the wave: the sea runs in through the picture (as in version 1, so that the flood keeps its level) and dries up before we dive"""
    e = float(np.clip((TEND-t)/.55, 0, 1)); e = e*e*(3-2*e); r = float(np.clip((t-JT)/.30, 0, 1))*(.35+.65*e); hm = .3+4.9*e
    if t < JT or e <= 0: z = np.zeros_like(X); return z, z, z, z
    c = np.clip((7-np.abs(X))/1.6, 0, 1); top = Z0+hm*(.62+.28*R3[0](X, 0*Z, t*.35)+.14*R1[0](X, 0*Z, t*.5))*(.35+.65*c); v = 13.5*(1+.20*R3[1](X, Z, t*.6)+.14*R1[1](X, Z, t*.7))*r
    return ((np.abs(X) < 6.95) & (Z > Z0+.03) & (Z < top)).astype(np.float32), .8*R3[2](X, Z, t)+.4*R1[2](X, Z, t), -v, .8*R3[3](X, Z, t)+.4*R1[3](X, Z, t)
FAST = os.environ.get("RUN", "main") in ("flood", "back"); RPF = float(os.environ.get("RPF", ".50"))
PER = (float(os.environ.get("PER0", ".34")), float(os.environ.get("PER1", ".80"))); _T = np.linspace(-4., 14., 18001); _u = np.clip((_T-3.15)/.75, 0, 1); _p = PER[0]+(PER[1]-PER[0])*_u*_u*(3-2*_u); _F = np.cumsum(1/_p)*(_T[1]-_T[0]); _F -= np.interp(.15, _T, _F)      # flood: short while the surge races (foam is not drawn out), long when the sea has calmed down (no boiling)
VARP = os.environ.get("RUN", "main") == "flood" and "RPF" not in os.environ
def phase(T):
    """turns of the two texture places: long in the standing wave, short (RPF) where water is torn (flood; from 1.05 s on in the slam), so that foam is never drawn out much over 2 to 1"""
    if VARP: return float(np.interp(T, _T, _F))
    return (T-.15)/RPF if FAST else ((T-.15)/RP if T < 1.05 else 1.5+(T-1.05)/RPF)
def rests(T):
    """seconds at which one of the two is laid anew: place 1 at whole turns, place 0 half way (each while its share is 0)"""
    inv = lambda q: float(np.interp(q, _F, _T)) if VARP else .15+q*RPF if FAST else (.15+q*RP if q < 1.5 else 1.05+(q-1.5)*RPF); return [w for w in ((inv(i*.5), 1 if i % 2 == 0 else 0) for i in range(90)) if w[0] > T+1e-6]
def frames(q): return sorted({f for p in q.split(",") if p for f in (range(int(p.split(":")[0]), int(p.split(":")[1])+1) if ":" in p else [int(p)])})
def GT(f):
    """second of the wave in the storm (frames 1498..1544): it keeps moving all the time, breaks over the camera at 1543"""
    return float(np.interp(f, (1471, 1500, 1516, 1531, 1537, 1543, 1546), (-.62, -.40, -.10, .20, .48, 1.12, 1.40)))
def BT(f):
    """second of the wave played backward (1684..1734): the hall is full (1684..1710), the flood runs back, the wave stands up and goes back into the picture"""
    return float(np.interp(f, (1684, 1692, 1700, 1706, 1710, 1713, 1716, 1718, 1720, 1722, 1724, 1726, 1728, 1730, 1732, 1734), (5.75, 5.20, 4.60, 4.05, 3.55, 3.08, 2.50, 2.02, 1.62, 1.30, 1.0, .70, .28, -.35, -1.15, -2.02)))
if __name__ == "__main__":
    DX = float(A[0]) if A else .125; TAG = A[1] if len(A) > 1 else "t"; LOOK = frames(A[2]); YE = float(A[3]) if len(A) > 3 else -32.; EXP = len(A) > 4 and A[4] == '1'; T0 = time.time(); OUT = HERE+"/tests/sim_"+TAG; os.makedirs(OUT, exist_ok=True); os.makedirs(CACHE+"/"+TAG, exist_ok=True)
    RUN = os.environ.get("RUN", "main"); FLOOD = RUN == "flood"; BACK = RUN == "back"; P.update(dict(jt=1.45, sh=5.2) if BACK else {}); TEND = 5.0 if BACK else (tau(float(os.environ.get('LASTIN', '107'))) if FLOOD else TEND); MAXS = float(os.environ.get("MAXS", "1500")); SAVE = float(os.environ.get("SAVE", "420")); TS = time.time(); JT = P["jt"] if FLOOD else .62
    CAM = json.load(open(HERE+"/data/cam_%s.json" % ("hall" if RUN in ("main", "flood") else "storm"))); k = (.1/DX)**3; SC = 1.25 if RUN == "hero" else 1.
    if SC != 1:
        for c in CAM.values(): m_ = np.array(c["m"]); m_[:3, 3] /= SC; c["m"] = m_.tolist()
    clock = dict(main=tau, flood=tau, hero=GT, back=BT)[RUN]; name = lambda f: CACHE+"/"+TAG+"/%s_%04d.w" % (("h", f+100) if RUN in ("main", "flood") else ("s", f))
    ck = CACHE+"/state_%s.npz" % TAG; RES = os.environ.get("RES") == "1" and os.path.exists(ck)
    # every film frame on the way is a step of the list (guards), only LOOK is written
    a_, b_ = min(LOOK), max(LOOK); J = sorted((clock(f), f) for f in range(a_, b_+1)); HV = [clock(f) for f in LOOK if RES and os.path.exists(name(f))]; J = [(T, f) for T, f in J if not HV or T > max(HV)+1e-6]      # go on behind the last moment that is on the disk
    PART = RUN == "main" and len(J) > 0 and J[0][1] <= 17 and J[-1][1] > 22      # until frame 22 the water has not come far: a shorter box saves 2.5 GB of the card, then a new start with the whole hall
    if PART: YE = YE+DX*int(max(0., -22.5-YE)/DX+1e-6); J = [q for q in J if q[1] <= 22]; os.environ["CAP"] = "7.2"; print("SHORT BOX until frame", J[-1][1], flush=True)
    if RUN == "main" and J and J[0][1] > 23: os.environ["CAP"] = "6.95"      # no more drops are born
    S = Liq((-10, YE, 0), (10, 1.2, 12.6 if FLOOD else 20.6), DX, cap=int(min(75e6, float(os.environ.get('CAP', '13'))*1e6*k+1e6)), fcap=int(min(24e6, 9e6*k**.67)))
    X, Y, Z = S.cells(); op = (np.abs(X) < 7.3) & (Z > Z0+.02) & (Z < Z0+WHH+.6); q = S.solid_np; YP = .05+4*DX; q |= np.broadcast_to((Y > 0) & ~op, q.shape).astype(np.uint8); q |= np.broadcast_to((Y > YP) & op, q.shape).astype(np.uint8); q[:, :3] = 0; S.commit()
    S.shr = float(os.environ.get('SHR', '.85')); BI = Birth(DX) if not FLOOD else None; (BI.dry(float(os.environ.get("FOOT", "5.0"))) if RUN == "hero" else None); SU = Surge(DX) if FLOOD or BACK else None; S.t = min(P['rel'], J[0][0]-.12) if BI else P["t0"]
    def hook(q, dt): q.A = wp.vec3(*(pull(q.t+dt*.5) if BI else (0., 0., -9.81))); (BI or SU).hook(q, dt); ((SU.hook(q, dt), stay(q, dt)) if BACK else None); ((kick(q, dt), brake(q, dt), well(q, dt)) if FLOOD else None); (quiet(q, dt) if FLOOD or BACK else None)
    S.emit = dict(rate=float(os.environ.get('RATE', '60'))*(DX/.1)**3, tlo=1.5, thi=8., vlo=4., vhi=14., crest=1.3, maxper=6); S.wind = (0., 1.6, 1.4)
    if FLOOD: S.air = (P["fa"], P["fb"], P["fc"])
    if RES: S.load(ck); (setattr(BI, 'i', int(np.searchsorted(BI.t, S.t)) if S.t > P["rel"]+1e-3 else 0) if BI else None)
    elif FLOOD:      # a shallow sea already runs through the hall; the second surge comes at second jt
        ho = P["pool"]*(1+.30*R3[0](X, Y, 0.)+.16*R1[0](X, Y, 0.)); S.fill(np.broadcast_to((Z > 0) & (Z < ho) & (Y < -.3), S.solid_np.shape)); p_ = S.x[:S.N].numpy(); a_ = [R3[i](p_[:, 0], p_[:, 1], 1.)*1.1+R1[i](p_[:, 0], p_[:, 1], 1.)*.8 for i in (1, 2, 3)]; wp.copy(S.pv, wp.array(np.stack([a_[0], a_[1]-P["pv"], np.abs(a_[2])*.8*(p_[:, 2]/P["pool"]).clip(0, 1)], 1).astype(np.float32), dtype=wp.vec3), 0, 0, S.N); print("POOL %.2f M" % (S.N/1e6), flush=True)
    RT = rests(S.t)
    def go(T):
        if BI and S.t < P["rel"]-1e-4: BI.early(S, min(T, P["rel"]))
        if T <= S.t+1e-6: return
        while RT and RT[0][0] <= T: r, w = RT.pop(0); S.advance(r-S.t, hook) if r > S.t+1e-6 else None; S.rest(w)
        if T > S.t+1e-6: S.advance(T-S.t, hook)
    CK = sorted(map(int, CAM))
    def camp(f): f = min(max(f, CK[0]), CK[-1]); a = int(np.floor(f)); u = f-a; p = lambda q: np.array(CAM[str(q)]["m"])[:3, 3]; return p(a)*(1-u)+p(min(CK[-1], a+1))*u
    def target(f0, f1, clear, slope, core):
        """highest allowed water over x, y so that the camera of frames f0..f1 stays dry"""
        T = np.full((S.nn[0], S.nn[1]), 99.); X, Y, _ = S.cells()
        for q in np.arange(f0, f1+.01, .5): c = camp(q); T = np.minimum(T, c[2]-clear+slope*np.maximum(0, np.hypot(X[:, :, 0]-c[0], Y[:, :, 0]-c[1])-core))
        return np.maximum(T, .25)
    VAR = [(q.split(":")[0], *map(float, q.split(":")[1:])) for q in os.environ.get("CALM", "x:.20:.15:.35").split(",")] if FLOOD else [("x", 0., 0., 0.)]
    PIT = float(os.environ.get("PIT", "1.3"))
    first = True; TB = target(1684, 1714, .95, .26, 1.6) if BACK else None
    for T, f in J:
        if T < S.t-1e-4: continue
        go(T); S.compact(); c = camp(f)
        if RUN == "main" and f >= 34: S.guard(c, 2.0)
        if RUN == "hero" and f >= 1530: S.guard(c, 1.7)
        if BACK: S.guard(c, 1.5, TB if f <= 1716 else None)
        if FLOOD and f < 56: S.guard(camp(max(f, 46)), 1.2, target(46, 66, P["clear"], P["slope"], 1.5) if first else None)
        if FLOOD and f >= 56: S.guard(c, 1.2)
        first = False
        if (FLOOD and f % 3 == 0) or (RUN == "back" and T > 1.4): tp = S.top(); i, j = [int((c[a]-S.lo[a])/S.dx) for a in (0, 1)]; r = int(1.2/S.dx); w = tp[max(0, i-r):i+r+1, max(0, j-r):j+r+1]; print("LEVEL f%d camera %.2f water %.2f mean %.2f max" % (f, c[2], w.mean(), w.max()), flush=True)
        if f in LOOK and S.N < 4000: print("NO WATER YET f%d" % f, flush=True); continue
        if f in LOOK and str(f) in CAM:
            te = time.time(); C_ = CAM[str(f)]; cb = .20*float(sm(1.1, 1.7, T)) if BACK else 0.; fl = 1. if FLOOD else float(sm(1.1, 1.7, T))
            for sf_, cl_, kp_, tx_ in VAR[1:]:      # other smoothings of the same moment, for tests: folder <tag>_<name>
                import out; os.makedirs(CACHE+"/"+TAG+"_"+sf_, exist_ok=True); D = S.skin(calm=cl_, keep=kp_, texs=tx_, pit=PIT); out.save(name(f).replace("/"+TAG+"/", "/"+TAG+"_"+sf_+"/"), S, D, [C_], dict(f=f, fl=fl, calm=cl_, dz=0., w0=float(.5+.5*np.cos(2*np.pi*phase(T))))); del D
            D = S.skin(calm=VAR[0][1], keep=VAR[0][2], texs=VAR[0][3], pit=PIT, air=(8.35, 9.05, WK['y0']-.4, WK['y1']+.4)) if FLOOD else (S.skin(R=2.1, blur=2, calm=cb, keep=.15, texs=.35*cb/.2, pit=PIT) if BACK and cb > .02 else S.skin(R=2.1, blur=2))
            if EXP: import out; out.save(name(f), S, D, [C_], dict(f=f, fl=fl, calm=VAR[0][1] if FLOOD else (cb if cb > .02 else 0.), dz=-2.9*float(sm(1701, 1684, f)) if BACK else 0., w0=1. if T < .15 else float(.5+.5*np.cos(2*np.pi*phase(T)))))
            if len(LOOK) < 9 or f % 8 == 0: p, kd, l, v = S.white(); S.look(D, (C_["m"], C_["lens"]), path=OUT+"/l_%04d.png" % (f+100 if f < 900 else f), white=p)
            print("LOOK f%d t %.2f  N %.2fM cells %.2fM  verts %.2fM spray %.2fM vmax %.1f steps %d  look %.1fs  total %.0fs" % (f, S.t, S.N/1e6, S.last_cells/1e6, len(D["V"])/1e6, S.F/1e6, S.maxv(), S.steps, time.time()-te, time.time()-T0), flush=True); del D
            if time.time()-TS > SAVE and (not BI or S.t > P["rel"]+.02): S.save(ck, f); TS = time.time()
            if time.time()-T0 > MAXS and (T, f) != J[-1]: (out.wait() if EXP else None); S.save(ck, f); print("STOP for the next turn", flush=True); break
    else:
        if EXP: import out; out.wait()
        if PART: S.save(ck, J[-1][1]); print("SHORT BOX done", flush=True)
        else: print("ALL DONE", TAG, flush=True); open(HERE+"/logs/%s.done" % TAG, "w").close()
    print("DONE %.0fs  most memory on the card %.1f GB" % (time.time()-T0, wp.get_mempool_used_mem_high("cuda:0")/2**30), flush=True)
