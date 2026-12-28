"""the whirlpool (358-411). python whirl.py <h> <name> <first> <last> <every> ["dict(...)"]
a funnel in balance (the turning water stands as steep as its speed allows), then the solver; foam and flow lines are wound up by the turning itself. The film lets the funnel sink in with the old depth curve (mk.py scales z)"""
import sys, os, time, numpy as np; sys.path.insert(0, r"D:\Blender Videos\museum\worlds\water_wave")
from flip import *; from gw import smooth, turb3; from store import Saver, Meta; from coat import Coat; from white import White; from wv_num import fbm
CACHE = r"C:\Users\Guest\museum_water_cache\water_wave"
P0 = dict(R=150., dep=92., r0=74., ex=1.7, Z=(-128., 18.), T0=9., rate=40., cx=16., cy=690., sink=2.2)
@wp.kernel
def k_hold(u: A3, c: int, ox: float, oy: float, oz: float, n: float, h: float, g: float, dep: float, r0: float, ex: float, ra: float, rb: float, k: float, sink: float):
    """near the walls the flow is held at the speed of the balanced funnel; the middle is left to the solver, only the pull of the throat is kept up"""
    i, j, l = wp.tid(); x = (float(i)+ox-n*0.5)*h; y = (float(j)+oy-n*0.5)*h; r = wp.sqrt(x*x+y*y)+0.01; q = wp.pow(r/r0, ex); D = dep*(1.0+wp.pow(14.0/r0, ex)); s = D*ex*q/r/((1.0+q)*(1.0+q)); v = wp.sqrt(g*r*s); w = wp.smoothstep(ra, rb, r); t = -y/r*v
    if c == 1: t = x/r*v
    if w > 0.0: u[i, j, l] = u[i, j, l]*(1.0-w*k)+t*w*k
    if r < 45.0 and sink > 0.0:
        a = -x/r*sink*wp.min(r/12.0, 1.0)*k*0.25
        if c == 1: a = -y/r*sink*wp.min(r/12.0, 1.0)*k*0.25
        u[i, j, l] = u[i, j, l]+a*(1.0-r/45.0)
def shape(r, P):
    q = (r/P["r0"])**P["ex"]; D = P["dep"]*(1+(14/P["r0"])**P["ex"]); w = (r/9.)**2.4      # the wide funnel + a narrow throat in its middle
    return -D/(1+q)-20./(1+w), D*P["ex"]*q/np.maximum(r, .01)/(1+q)**2+20.*2.4*w/np.maximum(r, .01)/(1+w)**2
def omega(R, P=P0): return np.sqrt(9.81*R*shape(R, P)[1])/R
def wind(X, Y, T, P=P0):
    """where the water at (X, Y) (metres from the middle) was T seconds ago: these are the flow coordinates"""
    a = -omega(np.hypot(X, Y)+1e-3, P)*T; return X*np.cos(a)-Y*np.sin(a), X*np.sin(a)+Y*np.cos(a)
def foam0(x, y, R): q = lambda L, sd, o=4: fbm(np.stack([x.ravel()/L, y.ravel()/L, 0*x.ravel()+sd], -1), o, sd).reshape(R.shape); return np.clip(.30+1.15*q(52., 21)+.35*q(14., 22)+.25*smooth(60, 18, R), .1, 1.05)
def run(h, name, first, last, ev=1, P={}):
    P = {**P0, **P}; T0 = time.time(); out = os.path.join(CACHE, name); os.makedirs(out, exist_ok=True); r8 = lambda q: int(np.ceil(q/8))*8; nx = r8(2*P["R"]/h); nz = r8((P["Z"][1]-P["Z"][0])/h); n = (nx, nx, nz); X0 = P["cx"]-nx*h/2; Y0 = P["cy"]-nx*h/2; Z0 = P["Z"][0]; c = (np.arange(nx)+.5)*h-nx*h/2; X, Y = np.meshgrid(c, c, indexing="ij"); R = np.hypot(X, Y)+1e-3; eta, sl = shape(R, P); v = np.sqrt(9.81*R*sl); w_ = v/R; zs = Z0+(np.arange(nz)+.5)*h
    def wound(T): a = -w_*T; return X*np.cos(a)-Y*np.sin(a), X*np.sin(a)+Y*np.cos(a)
    bump = np.zeros_like(R)
    for T, L, a, sd in ((P["T0"], 46., 6.0, 3), (P["T0"]*.8, 17., 3.2, 4), (P["T0"]*.5, 7., 1.3, 5)): x, y = wound(T); bump += a*fbm(np.stack([x.ravel()/L, y.ravel()/L, 0*x.ravel()+sd], -1), 3, sd).reshape(R.shape)
    bump = np.where(bump > 0, bump*1.35, bump*.8); eta = eta+bump*smooth(8, 45, R)*(1-.75*smooth(P['R']*.80, P['R']*.98, R)); phi = ((zs[None, None]-eta[..., None])/np.sqrt(1+sl[..., None]**2)).astype(np.float32); U = np.repeat((-Y/R*v)[..., None], nz, 2).astype(np.float32); V = np.repeat((X/R*v)[..., None], nz, 2).astype(np.float32); W = np.zeros(n, np.float32); turb3((U, V, W), h, 1.6+0*zs, ((22., .8), (9., .8), (4., .5)), seed=9)
    s = Flip(n, h, int(P.get("cap", 22e6)), drain=0.); f_ = [np.zeros(q, np.float32) for q in s.fs]; f_[0][1:-1] = .5*(U[1:]+U[:-1]); f_[1][:, 1:-1] = .5*(V[:, 1:]+V[:, :-1]); f_[2][:, :, 1:-1] = .5*(W[:, :, 1:]+W[:, :, :-1]); del U, V, W; s.set(phi, f_); del f_, phi; print("START", n, "np", s.np, "%.0fs" % (time.time()-T0), flush=True)
    m = tuple(q//2 for q in n); c2 = (np.arange(m[0])+.5)*2*h-nx*h/2; X, Y = np.meshgrid(c2, c2, indexing="ij"); R = np.hypot(X, Y)+1e-3; w_ = np.sqrt(9.81*R*shape(R, P)[1])/R; x, y = wound(P["T0"]); A = np.clip(foam0(x, y, R)+.075*bump[::2, ::2][:m[0], :m[1]], .05, 1.15); rep = lambda a: np.repeat(a[..., None], m[2], 2).astype(np.float32)
    coat = Coat(s, rep(x), rep(y), rep(A), 0., 0., src=-99999, a0=.2, gain=1.2, decay=.05); wh = White(s, coat, cap=P.get("wcap", 3000000), rate=P["rate"], oz=Z0, z0=-200., z1=-199., wind=(2., 2., 1.), life=2.); wh.emit(1/30., .8)
    def after(dt): coat.step(dt); wh.step(dt)
    def force(sim, dt):
        for a in (0, 1): sim.L(k_hold, sim.fs[a], sim.vel[a], a, *sim.fo[a], float(nx), h, 9.81, P["dep"], P["r0"], P["ex"], P["R"]*.80, P["R"]*.97, min(1., dt*12), P["sink"])
    s.after = after; save = Saver(s, out, (X0, Y0, Z0), extra=(coat, wh, Meta(cur=0., t00=first, whirl=1.)))
    for f in range(first, last+1):
        if (f-first) % ev == 0 or f == last: save(f)
        t = time.time(); k = s.frame(1/30., force=force, most=4)
        if f % 8 == 0: print("f", f, "steps", k, "cg", s.it, "np %.1fM" % (s.np/1e6), "%.1fs" % (time.time()-t), "v %.0f" % s.vmax(), "white %.2fM" % (wh.n/1e6), flush=True)
    save.close(); print("DONE %.0fs" % (time.time()-T0))
if __name__ == "__main__": run(float(sys.argv[1]), sys.argv[2], int(sys.argv[3]), int(sys.argv[4]), int(sys.argv[5]), eval(sys.argv[6]) if len(sys.argv) > 6 else {})
