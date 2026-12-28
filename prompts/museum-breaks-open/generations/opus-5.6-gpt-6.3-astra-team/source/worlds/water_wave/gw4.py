"""the great wave in 3D. python gw4.py <h> <name> <last frame> <every> ["dict(...)"]: solves from frame 117 on, saves surface band + particles of every frame"""
import sys, os, time, numpy as np; sys.path.insert(0, r"D:\Blender Videos\museum\worlds\water_wave")
from flip import *; from gw import *; from store import Saver, Meta; from coat import Coat; from white import White
from wv_num import fbm
CACHE = r"C:\Users\Guest\museum_water_cache\water_wave"
D = 20.; F0 = 117
P0 = dict(tn=(58, 96, .35), g=-4.5, c=26., cf=9., thr=20., up=4., k0=.95, dx=0., H=124., near=40., pn=2.4, far=58., bend=.17, hump=(2., 41., 11., 26.), a=1., U=0., sharp=1., cn=.55)
def shape(y, P):
    """height factor, curl factor, place of the crest for one cut"""
    near, far, y0 = P["near"], P["far"], 97.; q = (y-y0)/(near if y < y0 else far); g = 1/(1+abs(q)**P["pn"]*.9) if q < 0 else np.exp(-abs(q)**2.*.8); g *= float(smooth(y0-1.75*near, y0-.95*near, y))*float(1-smooth(200, 214, y)); c = 1-P["cn"]*float(smooth(.5, 1.7, abs(q))) if q < 0 else 1-.8*float(smooth(.12, 1.05, q))
    return g, c, -P["bend"]*max(y-y0, 0)**1.35
def run(h, name, last, ev=1, P={}, extra=None):
    P = {**P0, **P}; H = P["H"]; out = os.path.join(CACHE, name); os.makedirs(out, exist_ok=True); X0, Y00, Z0 = -188., 10., -D; SZ = (284., 208., 150.); r8 = lambda q: int(np.ceil(q/8))*8; n = tuple(r8(q/h) for q in SZ)
    T0 = time.time(); xs = X0+(np.arange(n[0])+.5)*h; ys = Y00+(np.arange(n[1])+.5)*h; zs = Z0+(np.arange(n[2])+.5)*h; phi = np.empty(n, np.float32); U = np.empty(n, np.float32); W = np.empty(n, np.float32); hs = max(1., h); st = max(1, int(round(1.25/h)))
    from concurrent.futures import ThreadPoolExecutor
    cuts = list(range(0, n[1], st))+[n[1]-1]
    if P.get("hoku"): import hoku; SEC = lambda H, c, bx, wob=0.: hoku.sect(H, c+wob, P["cx"]-P["cf"]*52/30.+bx, P.get("wx", 1.))
    else: SEC = lambda H, c, bx, wob=0.: section(H, np.clip(P["k0"]*c+wob, 0, 1.2), -55+P["dx"]-P["cf"]*52/30.+bx, D)
    info = []
    for j in cuts: g, c, bx = shape(ys[j], P); wob = P.get("wob", .02)*float(vnoise(np.array([[ys[j]/26., 0, 3.3]]), 11)[0]); info.append((g, c, SEC(H*max(g, .004), c, bx, wob)))
    FF = sdfs([sea(thin(q[2], 420), X0, X0+n[0]*h, D) for q in info], X0, Z0, n[0], n[2], h)[0]
    def cut(a): j = cuts[a]; g, c, _ = info[a]; f = FF[a]; p = {**P, "thr": P["thr"]*g**.5*c**P.get("cp", 1.)*(lambda t: t[2]+(1-t[2])*float(smooth(t[0], t[1], ys[j])))(P["tn"]), "up": P["up"]*g**.5*c}; u, w = speed2(f, h, D, X0, Z0, p, H*max(g, .15)); return j, f, u, w
    with ThreadPoolExecutor(6) as ex: R = list(ex.map(cut, range(len(cuts))))
    for (j0, f0, u0, w0), (j1, f1, u1, w1) in zip(R, R[1:]):
        for j in range(j0, j1+1): a = (j-j0)/max(j1-j0, 1); phi[:, j] = f0+(f1-f0)*a; U[:, j] = u0+(u1-u0)*a; W[:, j] = w0+(w1-w0)*a
    # the sea is never smooth: turbulence of many sizes in the start speed, strongest in the crest
    X, Z = np.meshgrid(xs, zs, indexing="ij"); amp = 1.2+P.get("ta", 1.2)*smooth(40, 110, Z)
    V = np.zeros(n, np.float32); turb3((U, V, W), h, (1.2+P.get('ta', 1.2)*smooth(40, 110, zs))*.7, ((26., 1.), (11., .8), (5., .6), (2.5, .2)))
    if P.get("peak"):                                # the small Fuji wave in front: a steep pointed hill of water that is still rising
        px, py, pH, pR, pw = P["peak"]; dx_, dy_ = xs[:, None]-px, (ys[None]-py)/1.1; r_ = np.sqrt(dx_*dx_+dy_*dy_+1.5)*(1+.16*np.sin(3*np.arctan2(dy_, dx_)+.8)+.10*np.sin(5*np.arctan2(dy_, dx_)+2.)); eh = pH*np.exp(-r_/pR); co = 1/np.sqrt(1+(eh/pR)**2)
        kz = int(D/h)
        for l in range(n[2]): phi[:, :, l] = np.minimum(phi[:, :, l], (zs[l]-eh)*co); W[:, :, l] += pw*eh/pH*np.clip((zs[l]+D)/(D+eh), 0, 1.2); hm = smooth(4.2*pR, 2.6*pR, r_)*float(smooth(0, 4, zs[l])); U[:, :, l] = U[:, :, l]*(1-hm)+U[:, :, kz]*hm; W[:, :, l] *= 1-hm*(eh < zs[l])
    if P["hump"]:                                    # the small steep wave in front: water that is thrown up from below
        for hx, hy, hr, hw in [P["hump"]]+list(P.get("hump2", [])): W += hw*np.exp(-(X[:, None]-hx)**2/(2*hr*hr)-(ys[None, :, None]-hy)**2/(2*(hr*1.25)**2))*np.exp(np.minimum(Z, 0)[:, None]/14.)
    s = Flip(n, h, int(min(30e6, 3.2e5*(1/h)**2*20)), U0=-P["c"]+P["cf"], U1=-P["c"]+P["cf"], g=P["g"], drain=3., src=4, lev=D/h); u = np.zeros(s.fs[0], np.float32); u[1:-1] = .5*(U[1:]+U[:-1]); u[0] = u[1]; u[-1] = u[-2]; w = np.zeros(s.fs[2], np.float32); w[:, :, 1:-1] = .5*(W[:, :, 1:]+W[:, :, :-1]); v = np.zeros(s.fs[1], np.float32); v[:, 1:-1] = .5*(V[:, 1:]+V[:, :-1])
    del U, V, W; s.set(phi, [u, v, w]); del u, v, w; print("START", n, "np", s.np, "%.0fs" % (time.time()-T0), flush=True)
    m = tuple(q//2 for q in n); U_ = np.empty(m, np.float32); V_ = np.empty(m, np.float32); A_ = np.empty(m, np.float32); xh = X0+(np.arange(m[0])+.5)*2*h; zh = Z0+(np.arange(m[2])+.5)*2*h; XH, ZH = np.meshgrid(xh, zh, indexing="ij"); QH = np.stack([XH.ravel(), ZH.ravel()], -1)
    CI = []
    for j in range(m[1]):
        g, c, bx = shape(Y00+(j+.5)*2*h, P); poly = SEC(H*max(g, .004), c, bx)[::-1]; poly = thin(np.concatenate([[[X0+n[0]*h+60, 0.]], poly[poly[:, 0] < X0+n[0]*h+55], [[X0-60, 0.]]]), 900); Hh = H*max(g, .004); d = np.hypot(*np.diff(poly, axis=0).T); zm = .5*(poly[1:, 1]+poly[:-1, 1]); CI.append((g, poly, np.concatenate([[0], np.cumsum(d/(1+P.get("draw", 2.2)*smooth(.03, .45, zm/Hh)*(Hh > 12)))])))
    KK = sdfs([q[1] for q in CI], X0, Z0, m[0], m[2], 2*h, closed=False)[1]
    def carp(j):
        """flow coordinates and first foam of one cut: metres along the water line, drawn out where the wave climbs"""
        y = Y00+(j+.5)*2*h; g, poly, s_ = CI[j]; Hh = H*max(g, .004); k = np.minimum(KK[j].ravel().astype(int), len(poly)-1); z = poly[k, 1]/max(Hh, 1); tip = np.argmax(poly[:, 0]*(poly[:, 1] > .3*Hh)); past = k > tip-6; U_[:, j] = y; V_[:, j] = -np.interp(KK[j].ravel(), np.arange(len(s_)), s_).reshape(XH.shape)
        q = np.stack([np.full(len(k), y)/9., -s_[k]/30., np.full(len(k), 2.2)], -1); f = fbm(q, 4, 7); a = .14+.30*np.clip(f+.05, 0, 1)+(Hh > 12)*(P.get('crest', .72)*smooth(.70, .97, z+.16*f)*(past | (z > .8))+.25*past*smooth(.2, .6, z)); hx, hy, hr, hw = P["hump"]; a = a+.62*np.exp(-(QH[:, 0]-hx)**2/(2*(hr*.8)**2)-(y-hy)**2/(2*(hr*.95)**2))*(1+.9*f); A_[:, j] = np.clip(a, 0, 1.15).reshape(XH.shape)
    with ThreadPoolExecutor(6) as ex: list(ex.map(carp, range(m[1])))
    print("CARPET %.0fs" % (time.time()-T0), flush=True); coat = Coat(s, U_, V_, A_, Y00, P["c"]-P["cf"], a0=.2, **P.get("coat", {})); wh = White(s, coat, cap=P.get("wcap", 4000000), rate=P.get("rate", 6.), oz=Z0, **P.get("white", {})); wh.emit(1/30., P.get("prime", 1.6)); print("PRIME", wh.n, flush=True)
    gd = None
    def after(dt):
        coat.step(dt); wh.step(dt)
        if gd is not None and 'shed' in P['gd'] and gd.f > P['gd']['shed'][0][0]: wh.shed(gd.key('shed'), (X0, Y00, Z0), gd, gd.key('per', P.get('per', .13))*(h/.5)**2)
    if P.get("gd"):
        from guide import Guide; q_ = [shape(y, P) for y in ys]; gd = Guide(s, X0, Y00, Z0, ys, [q[0] for q in q_], [q[1] for q in q_], [q[2] for q in q_], P["cf"], P["gd"])
    from guide import Hill; hl = Hill((X0, Y00, Z0), dict(p=P['peak'], k=P.get('hk', ((117, 1.), (188, 1.), (200, 0.))))) if P.get('peak') else None
    s.after = after; save = Saver(s, out, (X0, Y00, Z0), extra=(coat, wh, TI := Meta(cur=P['c']-P['cf'], t00=F0, time=0.)))
    for f in range(F0, last+1):
        if (f-119) % ev == 0 and f >= P.get('first', 0): save(f)
        if f >= P.get('tear', 230): wh.burst(float(smooth(0, 1, (f-P.get('tear', 230)+1)/12.))*1.25-.05, (X0, Y00, Z0))
        t = time.time(); a0, a1, sl = P.get('pace', (172, 190, .7)); pc = 1-(1-sl)*float(smooth(a0, a1, f+.5)*(1-smooth(229, 235, f+.5))); TI.k['m_time'] = np.float64(coat.time+pc/30.); gd and setattr(gd, 'f', f+.5); hl and setattr(hl, 'f', f+.5); k = s.frame(pc/30., most=4, force=lambda a, b: (gd and gd(a, b), hl and hl(a, b)))
        if f % 8 == 0: print("f", f, "steps", k, "cg", s.it, "np %.1fM" % (s.np/1e6), "%.1fs" % (time.time()-t), "v %.0f" % s.vmax(), "white %.2fM" % (wh.n/1e6), flush=True)
    hl and print("OUT hill", hl.tr[::12]); save.close(); print("DONE %.0fs" % (time.time()-T0))

if __name__ == "__main__": run(float(sys.argv[1]), sys.argv[2], int(sys.argv[3]), int(sys.argv[4]), eval(sys.argv[5]) if len(sys.argv) > 5 else {})
