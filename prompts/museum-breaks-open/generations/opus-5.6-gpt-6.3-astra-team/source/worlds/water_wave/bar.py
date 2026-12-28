"""the barrel the camera surfs in (262-322). python bar.py <h> <name> <first> <last> <every> ["dict(...)"]
starts as a steady plunging wave: the water climbs the face along the old tube line with the speed Bernoulli gives, the lip flies free; from then on only the solver"""
import os as _o, sys as _s
if _o.path.exists(r"D:\Blender Videos\museum\worlds\water_wave\HOLD"): _s.exit("held back")
import sys, os, time, numpy as np; sys.path.insert(0, r"D:\Blender Videos\museum\worlds\water_wave")
from flip import *; from gw import *; from store import Saver, Meta; from coat import Coat; from white import White; from wv_num import fbm, catmull
from concurrent.futures import ThreadPoolExecutor
CACHE = r"C:\Users\Guest\museum_water_cache\water_wave"
BAR = np.array([(0, 66, -4.), (.09, 36, .4), (.17, 14, 1.2), (.25, -5, 5), (.33, -19, 13), (.41, -27, 25), (.49, -26, 37), (.57, -17, 47), (.65, -3, 51.5), (.73, 11, 49), (.80, 22, 41), (.86, 28, 31.5), (.91, 31, 24)], float)
P0 = dict(hold=((200, 2.5), (400, 2.5)), slow=(298., 322.), pace=1., g=-9.81, D=16., X=(-96., 80.), Y=(100., 436.), Z=(-16., 72.), vt=14.3, thk=9., tip=2.0, ta=1.4, rate=8., prime=.7, kw=(.10, .42, .40), flat=(326., 378., 366., 412.), trim=((100, 99.), (150, 99.), (172, 16.), (200, 10.), (250, 9.), (320, 9.), (355, 5.), (440, 4.)), tper=.24, cut=265.5, trim2=((100, 14.), (172, 14.), (200, 10.), (250, 9.), (320, 9.), (355, 5.), (440, 4.)), wob=1., wind=(5., 6., 2.), life=3., wcap=5000000)
def cutline(y, P):
    """inner line of the tube (from the trough to the tip of the lip), then the back of the wave; grows smaller towards the far end"""
    a0, a1, b0, b1 = P["flat"]; qm = .91-.38*float(smooth(a0, a1, y)); q = np.linspace(0, qm, 220); s = P["wob"]; k = 1+.05*s*float(fbm(np.array([[y/40., 3.1, 0]]), 3, 61)[0]); g = 1-.85*float(smooth(b0, b1, y)); p = catmull(BAR[:, 0], BAR[:, 1:], q)*[1, k*g]; p[:, 0] = p[:, 0]*(.6+.4*g)-34*(1-g)**.8+2.5*s*float(fbm(np.array([[y/30., 7.7, 0]]), 3, 62)[0]); p[0] = (P["X"][1]+60, 0); p[:, 1] = np.maximum(p[:, 1], 0)
    T = np.gradient(p, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True); N = np.stack([-T[:, 1], T[:, 0]], -1)                       # to the water side
    th = np.interp(q, [.55, .66, .80, .91], [P["thk"]*1.4, P["thk"], P["thk"]*.5, P["tip"]])*np.clip((qm-q)/.16+.2, 0, 1)*(.55+.45*g)*(1+.25*s*float(fbm(np.array([[y/22., 1.7, 0]]), 3, 63)[0])); th = np.maximum(th, P["tip"]*.6); m = q > min(.60, qm-.10); o = (p+N*th[:, None])[m][::-1]; a = o[-1]; b = np.array([P["X"][0]-60, 5.*g]); u = np.linspace(0, 1, 60)[1:, None]; back = np.concatenate([a[None]*(1-u)+b[None]*u]); back[:, 1] = b[1]+(a[1]-b[1])*(1-u[:, 0])**1.7; return p, T, np.concatenate([p, o, back]), g
def run(h, name, first, last, ev=1, P={}):
    P = {**P0, **P}; D = P["D"]; out = os.path.join(CACHE, name); os.makedirs(out, exist_ok=True); T0 = time.time(); X0, Y00, Z0 = P["X"][0], P["Y"][0], P["Z"][0]; r8 = lambda q: int(np.ceil(q/8))*8; n = tuple(r8((P[k][1]-P[k][0])/h) for k in "XYZ"); xs = X0+(np.arange(n[0])+.5)*h; ys = Y00+(np.arange(n[1])+.5)*h; zs = Z0+(np.arange(n[2])+.5)*h; g_ = -P["g"]; ztop = 51.5; cc = (P["vt"]**2+2*g_*ztop)**.5
    phi = np.empty(n, np.float32); U = np.empty(n, np.float32); W = np.empty(n, np.float32); st = max(1, int(round(3./h))); cuts = list(range(0, n[1], st))+[n[1]-1]; X, Z = np.meshgrid(xs, zs, indexing="ij"); Q = np.stack([X.ravel(), Z.ravel()], -1)
    info = [cutline(ys[j], P) for j in cuts]; NP = 420; FF = sdfs([sea(thin(q[2][::-1], NP), X0, X0+n[0]*h, D) for q in info], X0, Z0, n[0], n[2], h)[0]; DD, KK = sdfs([q[0] for q in info], X0, Z0, n[0], n[2], h, closed=False)
    def cut(a_):
        j = cuts[a_]; p, T, poly, g = info[a_]; f = FF[a_]; d = DD[a_]; k = np.minimum((KK[a_]+.5).astype(int), 219); sp = np.sqrt(np.maximum(P["vt"]**2+2*g_*(ztop*g-np.maximum(p[k, 1], 0)), 16)+(1-g)*2*g_*ztop); w = f < 0; top = n[2]-np.argmax(w[:, ::-1], axis=1); from scipy.ndimage import gaussian_filter1d as G1; eta = G1(top*h*1., 8/h, mode="nearest"); ub = -cc*D/np.maximum(np.minimum(eta, D+34*g), D); wb = -np.gradient(ub, h)[:, None]*np.clip(np.minimum(Z-Z0, eta[:, None]), 0, None); qk = k/220*(.91-.38*float(smooth(P['flat'][0], P['flat'][1], ys[j]))); tipd = smooth(.50, .62, qk); a = np.maximum(np.exp(-np.maximum(d-5, 0)/10.), tipd*(Z > 20*g)); u = T[k, 0]*sp*a+ub[:, None]*(1-a); w_ = T[k, 1]*sp*a+np.clip(wb, -20, 20)*(1-a); return j, f, u, w_
    with ThreadPoolExecutor(6) as ex: R = list(ex.map(cut, range(len(cuts))))
    for (j0, f0, u0, w0), (j1, f1, u1, w1) in zip(R, R[1:]):
        for j in range(j0, j1+1): a = (j-j0)/max(j1-j0, 1); phi[:, j] = f0+(f1-f0)*a; U[:, j] = u0+(u1-u0)*a; W[:, j] = w0+(w1-w0)*a
    del R; V = np.zeros(n, np.float32); turb3((U, V, W), h, (1.+P['ta']*smooth(15, 45, zs))*.7, ((16., .8), (7., .8), (3., .6), (1.5, .35)))
    s = Flip(n, h, int(P.get("cap", 24e6)), U0=-cc, U1=-cc, g=P["g"], drain=3., src=4, lev=D/h); f_ = [np.zeros(q, np.float32) for q in s.fs]; f_[0][1:-1] = .5*(U[1:]+U[:-1]); f_[0][0] = f_[0][1]; f_[0][-1] = f_[0][-2]; f_[1][:, 1:-1] = .5*(V[:, 1:]+V[:, :-1]); f_[2][:, :, 1:-1] = .5*(W[:, :, 1:]+W[:, :, :-1]); del U, V, W; HO = __import__('hold').Hold(f_, phi/h if P.get('phim', 1) else phi, P['hold']) if P.get('hold') else None; s.set(phi, f_); del f_; print("START", n, "np", s.np, "c %.1f" % cc, "%.0fs" % (time.time()-T0), flush=True)
    m = tuple(q//2 for q in n); U_ = np.empty(m, np.float32); V_ = np.empty(m, np.float32); A_ = np.empty(m, np.float32); xh = X0+(np.arange(m[0])+.5)*2*h; zh = Z0+(np.arange(m[2])+.5)*2*h; XH, ZH = np.meshgrid(xh, zh, indexing="ij"); QH = np.stack([XH.ravel(), ZH.ravel()], -1)
    CI = []
    for j in range(m[1]): p, T, poly, g = cutline(Y00+(j+.5)*2*h, P); lp = np.hypot(*np.diff(p, axis=0).T).sum(); lt = np.hypot(*np.diff(poly, axis=0).T).sum(); pp = thin(np.concatenate([p, poly[len(p):]]), 900); d = np.hypot(*np.diff(pp, axis=0).T); zz = .5*(pp[1:, 1]+pp[:-1, 1]); CI.append((pp, np.concatenate([[0], np.cumsum(d/(1+1.6*smooth(3, 30, zz)*g))]), int(lp/lt*899)))
    K2 = sdfs([q[0] for q in CI], X0, Z0, m[0], m[2], 2*h, closed=False)[1]
    def carp(j):
        y = Y00+(j+.5)*2*h; pp, s_, nt = CI[j]; kf = K2[j].ravel(); k = np.minimum(kf.astype(int), 899); past = k > nt-8; q = np.stack([np.full(len(k), y)/7., -s_[k]/22., np.full(len(k), 2.2)], -1); f = fbm(q, 4, 17); a = .06+.34*np.clip(f-.05, 0, 1)+past*.55*smooth(.2, .7, pp[k, 1]/51.5)+.5*smooth(nt-26, nt-4, k)*(k < nt+3); U_[:, j] = y; V_[:, j] = -np.interp(kf, np.arange(900), s_).reshape(XH.shape); A_[:, j] = np.clip(a, 0, 1.15).reshape(XH.shape)
    with ThreadPoolExecutor(6) as ex: list(ex.map(carp, range(m[1])))
    coat = Coat(s, U_, V_, A_, Y00, cc, a0=.24); wh = White(s, coat, cap=P["wcap"], rate=P["rate"], oz=Z0, z0=3., z1=12., wind=P["wind"], life=P["life"], kw=P["kw"]); wh.emit(1/30., P["prime"]); print("CARPET, PRIME", wh.n, "%.0fs" % (time.time()-T0), flush=True)
    tips = []
    for y in ys: p, T, _, _ = cutline(y, P); tips.append((p[-1, 0], p[-1, 1], T[-1, 0], T[-1, 1]))
    tips = wp.array(np.array(tips, np.float32), dtype=wp.vec4, device=DEV); de = wp.array(np.interp(ys, *zip(*P['trim'])).astype(np.float32), dtype=float, device=DEV); p00 = wp.array(np.asarray(phi/h, np.float32), dtype=float, device=DEV)
    de2 = wp.array(np.interp(ys, *zip(*P['trim2'])).astype(np.float32), dtype=float, device=DEV); ST = dict(de=de); tn = tips.numpy()
    def after(dt):
        coat.step(dt); wh.step(dt); O = (X0, Y00, Z0)
        if ST['de'] is de and coat.time > (P['cut']-first)/30.: ST['de'] = de2; TI.k['m_de'] = de2.numpy(); wh.trim(O, tips, de2, p00, 0., 1); wh.level(O); print('OUT cut at', coat.time*30+first, 'np', s.np, flush=True)      # the lens is inside the water now: what hung and stood here before is gone when it comes out
        wh.trim(O, tips, ST['de'], p00, P['tper']*(h/.5)**2)
    s.after = after; save = Saver(s, out, (X0, Y00, Z0), extra=(coat, wh, TI := Meta(cur=cc, t00=first, bar=1., tip=tips.numpy(), de=de.numpy())))
    CK = os.path.join(CACHE, name+'_ck.npz'); f0 = first
    if P.get('resume'):                                   # goes on from the state that was kept just before the cut
        z = np.load(CK); f0 = int(z['f']); s.np = int(z['np']); s.steps = int(z['steps']); wh.n = int(z['wn']); wh.i = int(z['wi']); coat.time = wh.time = float(z['time']); A = lambda a, k: wp.copy(a, wp.array(z[k], dtype=a.dtype, device=DEV), count=len(z[k]))
        A(s.x, 'x'); A(s.pv, 'pv'); s.phi.assign(z['phi']); [s.vel[c].assign(z['v%d' % c]) for c in range(3)]; [coat.f[c].assign(z['c%d' % c]) for c in range(3)]; A(wh.X, 'wX'); A(wh.V, 'wV'); A(wh.S, 'wS'); A(wh.Q, 'wQ'); [v.fill_(1) for v in s.val]; print('RESUMED', f0, s.np, flush=True)
    for f in range(f0, last+1):
        TI.k['m_time'] = np.float64(coat.time)
        if f == int(P['cut']) and not P.get('resume'): np.savez(CK, f=f, np=s.np, steps=s.steps, wn=wh.n, wi=wh.i, time=coat.time, x=s.x[:s.np].numpy(), pv=s.pv[:s.np].numpy(), phi=s.phi.numpy(), **{'v%d' % c: s.vel[c].numpy() for c in range(3)}, **{'c%d' % c: coat.f[c].numpy() for c in range(3)}, wX=wh.X[:wh.n].numpy(), wV=wh.V[:wh.n].numpy(), wS=wh.S[:wh.n].numpy(), wQ=wh.Q[:wh.n].numpy()); print('OUT state kept at', f, flush=True)
        if (f-first) % ev == 0 or f == last: save(f)
        t = time.time(); dt = (float(np.interp(f+.5, *zip(*P['pace']))) if isinstance(P['pace'], tuple) else P['pace'])*(1-float(smooth(P['slow'][0], P['slow'][1], f+.5)))/30.; HO and setattr(HO, 'f', f+.5); k = s.frame(dt, most=4, force=HO) if dt > 2e-4 else 0
        if f % 8 == 0: print("f", f, "steps", k, "cg", s.it, "np %.1fM" % (s.np/1e6), "%.1fs" % (time.time()-t), "v %.0f" % s.vmax(), "white %.2fM" % (wh.n/1e6), flush=True)
    save.close(); print("DONE %.0fs" % (time.time()-T0))
if __name__ == "__main__": run(float(sys.argv[1]), sys.argv[2], int(sys.argv[3]), int(sys.argv[4]), int(sys.argv[5]), eval(sys.argv[6]) if len(sys.argv) > 6 else {})
