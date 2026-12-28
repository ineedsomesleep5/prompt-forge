"""WAVE: pure maths (numpy only, no bpy): camera, breaking wave sheet, claws. World: wave travels +X, crest line along +Y, Z up, metres."""
import numpy as np
def smooth(a, b, x): t = np.clip((np.asarray(x, float)-a)/(b-a), 0, 1); return t*t*(3-2*t)
def nrm(v): v = np.asarray(v, float); return v/np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-9)
def catmull(ks, vs, xs):
    """C1 cubic through keys (finite-difference tangents), any vector dim"""
    ks = np.asarray(ks, float); vs = np.asarray(vs, float); one = vs.ndim == 1; vs = vs[:, None] if one else vs
    m = np.gradient(vs, ks, axis=0); xs = np.asarray(xs, float); i = np.clip(np.searchsorted(ks, xs, side="right")-1, 0, len(ks)-2)
    h = (ks[i+1]-ks[i])[..., None]; t = np.clip((xs-ks[i]), 0, None)[..., None]/h; t = np.minimum(t, 1)
    r = (2*t**3-3*t**2+1)*vs[i]+(t**3-2*t**2+t)*h*m[i]+(-2*t**3+3*t**2)*vs[i+1]+(t**3-t**2)*h*m[i+1]
    return r[..., 0] if one else r
def _hash(i, seed):
    h = i[..., 0]*374761393+i[..., 1]*668265263+i[..., 2]*2147483647+seed*1274126177
    h = (h ^ (h >> 13))*1274126177; return ((h ^ (h >> 16)) & 0xFFFFFF)/0xFFFFFF*2-1
def vnoise(p, seed=0):
    """smooth 3D value noise -1..1"""
    p = np.asarray(p, float); i = np.floor(p).astype(np.int64); f = p-i; f = f*f*f*(f*(f*6-15)+10); r = 0.
    for dx in (0, 1):
        for dy in (0, 1):
            for dz in (0, 1):
                r = r+_hash(i+np.array([dx, dy, dz]), seed)*(f[..., 0] if dx else 1-f[..., 0])*(f[..., 1] if dy else 1-f[..., 1])*(f[..., 2] if dz else 1-f[..., 2])
    return r
try:                                                   # system python: compiled noise, same numbers (Blender's own python has no numba, it only loads the finished data)
    import numba as nb, os as _os; nb.set_num_threads(min(3, nb.config.NUMBA_NUM_THREADS))
    @nb.njit(parallel=True, fastmath=False, cache=True)
    def _vn(p, seed):
        n = p.shape[0]; out = np.empty(n)
        for k in nb.prange(n):
            ix = np.int64(np.floor(p[k, 0])); iy = np.int64(np.floor(p[k, 1])); iz = np.int64(np.floor(p[k, 2])); fx = p[k, 0]-ix; fy = p[k, 1]-iy; fz = p[k, 2]-iz
            fx = fx*fx*fx*(fx*(fx*6-15)+10); fy = fy*fy*fy*(fy*(fy*6-15)+10); fz = fz*fz*fz*(fz*(fz*6-15)+10); r = 0.
            for dx in range(2):
                for dy in range(2):
                    for dz in range(2):
                        h = np.int64(ix+dx)*np.int64(374761393)+np.int64(iy+dy)*np.int64(668265263)+np.int64(iz+dz)*np.int64(2147483647)+np.int64(seed)*np.int64(1274126177)
                        h = (h ^ (h >> 13))*np.int64(1274126177); v = np.float64((h ^ (h >> 16)) & 0xFFFFFF)/0xFFFFFF*2-1; r += v*(fx if dx else 1-fx)*(fy if dy else 1-fy)*(fz if dz else 1-fz)
            out[k] = r
        return out
    _vnoise_np = vnoise
    def vnoise(p, seed=0): p = np.asarray(p, float); return _vn(np.ascontiguousarray(p.reshape(-1, 3)), int(seed)).reshape(p.shape[:-1])
except ImportError: pass
def fbm(p, o=4, seed=0, g=.5): return sum(vnoise(np.asarray(p)*2**k, seed+k)*g**k for k in range(o))
# ---------------------------------------------------------------- painting crop and camera
CROP = (383, 0, 1272, 1590)                       # x, y, w, h in the 2324x1590 view of the scan
ASP = 1080/1350
def px(pts): p = np.asarray(pts, float); return np.stack([(p[..., 0]-CROP[0])/CROP[2], (p[..., 1]-CROP[1])/CROP[3]], -1)
def cam_axes(yaw, pitch, roll=0.):
    """yaw: + = to the right (towards +X) of +Y; radians. returns right, up, forward"""
    f = np.array([np.sin(yaw)*np.cos(pitch), np.cos(yaw)*np.cos(pitch), np.sin(pitch)]); r = np.array([np.cos(yaw), -np.sin(yaw), 0.]); u = np.cross(r, f)
    if roll: r, u = np.cos(roll)*r+np.sin(roll)*u, np.cos(roll)*u-np.sin(roll)*r
    return r, u, f
def project(P, C, ax, lens=24.):
    r, u, f = ax; d = np.asarray(P, float)-C; z = d@f; k = lens/np.maximum(z, 1e-3)/36.
    return np.stack([(d@r)*k/ASP+.5, .5-(d@u)*k], -1), z
MATCH = dict(C=np.array([0., 0., 11.]), yaw=np.radians(-23.), pitch=np.radians(17.2))
# ---------------------------------------------------------------- the breaking wave
# master profile for height 1, unprojected from the painting's outline (t_unproj.py): u, x, z. outer side back -> crest -> tip, inner side tip -> ceiling -> wall -> foot -> trough
PROF = np.array([
 (.00, -2.60, .000), (.05, -2.05, .110), (.10, -1.55, .300), (.15, -1.12, .560), (.20, -.76, .800), (.25, -.46, .940), (.30, -.21, .998), (.34, -.03, .955), (.38, .085, .875), (.42, .185, .780), (.46, .275, .675), (.49, .325, .592),
 (.50, .325, .568), (.51, .305, .558), (.53, .230, .562), (.56, .128, .577), (.59, .045, .572), (.62, -.005, .520), (.66, -.030, .430), (.70, -.020, .330), (.74, .014, .236), (.78, .070, .157), (.82, .157, .086), (.87, .28, .035), (.92, .46, .008), (1.0, .85, .0)])
UTIP = .497
FLAT = np.array([[-2.6, 0], [-2.05, .09], [-1.55, .24], [-1.12, .45], [-.80, .66], [-.55, .82], [-.36, .92], [-.22, .955], [-.14, .945], [-.08, .915], [-.03, .87], [.0, .83], [.01, .815], [.02, .80], [.04, .765], [.07, .70], [.10, .63], [.13, .555], [.17, .45], [.215, .345], [.27, .25], [.34, .165], [.43, .095], [.55, .04], [.70, .01], [.95, 0]])
def profile(u, curl=1.):
    """curl 0 = a steep swell without a lip, 1 = the painting, >1 = falling over. returns x, z"""
    P = catmull(PROF[:, 0], PROF[:, 1:], u); Q = catmull(PROF[:, 0], FLAT, u); c = np.asarray(curl, float); c = c[..., None] if c.ndim else c
    return Q*(1-c)+P*c
HW, Y0, X0 = 131., 97., -55.
class Breaker:
    """a breaking wave: height H at y0, reference x0, widths near/far, scale; all functions of (u, y, t); t = frame"""
    def __init__(s, H=HW, y0=Y0, x0=X0, near=52., far=40., bend=.45, seed=0, curl=lambda t: 1., vx=0., f0=168): s.H, s.y0, s.x0, s.near, s.far, s.bend, s.seed, s.cf, s.vx, s.f0 = H, y0, x0, near, far, bend, seed, curl, vx, f0
    def g(s, y): q = (y-s.y0)/np.where(y < s.y0, s.near, s.far); return np.where(q < 0, 1/(1+np.abs(q)**2.4*.9), np.exp(-np.abs(q)**2.0*.8))
    def P(s, u, y, t, rough=True):
        u, y = np.broadcast_arrays(np.asarray(u, float), np.asarray(y, float)); g = s.g(y); h = s.H*g*smooth(s.y0-1.32*s.near, s.y0-.85*s.near, y); q = (y-s.y0)/np.where(y < s.y0, s.near, s.far)
        wob = .10*vnoise(np.stack([y/(.20*s.H), u*2.2, 0*y+s.seed], -1), 11+s.seed)+.05*vnoise(np.stack([y/(.075*s.H), u*4, 0*y+s.seed+7], -1), 12+s.seed)
        c = np.clip(s.cf(t)*np.where(q < 0, 1-.55*smooth(.5, 1.7, np.abs(q)), 1-.95*smooth(.12, .95, q))+wob*smooth(.3, .5, u)*rough, 0, 1.3); p = profile(u, c)
        x = s.x0+s.vx*(t-s.f0)/30.+p[..., 0]*h-s.bend*np.clip(y-s.y0, 0, None)**1.35*.45; z = p[..., 1]*h
        if s.seed == 0 and t > 172 and s.H > 100: k_ = np.exp(-((u-.503)/.022)**2)*float(smooth(172, 206, t))*rough; e_ = k_*(2.6*vnoise(np.stack([y/7.5, 0*y+t/60., 0*y], -1), 211)+1.5*vnoise(np.stack([y/2.6, 0*y+t/40., 0*y], -1), 212)+.7*vnoise(np.stack([y/1.1, 0*y, 0*y], -1), 213)); z = z-e_; x = x+.5*e_       # the lip is torn, never a straight edge
        yy = y+.05*s.H*vnoise(np.stack([y/(.25*s.H), u*1.5, 0*y+s.seed+3], -1), 13+s.seed)*smooth(.25, .5, u)*(1-smooth(.6, .8, u))*rough
        return np.stack([x, yy, z], -1)
    def frame(s, u, y, t):
        e = 2e-3; a = s.P(u, y, t); b = s.P(np.asarray(u)-e, y, t); tu = nrm(a-b); c = s.P(u, np.asarray(y)+.3, t); ty = nrm(c-a); n = nrm(np.cross(tu, ty)); return a, tu, nrm(np.cross(n, tu)), n
# ---------------------------------------------------------------- claws: hooks on hooks on hooks
class Claws:
    """hierarchical hooks on the lip of a Breaker. rows: list of (u, L, n, up) with n fingers between ya and yb"""
    def __init__(s, br, rows, ya, yb, seed=1, kids=(3, 3), kscale=(.58, .55), heroes=None, thick=.105):
        R = np.random.default_rng(seed); s.br = br; u, y, L, up = [], [], [], []
        for (ru, rl, n, ru_) in rows:
            yy = np.linspace(ya, yb, n)+R.normal(0, .33*(yb-ya)/n, n); u += list(ru+R.normal(0, .006, n)); y += list(yy); L += list(rl*np.exp(R.normal(0, .20, n))); up += list(ru_+R.normal(0, .12, n))
        N = len(u); s.u, s.y = np.array(u), np.array(y); g = br.g(s.y); s.lv = [dict(par=None, L=np.array(L)*g**.5, r=thick*np.array(L)*g**.5, yaw=R.normal(0, .30, N), up=np.array(up), K=R.uniform(2.1, 3.0, N), pw=R.uniform(1.4, 2.1, N), born=np.zeros(N), id=np.arange(N))]
        if heroes is not None:
            h = np.asarray(heroes, float); q = s.lv[0]; M_ = len(h); s.u = np.r_[s.u, h[:, 0]]; s.y = np.r_[s.y, h[:, 1]]
            for k_, v_ in dict(L=h[:, 2], r=.085*h[:, 2], up=h[:, 3], yaw=h[:, 4], K=h[:, 5], pw=h[:, 6], born=0*h[:, 0], id=np.arange(M_)+N).items(): q[k_] = np.r_[q[k_], v_]
        s.nh = 0 if heroes is None else len(heroes)
        for l, (k, ks) in enumerate(zip(kids, kscale)):
            p = s.lv[-1]; n = len(p["L"]); par = np.repeat(np.arange(n), k); j = np.tile(np.arange(k), n); M = n*k; side = np.where(j % 2, 1, -1)*np.where(R.random(M) < .15, -1, 1)
            s.lv.append(dict(par=par, at=np.clip(.38+.52*(j+R.uniform(0, .8, M))/k, .2, .94), side=side, spread=R.uniform(.45, 1.05, M), L=p["L"][par]*ks*np.exp(R.normal(0, .18, M)), r=None, K=R.uniform(1.9, 2.8, M), pw=R.uniform(1.1, 1.8, M), born=R.uniform(0, .35, M), id=1000*(l+1)+np.arange(M)))
            s.lv[-1]["r"] = .125*s.lv[-1]["L"]
        s.R = R
    def uneven(s, seed, ys=11., amp=6.):
        """no rows: the hooks crowd together here and leave gaps there, long ones beside short ones"""
        R = np.random.default_rng(seed); q = np.stack([s.y/ys, s.u*9, 0*s.y], -1); s.y = s.y+amp*vnoise(q, seed)+R.normal(0, 1.2, len(s.y)); s.u = s.u+R.normal(0, .016, len(s.u)); f = np.clip(np.exp(R.normal(-.25, .55, len(s.y)))*(1+1.1*vnoise(q*np.array([.6, .5, 1]), seed+1)), .08, 1.9); s.lv[0]["yaw"] = s.lv[0]["yaw"]+R.normal(0, .5, len(f))
        for i, L in enumerate(s.lv): f = f if i == 0 else f[L["par"]]; L["L"] = L["L"]*f; L["r"] = L["r"]*f
    def curves(s, t, grow, ns=(26, 16, 10), aim=None, hook=1.):
        """list per level of (pts [n, ns, 3], tangent, normal(g), radius [n, ns]). grow = (g0, g1, g2) 0..1.., aim = (point, weight): the hooks turn to it"""
        out = []; a, tu, ty, n = s.br.frame(s.u, s.y, t)
        for l, L in enumerate(s.lv):
            S = np.linspace(0, 1, ns[l])[None, :]
            if l == 0 and hasattr(s, "spl"): out.append(s.spl(t, ns[0])); continue
            if L["par"] is None:
                d = nrm(tu+n*L["up"][:, None]+ty*L["yaw"][:, None]); c0 = -n; p0 = a-n*L["r"][:, None]*.3
            else:
                pp, pt, pg, pr = out[-1]; k = L["par"]; f = L["at"]*(pp.shape[1]-1); i = np.minimum(f.astype(int), pp.shape[1]-2); w = (f-i)[:, None]; p0 = pp[k, i]*(1-w)+pp[k, i+1]*w; pt0 = nrm(pt[k, i]*(1-w)+pt[k, i+1]*w); g0 = pg[k, i]; b0 = np.cross(pt0, g0)
                d = nrm(pt0*np.cos(L["spread"])[:, None]+(b0*L["side"][:, None]*.85-g0*.55)*np.sin(L["spread"])[:, None]); c0 = g0
            if aim is not None: d = nrm(d+nrm(np.asarray(aim[0])-p0)*aim[1]); c0 = nrm(c0+np.array([0, 0, -.35]))
            c0 = nrm(c0-d*np.sum(c0*d, -1, keepdims=True)); gl = np.clip((grow[l]-L["born"])/(1-L["born"]), 0, None)
            th = (L["K"]*hook)[:, None]*S**L["pw"][:, None]; T = d[:, None]*np.cos(th)[..., None]+c0[:, None]*np.sin(th)[..., None]; G = -d[:, None]*np.sin(th)[..., None]+c0[:, None]*np.cos(th)[..., None]
            st = (L["L"]*gl)[:, None, None]*T/(ns[l]-1); pts = p0[:, None]+np.concatenate([0*st[:, :1], np.cumsum((st[:, 1:]+st[:, :-1])*.5, 1)], 1)
            rad = (L["r"]*np.minimum(gl, 1)**.7)[:, None]*(1-S**2.2)**.8*(1.05-.35*S)+1e-3; out.append((pts, T, G, rad))
        return out
def strands(cv, ns=(18, 9, 5, 3), seed=0, fray=.75):
    """thrown water: every hook becomes a bundle of thin wandering strands that fray towards the tip and bead into drops. returns the same kind of list as curves()"""
    out = []
    for l, (p, T, G, r) in enumerate(cv):
        R = np.random.default_rng(100+seed+l); n, m = r.shape; k = ns[min(l, len(ns)-1)]; B = np.cross(T, G); s = np.linspace(0, 1, m)[None, None, :]; ph = (np.arange(k)*2.399)[None, :, None]+R.uniform(0, 6.28, (n, 1, 1))+R.normal(0, .35, (n, k, 1)); tw = R.uniform(1.0, 3.4, (n, k, 1))*np.where(R.random((n, 1, 1)) < .5, 1, -1)
        rad = np.maximum(r, r.max(1, keepdims=True)*.16)[:, None, :]; rk = np.sqrt((np.arange(k)+.6)/k)[None, :, None]; off = rad*(1.02*rk*(1+fray*s**2*R.uniform(.2, 2., (n, k, 1)))); a = ph+tw*s; idn = np.arange(n)[:, None, None]; idk = np.arange(k)[None, :, None]
        fq = 3.+m/14.; q0 = np.stack(np.broadcast_arrays(s*fq+idk*7.3, idn*3.1, idk*1.7), -1); w1, w2 = vnoise(q0, 151+l)+.5*vnoise(q0*2.3, 152+l), vnoise(q0, 153+l)+.5*vnoise(q0*2.3, 154+l)
        q = p[:, None]+(off*np.cos(a)+rad*.62*w1)[..., None]*G[:, None]*.8+(off*np.sin(a)+rad*.62*w2)[..., None]*B[:, None]
        L = R.uniform(.70, 1.12, (n, k, 1)); ro = r.max(1)[:, None, None]*R.uniform(*((.045, .115), (.07, .17), (.12, .28), (.2, .42))[min(l, 3)], (n, k, 1))*np.clip(1-(s/L)**2.2, 0, 1)**.7*(1+.55*vnoise(q0*np.array([1.9, 1, 1]), 155+l)); bead = 1+.38*np.sin(s*m*.95*np.pi+R.uniform(0, 6.28, (n, k, 1)))*smooth(.35, .85, s); ro = np.maximum(ro*bead, 1e-3)*(r.max(1)[:, None, None] > 2e-3)
        ex = lambda A: np.broadcast_to(A[:, None], (n, k, m, 3)).reshape(-1, m, 3); out.append((q.reshape(-1, m, 3), ex(T), ex(G), ro.reshape(-1, m)))
    return out
def ribbons(cv, nw=(13, 7), wid=1.55, seed=0, hole=.30, prong=True):
    """the torn sheets of water between the strands: curled, ruffled, full of holes, split into prongs at the tip. verts, quads (torn ones left out), s, w (-1..1), id. topology does not depend on time"""
    V, F, SS, WW, ID = [], [], [], [], []; o = 0
    for l, k in enumerate(nw):
        p, T, G, r = cv[l]; n, m = r.shape; R = np.random.default_rng(300+seed+l); B = np.cross(T, G); s = np.linspace(0, 1, m)[None, :, None]; w = np.linspace(-1, 1, k)[None, None, :]; idn = np.arange(n)[:, None, None]; rm = r.max(1)[:, None, None]
        half = rm*wid*(.55+.6*np.sin(np.pi*np.clip(s*.8+.12, 0, 1)))*(1-.45*smooth(.6, 1, s)); q = np.stack(np.broadcast_arrays(w*1.7+idn*5.3, s*4., idn*1.9), -1); ru = vnoise(q, 41+l)+.5*vnoise(q*2.1, 42+l)
        v = p[:, :, None]+(half*w)[..., None]*B[:, :, None]+(rm*(-.55*w**2+.42*ru+.15))[..., None]*G[:, :, None]+(rm*.5*vnoise(q*1.3, 47+l)*s)[..., None]*T[:, :, None]
        pr = np.abs(2*((w*R.uniform(1.1, 1.9, (n, 1, 1))+R.random((n, 1, 1))) % 1.)-1); ho = vnoise(np.stack(np.broadcast_arrays(w*2.6+idn*3.1, s*5.5, idn*2.3), -1), 45+l)+.6*vnoise(np.stack(np.broadcast_arrays(w*5.6+idn*3.1, s*11., idn*2.3), -1), 46+l)
        bad = ((pr > 1.25-1.05*smooth(.35, 1., s)) & prong) | (ho > hole+.45*(1-s)); bad = np.broadcast_to(bad, (n, m, k)); i, j, a = np.meshgrid(np.arange(n), np.arange(m-1), np.arange(k-1), indexing="ij"); keep = ~(bad[i, j, a] & bad[i, j+1, a+1] | bad[i, j, a+1] & bad[i, j+1, a]); ix = lambda i, j, a: o+(i*m+j)*k+a
        F.append(np.stack([ix(i, j, a), ix(i, j, a+1), ix(i, j+1, a+1), ix(i, j+1, a)], -1)[keep]); V.append(np.broadcast_to(v, (n, m, k, 3)).reshape(-1, 3)); SS.append(np.broadcast_to(s, (n, m, k)).ravel()); WW.append(np.broadcast_to(w, (n, m, k)).ravel()); ID.append(np.broadcast_to(idn+1000*l, (n, m, k)).ravel()); o += n*m*k
    return np.concatenate(V), np.concatenate(F), np.concatenate(SS), np.concatenate(WW), np.concatenate(ID)
def tubes(cv, nth=(14, 9, 6), flat=.85, seed=0, amp=.30):
    """skin the curves: verts, quads, per-vertex s (0..1), level, id; ridged along the flow like thrown water"""
    V, F, SS, LV, ID = [], [], [], [], []; o = 0
    for l, (p, T, G, r) in enumerate(cv):
        n, m = r.shape; k = nth[l]; th = np.arange(k)/k*2*np.pi; B = np.cross(T, G); idn = np.arange(n)[:, None, None]
        s = np.linspace(0, 1, m)[None, :, None]; ln = np.linalg.norm(p[:, -1]-p[:, 0], axis=-1)[:, None, None]+1
        q = np.stack(np.broadcast_arrays(np.cos(th)[None, None]*1.6+idn*7.1, np.sin(th)[None, None]*1.6+idn*3.7, s*3.5), -1); ns = vnoise(q, 5+seed+l)+.5*vnoise(q*np.array([2.3, 2.3, 2.6]), 9+seed+l)
        rr = r[..., None]*(1+amp*ns); v = p[:, :, None]+rr[..., None]*(G[:, :, None]*(np.cos(th)*flat)[None, None, :, None]+B[:, :, None]*np.sin(th)[None, None, :, None])
        i, j, a = np.meshgrid(np.arange(n), np.arange(m-1), np.arange(k), indexing="ij"); a2 = (a+1) % k; ix = lambda i, j, a: o+(i*m+j)*k+a
        F.append(np.stack([ix(i, j, a), ix(i, j, a2), ix(i, j+1, a2), ix(i, j+1, a)], -1).reshape(-1, 4)); V.append(v.reshape(-1, 3)); SS.append(np.broadcast_to(s, (n, m, k)).ravel()); LV.append(np.full(n*m*k, l)); ID.append(np.repeat(np.arange(n), m*k)); o += n*m*k
    return np.concatenate(V), np.concatenate(F), np.concatenate(SS), np.concatenate(LV), np.concatenate(ID)
ROWS = [(.300, 6., 13, .75), (.335, 7., 16, .7), (.370, 8., 18, .65), (.405, 9., 20, .6), (.440, 10., 21, .5), (.470, 11., 22, .35), (.494, 12., 24, .1), (.504, 11., 22, -.3)]
def heroes(br, n=11, seed=4, u0=.345, u1=.506, L0=15., L1=33., dy=(-20, 16)):
    """big hooks that stand free against the sky, fanned out from the crest down to the tip"""
    R = np.random.default_rng(seed); k = np.linspace(0, 1, n); return np.stack([u0+(u1-u0)*k**.8, br.y0+np.where(np.arange(n) % 2, dy[0], dy[1])*R.uniform(.2, 1, n), (L0+(L1-L0)*k**.7)*R.uniform(.9, 1.1, n), .95-.80*k, R.normal(0, .10, n), R.uniform(1.75, 2.25, n), R.uniform(1.5, 2.1, n)], -1)
def main_wave(): return Breaker()
def main_claws(br, **k): return Claws(br, ROWS, br.y0-74, br.y0+26, seed=3, heroes=heroes(br), kids=(4, 3), kscale=(.50, .50), **k)
