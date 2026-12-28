"""LILIES geometry: pure numpy generators + one mesh writer. Every generator returns a list of parts.
part = dict(V=(n,3), F=(m,3|4), UV=(n,2), tb=(n,3) free colour data, mat=int, extra={name: (n,) or (n,3)})
Flower: every petal vertex is stored as (u, side, lift) + the petal's numbers; pose_petals() (numpy) and ll_fx.open_group() (geometry nodes) use the same formula."""
import numpy as np, math, json, os
HERE = os.path.dirname(os.path.abspath(__file__)); pi = math.pi; TAU = 2*pi
def rng(s): return np.random.default_rng(s)
def nrm(v): return v/np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-12)
def ss(x, a, b): t = np.clip((np.asarray(x, float)-a)/(b-a), 0, 1); return t*t*(3-2*t)
def smooth_noise(r, n, k=3.):
    """periodic 1D noise, n samples, about k bumps"""
    t = np.arange(n)/n*TAU; y = np.zeros(n)
    for o, a in ((1, 1), (2, .55), (4, .3), (8, .16)): f = max(1, int(round(k*o))); y += a*np.sin(f*t+r.uniform(0, TAU))+a*.6*np.sin((f+1)*t+r.uniform(0, TAU))
    return y/2.2
def grid_faces(nu, nv, off=0, wrap=False):
    i = np.arange(nu-1)[:, None]; j = np.arange(nv if wrap else nv-1)[None]; j2 = (j+1) % nv
    return (np.stack([i*nv+j, (i+1)*nv+j, (i+1)*nv+j2, i*nv+j2], -1).reshape(-1, 4)+off).astype(np.int64)
def part(V, F, UV=None, tb=None, mat=0, **extra):
    V = np.asarray(V, float); n = len(V)
    return dict(V=V, F=np.asarray(F), UV=np.zeros((n, 2)) if UV is None else np.asarray(UV, float), tb=np.zeros((n, 3)) if tb is None else np.broadcast_to(np.asarray(tb, float), (n, 3)).copy(), mat=mat, extra=extra)
def join(parts):
    """merge parts of the same material and face size"""
    out = {}
    for p in parts: out.setdefault((p["mat"], p["F"].shape[1]), []).append(p)
    res = []
    for (m, _), L in out.items():
        of = np.cumsum([0]+[len(p["V"]) for p in L]); keys = set(L[0]["extra"])
        res.append(dict(V=np.concatenate([p["V"] for p in L]), F=np.concatenate([p["F"]+o for p, o in zip(L, of)]), UV=np.concatenate([p["UV"] for p in L]), tb=np.concatenate([p["tb"] for p in L]), mat=m, extra={k: np.concatenate([p["extra"][k] for p in L]) for k in keys}))
    return res
def xform(p, R=None, t=(0, 0, 0), s=1.):
    q = dict(p); V = p["V"]*s; q["V"] = (V if R is None else V@np.asarray(R).T)+np.asarray(t); return q
def rotz(a): c, s = math.cos(a), math.sin(a); return np.array([[c, -s, 0], [s, c, 0], [0, 0, 1.]])
def rotx(a): c, s = math.cos(a), math.sin(a); return np.array([[1., 0, 0], [0, c, -s], [0, s, c]])
def roty(a): c, s = math.cos(a), math.sin(a); return np.array([[c, 0, s], [0, 1., 0], [-s, 0, c]])

# ------------------------------------------------------------------ flower
def petal_shape(u, W, kind):
    """half width along the petal"""
    if kind == "sepal": return W*np.clip(u+.10, 0, 1)**.42*np.clip(1-u**3.2, 0, 1)**.62
    if kind == "inner": return W*np.clip(u+.05, 0, 1)**.50*np.clip(1-u**2.6, 0, 1)**.70
    return W*np.clip(u+.055, 0, 1)**.62*np.clip(1-u**3.0, 0, 1)**.64
def giant_spec(seed=11, n=38):
    P = flower_spec(seed, n)
    for p in P: p['r0'] = .40+.045*max(0., p['w']-.45)/.55; p['A1'] = 62+3*p['w']; p['B1'] = 74-5*p['w']; p['W'] *= 1.62 if p['kind'] != 'sepal' else 1.72
    for i, b, a in ((0, 40, 0), (2, 54, 0), (3, 66, 1), (5, 63, 1), (1, 62, 1)): P[i]['B1'] = b; P[i]['A1'] += a                  # a bud about to open: some tips already stand off
    return P
GRC = .40                                                                                                  # the closed bud stands on 40 % of the open radius
def flower_spec(seed, n_petals=26, open_max=1., cup=1.):
    """list of petals, radius of the open flower about 1. Angles in degrees above the horizon: closed A1+B1*u, open A2+B2*u"""
    r = rng(seed); P = []; ga = 137.508
    for k in range(4): P.append(dict(kind="sepal", az=k*90+r.normal(0, 4), L=.98*r.uniform(.95, 1.04), W=.215, r0=.075, z0=-.012, A1=57, B1=66, A2=r.uniform(-9, 0), B2=r.uniform(6, 20), cup=.20, w=0.))
    for i in range(n_petals):
        w = (i+.5)/n_petals; L = 1.0-.36*w**1.25; az = 45+i*ga+r.normal(0, 5)
        P.append(dict(kind="petal" if w < .72 else "inner", az=az, L=L*r.uniform(.94, 1.05), W=(.205-.085*w)*r.uniform(.92, 1.07), r0=.085-.035*w, z0=.004+.030*w, A1=60+6*w, B1=60-14*w, A2=(6+60*w**1.05+r.normal(0, 3.0))*cup, B2=r.uniform(4, 22)*(1-.4*w), cup=r.uniform(.20, .32), w=.08+.92*w))
    return P
def flower_parts(spec, nu=14, nv=7, seed=0, ruffle=1., thick=0., tip=1.):
    """petals as vertex data for the opening formula. mat 0 = petal, 1 = sepal"""
    r = rng(seed+101); out = []
    for i, p in enumerate(spec):
        u = (1-(1-np.linspace(0, 1, nu))**tip)**.92; v = np.linspace(-1, 1, nv); v = np.sign(v)*np.abs(v)**.9; U, Vv = np.meshgrid(u, v, indexing="ij"); W = petal_shape(U, p["W"], p["kind"])*p["L"]
        a, b, c, d = r.uniform(0, TAU, 4); edge = np.abs(Vv)**3
        y = W*Vv*(1+.018*ruffle*np.sin(U*23+a)*edge)+p["L"]*.035*ruffle*np.sin(U*3.1+b)*U
        h = p["cup"]*W*(Vv**2)*(1-.35*U)+ruffle*p["L"]*(.010*np.sin(U*9+a+Vv*1.4)*edge+.007*np.sin(U*17+c-Vv*2)*edge+.005*np.sin(U*31+d)*edge)
        h += p["L"]*.010*np.exp(-(Vv/.10)**2)*np.sin(np.clip(U, 0, 1)*pi)*-1                                    # middle fold
        h += p["L"]*.030*ruffle*r.normal(0, 1)*Vv*U**2                                                         # twist of the tip
        h *= np.clip(W/(p["W"]*p["L"]*.45), 0, 1)                                                                # a tip without width has no height either: no beak
        n = nu*nv; R = r.uniform(0, 1); c1 = np.ones(n)
        out.append(part(np.zeros((n, 3)), grid_faces(nu, nv), np.stack([U.ravel(), Vv.ravel()*.5+.5], 1), np.stack([c1*R, c1*p["w"], U.ravel()], 1), 1 if p["kind"] == "sepal" else 0,
            pa=np.stack([U.ravel(), y.ravel(), h.ravel()], 1), pb=np.stack([c1*math.radians(p["A1"]), c1*math.radians(p["B1"]), c1*math.radians(p["A2"])], 1),
            pc=np.stack([c1*math.radians(p["B2"]), c1*p["L"], c1*p["r0"]], 1), pd=np.stack([c1*math.radians(p["az"]), c1*(p["w"]*.45+.10*r.uniform(0, 1)), c1*p["z0"]], 1)))
    return out
def pose_petals(q, t, rc=1.):
    """numpy version of the opening: t 0..1 for the whole flower"""
    e = q["extra"]; u, y, h = e["pa"].T; A1, B1, A2 = e["pb"].T; B2, L, r0 = e["pc"].T; az, dl, z0 = e["pd"].T
    k = ss(t*1.55-dl, 0, 1); A = A1+(A2-A1)*k; B = B1+(B2-B1)*k; B = np.where(np.abs(B) < 1e-3, 1e-3, B); a = A+B*u
    r0 = r0*(rc+(1-rc)*k); x = r0+L*(np.sin(a)-np.sin(A))/B-np.sin(a)*h; z = z0+L*(np.cos(A)-np.cos(a))/B+np.cos(a)*h
    s = .62+.38*k; y = y*s                                                                                     # folded petals are narrower
    q = dict(q); q["V"] = np.stack([x*np.cos(az)-y*np.sin(az), x*np.sin(az)+y*np.cos(az), z], 1); q["extra"] = {}; return q
def stamen(seed, kind=.5, nu=16, lod=0):
    """one stamen, height about 1, stands at the origin and leans along +x. kind 0 = outer, broad like a petal, 1 = inner, thin. mat 0 filament, 1 anther"""
    r = rng(seed); nv = 9 if lod == 0 else 5; u = np.linspace(0, 1, nu); w = (.050*(1-kind)**1.4+.0105)*(1-.42*u)*(1+.12*np.sin(u*9+r.uniform(0, 6)))*(1-.86*np.clip((u-.86)/.14, 0, 1)**2.2)*(.72+.28*np.clip(u/.12, 0, 1)); lean = r.uniform(.05, .16); bend = r.uniform(-.10, .30)*(.4+kind)
    cx = lean*u+bend*np.clip(u-.35, 0, 1)**2*1.6; cz = u-.10*np.clip(u-.55, 0, 1)**2; cy = .03*np.sin(u*3+r.uniform(0, 6)); C = np.stack([cx, cy, cz], 1); T = nrm(np.gradient(C, axis=0)); S = np.tile([0, 1., 0], (nu, 1)); N = nrm(np.cross(S, T)); an = np.linspace(0, TAU, 2*nv, endpoint=False)
    def tube(c, t, s, n, wi, th, mat, tag):
        m = len(c); V = c[:, None]+np.cos(an)[None, :, None]*wi[:, None, None]*s[:, None]+np.sin(an)[None, :, None]*th[:, None, None]*n[:, None]; k = 2*nv
        return part(V.reshape(-1, 3), grid_faces(m, k, wrap=True), np.stack([np.tile(np.arange(k)/k, m), np.repeat(np.linspace(0, 1, m), k)], 1), np.tile([r.uniform(0, 1), tag, 0.], (m*k, 1)), mat)
    cap = np.where(u > .985, .05, 1.); out = [tube(C, T, S, N, w*cap, w*.24*cap+.004*cap, 0, 0.)]
    i0 = int(nu*(.50+.06*r.uniform(-1, 1))); m = max(6, (nu-i0)*2); t = np.linspace(i0/(nu-1), .985, m)          # two long pollen sacs on the inner face
    c = np.stack([np.interp(t, u, C[:, i]) for i in range(3)], 1); tt = nrm(np.gradient(c, axis=0)); s = np.tile([0, 1., 0], (m, 1)); n = nrm(np.cross(s, tt)); prof = np.sin(np.clip(np.linspace(0, 1, m), .02, .98)*pi)**.35; wi = np.interp(t, u, w)
    for sg in (-1, 1): out.append(tube(c+s*(sg*wi*.46)[:, None]-n*(wi*.20+.006)[:, None]*-1, tt, s, n, (wi*.40+.004)*prof, (wi*.30+.010)*prof*(1+.10*np.sin(t*70+sg)), 1, 1.))
    return out
def stigma(n_ray=24, nr=30, na=288):
    """the golden disc in the middle: a shallow cup with rays and curved horns. radius 1"""
    r = np.linspace(0, 1, nr); a = np.linspace(0, TAU, na, endpoint=False); R, A = np.meshgrid(r, a, indexing="ij"); ray = np.cos(A*n_ray)*.5+.5
    z = .16*R**2+.050*ray**1.5*ss(R, .08, .4)*(1-.3*R)+.07*np.exp(-(R/.10)**2); q = ss(R, .78, 1.0); rr = R-.10*(1-ray**2)*q-.05*ray**2*ss(R, .92, 1.); z = z+.24*ray**2*q**1.3
    V = np.stack([rr*np.cos(A), rr*np.sin(A), z], -1).reshape(-1, 3); return [part(V, grid_faces(nr, na, wrap=True), np.stack([R.ravel(), A.ravel()/TAU], 1), np.stack([R.ravel(), ray.ravel(), R.ravel()*0], 1), 0)]
def flower_static(seed, t, n_petals=24, nu=9, nv=5, stamens=34, cup=1., ruffle=1.):
    """a finished small flower, radius about 1. mats: 0 petal, 1 sepal, 2 filament, 3 anther"""
    r = rng(seed+7); L = [pose_petals(q, t) for q in flower_parts(flower_spec(seed, n_petals, cup=cup), nu, nv, seed, ruffle)]
    if t > .45:
        for i in range(stamens):
            w = (i+.5)/stamens; k = r.integers(0, 6); az = i*2.39996; st = stamen(int(seed*13+k), w, 7, 1); s = .27*(1-.30*w)*r.uniform(.85, 1.1); tilt = (.95-.75*w)*(.55+.45*t); R = rotz(az)@roty(tilt)
            for q in st: q["mat"] += 2; L.append(xform(q, R, (math.cos(az)*.085*(1-.5*w), math.sin(az)*.085*(1-.5*w), .02), s))
        for q in stigma(12, 6, 48): q["mat"] = 3; L.append(xform(q, None, (0, 0, .045), .075))
    for q in L: q["extra"] = {}
    return join(L)

# ------------------------------------------------------------------ pads
def pad(seed, nr=14, na=96, rim=.05, holes=2, wav=1.):
    """leaf of a water lily, radius 1, lies on z=0. mat 0"""
    r = rng(seed); gap = r.uniform(.10, .26); a = np.linspace(gap/2, TAU-gap/2, na); q = np.linspace(0, 1, nr)**.8; Q, A = np.meshgrid(q, a, indexing="ij")
    ed = np.interp(a, np.linspace(0, TAU, 256), smooth_noise(r, 256, 4)); e2 = np.interp(a, np.linspace(0, TAU, 512), smooth_noise(r, 512, 19)); d = np.minimum(a-gap/2, TAU-gap/2-a)
    Ro = (1+.030*ed+.010*e2)*(.80+.20*ss(d, 0, .42)); bite = np.ones(na)
    for _ in range(r.integers(0, holes+1)): c = r.uniform(.6, TAU-.6); w = r.uniform(.03, .10); bite *= 1-r.uniform(.05, .20)*np.exp(-((a-c)/w)**2)
    R = Q*(Ro*bite)[None]; A2 = A+(gap*.35)*(1-Q)**2*np.sign(A-pi)*-1*np.exp(-np.minimum(A-gap/2, TAU-gap/2-A)*2)
    w1 = np.interp(a, np.linspace(0, TAU, 256), smooth_noise(r, 256, 3)); w2 = np.interp(a, np.linspace(0, TAU, 256), smooth_noise(r, 256, 7))
    z = .006+wav*(.020*w1[None]*Q**2+.010*w2[None]*Q**4)+rim*np.clip((Q-.86)/.14, 0, 1)**2*(.7+.5*w2[None])-.012*np.exp(-(Q/.10)**2); z = np.maximum(z, .003)
    V = np.stack([R*np.cos(A2), R*np.sin(A2), z], -1).reshape(-1, 3); return [part(V, grid_faces(nr, na)[:, ::1], np.stack([R.ravel()*np.cos(A2.ravel())*.5+.5, R.ravel()*np.sin(A2.ravel())*.5+.5], 1), np.stack([Q.ravel(), A.ravel()/TAU, np.full(Q.size, r.uniform(0, 1))], 1), 0)]
def dome(n=16, m=32, h=.62):
    """dew drop lying on a leaf, radius 1: closed lens shape"""
    t = np.linspace(0, 1, n); pr = np.sin(t*pi*.5)**.8; prof = [(math.sin(x*pi*.5), h*math.cos(x*pi*.5)) for x in t]+[(1.03, -.015)]; k = len(prof); a = np.arange(m)/m*TAU
    V = np.array([[(p*math.cos(b), p*math.sin(b), z) for b in a] for p, z in prof]).reshape(-1, 3); return [part(V, grid_faces(k, m, wrap=True), mat=0)]
def sphere(n=12, m=20): t = np.linspace(0, pi, n); a = np.arange(m)/m*TAU; V = np.array([[(math.sin(x)*math.cos(b), math.sin(x)*math.sin(b), math.cos(x)) for b in a] for x in t]).reshape(-1, 3); return [part(V, grid_faces(n, m, wrap=True), mat=0)]
def thread(seed, n=60, m=10):
    """a pulled thread of water from z=0 to z=1, wide at both ends, beads in it; radius in units of the leaf (scale x and y with the leaf)"""
    r = rng(seed); t = np.linspace(0, 1, n); rad = .010+.10*np.exp(-t/.035)+.13*np.exp(-(1-t)/.05);
    for _ in range(r.integers(4, 9)): rad += r.uniform(.006, .022)*np.exp(-((t-r.uniform(.12, .88))/r.uniform(.008, .020))**2)
    w = .03*np.sin(t*pi); a = np.arange(m)/m*TAU; V = np.stack([np.cos(a)[None]*rad[:, None]+(w*np.sin(t*7+r.uniform(0, 6)))[:, None], np.sin(a)[None]*rad[:, None]+(w*np.sin(t*5+r.uniform(0, 6)))[:, None], np.repeat(t[:, None], m, 1)], -1).reshape(-1, 3)
    return [part(V, grid_faces(n, m, wrap=True), np.stack([np.repeat(t, m), np.tile(np.arange(m)/m, n)], 1), mat=0)]

# ------------------------------------------------------------------ willow, grasses
_LV = None
def leaves(sp="willow"):
    global _LV
    if _LV is None: _LV = json.load(open(os.path.join(HERE, "tex", "leaves.json")))
    return _LV[sp]
def willow_strand(seed, L=3.4, n=120, K=2, up=0., leaf=.115, wide=.62, twig=.0032):
    """hanging branch from the origin down to z=-L. up 0..1 bends it upwards. mats 0 leaf, 1 twig"""
    r = rng(seed); m = 28; t = np.linspace(0, 1, m); ph = r.uniform(0, TAU, 4); sway = .05*L
    ang = -pi/2+up*pi*.92*np.clip(t*1.5, 0, 1)**.8; dx = np.cos(ang); dz = np.sin(ang); st = L/(m-1); x = np.concatenate([[0], np.cumsum((dx[1:]+dx[:-1])/2*st)]); z = np.concatenate([[0], np.cumsum((dz[1:]+dz[:-1])/2*st)])
    C = np.stack([x+sway*np.sin(t*2.6+ph[0])*t, sway*np.sin(t*3.3+ph[1])*t, z], 1); T = nrm(np.gradient(C, axis=0)); a3 = np.arange(4)/4*TAU; X = nrm(np.cross(T, [.3, .9, .2])); Y = np.cross(T, X); rad = twig*(1.15-.85*t)
    tw = part((C[:, None]+(np.cos(a3)[None, :, None]*X[:, None]+np.sin(a3)[None, :, None]*Y[:, None])*rad[:, None, None]).reshape(-1, 3), grid_faces(m, 4, wrap=True), tb=(r.uniform(0, 1), 0, 0), mat=1)
    s = np.sort((np.arange(n)+r.uniform(-.4, .4, n)+.8)/(n+.6)); s = np.clip(s, .01, 1); at = lambda A: np.stack([np.interp(s, t, A[:, i]) for i in range(3)], 1); B, D = at(C), nrm(at(T)); az = np.arange(n)*2.4+r.normal(0, .5, n); xx, yy = nrm(at(X)), nrm(at(Y)); sd = xx*np.cos(az)[:, None]+yy*np.sin(az)[:, None]
    ld = nrm(D*r.uniform(.75, 1.4, (n, 1))+sd*r.uniform(.45, 1.0, (n, 1))+np.array([0, 0, -.35*(1-up)])+r.normal(0, .12, (n, 3))); nn = sd*-1+np.array([0, 0, .6])+r.normal(0, .35, (n, 3)); nn = nrm(nn-ld*(nn*ld).sum(-1, keepdims=True)); si = np.cross(nn, ld)
    S = leaf*r.uniform(.55, 1.2, n)*(1-.35*s**4)*np.clip(s*9, .5, 1); lv = leaves(); pick = r.choice(len(lv), n, p=[.2, .2, .15, .25, .15, .05][:len(lv)] if len(lv) == 6 else None); out = [tw]
    for li, lf in enumerate(lv):
        I = np.where(pick == li)[0]
        if not len(I): continue
        k = 2+2*K; b, d, nm, sv, Z = B[I], ld[I], nn[I], si[I], S[I][:, None]; bend = r.uniform(.05, .30, (len(I), 1)); cur = lambda q: b+d*Z*(q+.06)-nm*Z*bend*q*q
        P = lf["pts"][str(K)]; vs = [cur(0.), cur(1.)]; uv = [lf["base"], lf["tip"]]
        for q, l, rr, lx, ly, rx, ry in P: vs.append(cur(q)-sv*Z*l*wide+nm*Z*.22*l); uv.append([lx, ly])
        for q, l, rr, lx, ly, rx, ry in P: vs.append(cur(q)+sv*Z*rr*wide+nm*Z*.22*rr); uv.append([rx, ry])
        F = []
        for ch, fl in (([0]+[2+i for i in range(K)]+[1], True), ([0]+[2+K+i for i in range(K)]+[1], False)):
            for i in range(1, len(ch)-1): F.append((ch[0], ch[i+1], ch[i]) if fl else (ch[0], ch[i], ch[i+1]))
        F = (np.arange(len(I))[:, None, None]*k+np.array(F)[None]).reshape(-1, 3); rd = r.uniform(0, 1, len(I))
        out.append(part(np.stack(vs, 1).reshape(-1, 3), F, np.tile(np.array(uv), (len(I), 1)), np.stack([np.repeat(rd, k), np.repeat(s[I], k), np.ones(len(I)*k)], 1), 0))
    return join(out)
def tuft(seed, n=46, H=1.3, spread=.9, w=.011, arch=1., seg=8, iris=False):
    """reeds, grasses, iris: arching blades. mat 0. tb = (random, along, 0)"""
    r = rng(seed); out = []
    for i in range(n):
        az = r.uniform(0, TAU); L = H*r.uniform(.55, 1.25); a0 = math.radians(r.uniform(66, 88)); drop = math.radians(r.uniform(25, 120)*arch); t = np.linspace(0, 1, seg); a = a0-drop*t**1.7; st = L/(seg-1)
        x = np.concatenate([[0], np.cumsum(np.cos((a[1:]+a[:-1])/2)*st)]); z = np.concatenate([[0], np.cumsum(np.sin((a[1:]+a[:-1])/2)*st)]); wd = w*r.uniform(.7, 1.4)*np.clip(1.05-t**(2.6 if iris else 1.6), .02, 1)*(1 if iris else np.clip(.55+t*2, 0, 1))
        tw = r.normal(0, .5)*t; b = np.array([r.normal(0, .10*spread), r.normal(0, .10*spread), -.05]); c, s = math.cos(az), math.sin(az); V = []
        for k, (o, f) in enumerate(((-1, .35), (0, 0), (1, .35))): y = o*wd*np.cos(tw); q = f*wd+o*wd*np.sin(tw); V.append(np.stack([x-np.sin(a)*q, y, z+np.cos(a)*q], 1))
        V = np.stack(V, 1).reshape(-1, 3); V = np.stack([V[:, 0]*c-V[:, 1]*s, V[:, 0]*s+V[:, 1]*c, V[:, 2]], 1)+b; rd = r.uniform(0, 1)
        out.append(part(V, grid_faces(seg, 3), np.stack([np.tile([0, .5, 1], seg), np.repeat(t, 3)], 1), np.stack([np.full(seg*3, rd), np.repeat(t, 3), np.zeros(seg*3)], 1), 0))
    return join(out)

# ------------------------------------------------------------------ the Japanese bridge (runs along x, crosses the water in y)
BR = dict(R=9.8, top=2.02, half=6.6, depth=1.9)                                                          # radius of the arch, height of the deck in the middle, half length, width of the bridge
def arch_z(x, R=BR["R"], top=BR["top"]): return top-R+np.sqrt(np.maximum(R*R-np.asarray(x, float)**2, .01))
def sweep(C, Up, w, h, bev=.010, uvs=1., tb=(0, 0, 0), mat=0, caps=True):
    """rounded box along a line. w across, h along Up"""
    C = np.asarray(C, float); m = len(C); T = nrm(np.gradient(C, axis=0)); U = np.broadcast_to(np.asarray(Up, float), C.shape); U = nrm(U-T*(U*T).sum(-1, keepdims=True)); S = np.cross(T, U); a, b = w/2, h/2; e = min(bev, a*.6, b*.6); k = e*.3
    pr = [(-a+e, -b), (a-e, -b), (a-k, -b+k), (a, -b+e), (a, b-e), (a-k, b-k), (a-e, b), (-a+e, b), (-a+k, b-k), (-a, b-e), (-a, -b+e), (-a+k, -b+k)]; n = len(pr); pr = pr+pr[:1]; pe = np.concatenate([[0], np.cumsum([math.dist(p, q) for p, q in zip(pr, pr[1:])])])
    V = np.stack([C+S*x+U*y for x, y in pr], 1).reshape(-1, 3); s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(C, axis=0), axis=1))]); r0 = tb[0]*7.3
    UV = np.stack([np.tile(pe, m)*uvs+r0, np.repeat(s, n+1)*uvs+r0*1.7], 1); F = grid_faces(m, n+1)[:, ::-1]; out = [part(V, F, UV, tb, mat)]
    if caps:
        for i, fl in ((0, False), (m-1, True)): v = V[i*(n+1):i*(n+1)+n]; c = v.mean(0); W = np.concatenate([v, c[None]]); f = np.array([(j, (j+1) % n, n) for j in range(n)]); out.append(part(W, f if fl else f[:, ::-1], np.stack([(W-c)@S[i]+r0, (W-c)@U[i]], 1)*uvs, tb, mat))
    return out
def bridge(seed=3, x0=None, x1=None, posts=None, detail=1.):
    """mats 0 paint, 1 bare planks"""
    r = rng(seed); L = []; h = BR["half"]; x0 = -h if x0 is None else x0; x1 = h if x1 is None else x1; n = max(6, int((x1-x0)*7*detail)); xs = np.linspace(x0, x1, n); d = BR["depth"]/2; R = BR["R"]; cz = BR["top"]-R
    rad = lambda x: np.stack([x/R, 0*x, np.sqrt(np.maximum(1-(x/R)**2, .001))], -1); arc = lambda x, y, off: np.stack([x, 0*x+y, 0*x+cz], -1)+rad(x)*0+np.stack([0*x, 0*x, np.sqrt(np.maximum((R+off)**2-x**2, .01))], -1); tb = lambda: (r.uniform(0, 1), r.uniform(0, 1), 0)
    for sy in (-1, 1):
        L += sweep(arc(xs, sy*d, -.13), rad(xs), .115, .235, .014, tb=tb()); L += sweep(arc(xs, sy*(d+.012), .018), rad(xs), .175, .040, .010, tb=tb())       # main beam and the moulding on it
        L += sweep(arc(xs, sy*d, 1.065), rad(xs), .118, .062, .018, tb=tb()); L += sweep(arc(xs, sy*d, .575), rad(xs), .062, .080, .012, tb=tb())                # hand rail, middle rail
        for px in (posts if posts is not None else [-5.95, -4.25, -2.55, -.02, 1.70, 3.40, 5.10] if False else np.arange(-3, 4)*1.72+.0):
            if x0 < px < x1:
                u = rad(np.array([px]))[0]; b = np.array([px, sy*d, arch_z(px)]); u = nrm(u*np.array([.55, 1, 1])); L += sweep([b-u*.16, b+u*.45, b+u*1.045], (1, 0, 0), .098, .098, .014, tb=tb()); q = b+np.array([0, sy*.056, 0])
                for z in (-.08, .05): L += sweep([q+u*z-[0, 0, 0], q+u*z+np.array([0, sy*.016, 0])], (0, 0, 1), .026, .026, .008, tb=tb())                       # bolt heads
    w = .118
    for x in np.arange(x0+.06, x1-.04, w): x += r.normal(0, .002); c = arc(np.array([x]), 0, .030+r.normal(0, .003))[0]; e = d+.10+r.normal(0, .012); L += sweep([c+[0, -e, 0], c+[0, 0, 0], c+[0, e, 0]], rad(np.array([x]))[0], w-.009, .034, .005, tb=tb(), mat=1)
    return join(L)

# ------------------------------------------------------------------ splash
def splash_crown(seed, n=90):
    """thin wall of water with fingers, radius 1, height about 1: static shape, scaled in time"""
    r = rng(seed); a = np.linspace(0, TAU, n*3, endpoint=False); t = np.linspace(0, 1, 18); f = np.interp(a, np.linspace(0, TAU, 1024), smooth_noise(r, 1024, 16)); f2 = np.interp(a, np.linspace(0, TAU, 1024), smooth_noise(r, 1024, 5)); H = .55+.45*np.clip(f, 0, 2)+.16*f2
    Q, A = np.meshgrid(t, a, indexing="ij"); R = 1+.34*Q**1.6*(1+.2*f2)[None]; z = H[None]*Q; th = .03*(1-Q)+.012; V = np.stack([R*np.cos(A), R*np.sin(A), z], -1).reshape(-1, 3); return [part(V, grid_faces(18, len(a), wrap=True), np.stack([A.ravel()/TAU, Q.ravel()], 1), mat=0)]

# ------------------------------------------------------------------ life under water
def koi(seed, nu=46, na=26):
    """carp, length 1, head towards +x, back up +z. tb = (along the body 0 head .. 1 tail, side, is fin). mats 0 body, 1 fin, 2 eye"""
    r = rng(seed); u = np.linspace(0, 1, nu); hh = np.interp(u, [0, .03, .10, .22, .38, .60, .80, .90, 1], [.012, .040, .070, .102, .112, .086, .043, .034, .040]); ww = np.interp(u, [0, .03, .10, .22, .38, .60, .80, .90, 1], [.016, .042, .060, .076, .076, .052, .020, .012, .004]); k = np.array([.25, .5, .25])
    for _ in range(2): hh[1:-1], ww[1:-1] = np.convolve(hh, k, "same")[1:-1], np.convolve(ww, k, "same")[1:-1]
    a = np.arange(na)/na*TAU; V = np.stack([np.repeat(.5-u[:, None], na, 1), ww[:, None]*np.sign(np.cos(a))*np.abs(np.cos(a))**.9, hh[:, None]*np.sin(a)*np.where(np.sin(a) > 0, 1., .86)+.012*np.sin(u*pi)[:, None]], -1).reshape(-1, 3)
    out = [part(V, grid_faces(nu, na, wrap=True), np.stack([np.repeat(u, na)*6, np.tile(np.arange(na)/na*4, nu)], 1), np.stack([np.repeat(u, na), np.tile(np.sin(a), nu), np.zeros(nu*na)], 1), 0)]
    def fin(base0, base1, tip0, tip1, n=14, m=9, bulge=.0, notch=0., side=np.array([0, 0, 0.]), fan=0.):
        s = np.linspace(0, 1, n)[:, None, None]; t = np.linspace(0, 1, m)[None, :, None]; b = np.array(base0)*(1-s)+np.array(base1)*s; e = np.array(tip0)*(1-s)+np.array(tip1)*s; P = b*(1-t)+e*t+(np.array(side)*bulge*np.sin(s*pi)*t); P = P-(e-b)*(notch*np.sin(s*pi)*t**2); P = P-(e-b)*(fan*(1-np.sin(pi*(.10+.80*s))**.7)+.035*(fan > 0)*(.5+.5*np.sin(s*46)))*t; P[..., 2] -= .022*(fan > 0)*t[..., 0]**2; P[..., 1] += .006*np.sin(s[..., 0]*19+r.uniform(0, 6))*t[..., 0]
        U = np.stack([np.repeat(np.linspace(0, 1, n), m)*9, np.tile(np.linspace(0, 1, m), n)], 1); X = P.reshape(-1, 3); return part(X, grid_faces(n, m), U, np.stack([np.clip(.5-X[:, 0], 0, 1.4), U[:, 1], np.ones(n*m)], 1), 1)
    out += [fin((.13, 0, .118), (-.22, 0, .078), (.03, 0, .205), (-.30, 0, .115)), fin((-.49, 0, .034), (-.49, 0, -.030), (-.76, 0, .150), (-.74, 0, -.125), 20, 12, notch=.42), fin((-.195, 0, -.036), (-.305, 0, -.020), (-.270, 0, -.122), (-.385, 0, -.062), 22, 10, fan=.55)]
    for s in (-1, 1): out += [fin((.278, s*.060, -.036), (.212, s*.062, -.054), (.245, s*.235, -.070), (.050, s*.150, -.105), 26, 12, fan=.62), fin((.030, s*.032, -.066), (-.045, s*.030, -.062), (-.005, s*.115, -.135), (-.140, s*.066, -.112), 22, 10, fan=.62)]
    for s in (-1, 1): e = sphere(8, 12)[0]; e = xform(e, None, (.405, s*.050, .022), .0125); e["mat"] = 2; out.append(e)
    return out
def shaft(seed, L=9., w0=.10, w1=.55):
    """a sheet of light that hangs down from the surface along -z"""
    r = rng(seed); n = 10; t = np.linspace(0, 1, n); w = w0+(w1-w0)*t; V = np.stack([np.stack([x*w, 0*w, -L*t], 1) for x in (-1, -.5, 0, .5, 1)], 1).reshape(-1, 3); return [part(V, grid_faces(n, 5), np.stack([np.tile(np.linspace(0, 1, 5), n), np.repeat(t, 5)], 1), (r.uniform(0, 1), 0, 0), 0)]

# ------------------------------------------------------------------ dragonfly
def dragonfly(seed=1):
    """length 1, head towards +x, back +z. mats: 0 body, 1 wing, 2 eye. extra attr wing: 0 body, +-1 front pair left/right, +-2 hind pair; tb = (along, across, wing part)"""
    r = rng(seed); out = []
    def lathe(C, rad, mat, n=16, sq=1.):
        C = np.asarray(C, float); a = np.arange(n)/n*TAU; t = nrm(np.gradient(C, axis=0)); Y = np.tile([0, 1., 0], (len(C), 1)); Z = np.cross(t, Y); V = (C[:, None]+(np.cos(a)[None, :, None]*Y[:, None]+np.sin(a)[None, :, None]*Z[:, None]*sq)*np.asarray(rad)[:, None, None]).reshape(-1, 3); k = np.repeat(np.linspace(0, 1, len(C)), n); return part(V, grid_faces(len(C), n, wrap=True), np.stack([k*10, np.tile(np.arange(n)/n*4, len(C))], 1), np.stack([k, np.tile(np.sin(a), len(C)), 0*k], 1), mat, wing=0*k)
    u = np.linspace(0, 1, 90); seg = 1-.16*np.abs(np.cos(u*pi*9.))**14; ab = np.stack([.10-.74*u, 0*u, .0+.030*np.sin(u*2.2)-.045*u**2], 1); out.append(lathe(ab, np.interp(u, [0, .06, .14, .5, .86, .96, 1], [.030, .032, .021, .017, .022, .017, .004])*seg, 0))
    u = np.linspace(0, 1, 30); out.append(lathe(np.stack([.335-.27*u, 0*u, .012*np.sin(u*pi)], 1), .058*np.sin(np.clip(u*.92+.05, 0, 1)*pi)**.6, 0, 20, 1.15)); out.append(lathe(np.stack([.415-.07*u, 0*u, 0*u], 1), .042*np.sin(np.clip(u*.96+.02, 0, 1)*pi)**.5, 0, 16, .9))
    for s in (-1, 1): e = xform(sphere(14, 20)[0], None, (.392, s*.036, .012), 1.); e["V"] = (e["V"]-np.array([.392, s*.036, .012]))*np.array([.036, .038, .042])+np.array([.392, s*.036, .012]); e["mat"] = 2; e["extra"] = dict(wing=np.zeros(len(e["V"]))); out.append(e)
    for w, (x0, L, W, sw) in enumerate(((.265, .60, .115, .10), (.165, .56, .165, -.10))):
        for s in (-1, 1):
            nu, nv = 40, 14; a, b = np.meshgrid(np.linspace(0, 1, nu), np.linspace(0, 1, nv), indexing="ij"); ch = W*np.interp(a, [0, .08, .3, .7, .92, 1], [.22, .42, .85, 1., .72, .10] if w == 0 else [.30, .75, 1., .86, .55, .08]); X = x0+sw*a**1.5+.02*np.sin(a*pi)-b*ch+.0*a; Y = s*(.035+a*L); Z = .048+.020*a-.03*a*a+.0035*np.sin(b*ch/W*42)*(1-b)
            V = np.stack([X, Y, Z], -1).reshape(-1, 3); F = grid_faces(nu, nv); out.append(part(V, F if s > 0 else F[:, ::-1], np.stack([a.ravel(), (b*ch/W).ravel()], 1), np.stack([a.ravel(), b.ravel(), np.ones(nu*nv)], 1), 1, wing=np.full(nu*nv, float(s*(w+1)))))
    for i, x in enumerate((.30, .25, .19)):
        for s in (-1, 1): t = np.linspace(0, 1, 10); out.append(lathe(np.stack([x+.10*t*(1-i*.7), s*(.03+.075*np.sin(t*pi*.8)), -.045-.095*t+.03*np.sin(t*pi)], 1), .0045*(1.2-t*.6), 0, 6))
    return out

# ------------------------------------------------------------------ wooded hills around the lake
def crowns(x, y, cell, seed):
    """height 0..1 of a closed canopy seen from far: one dome per jittered cell. returns height, random number of the tree"""
    x, y = np.asarray(x, float), np.asarray(y, float); ix, iy = np.floor(x/cell).astype(int), np.floor(y/cell).astype(int); best = np.zeros(x.shape); idn = np.zeros(x.shape)
    def h(i, j, k): v = np.sin(i*127.1+j*311.7+k*74.7+seed*13.3)*43758.5453; return v-np.floor(v)
    for a in (-1, 0, 1):
        for b in (-1, 0, 1):
            i, j = ix+a, iy+b; px, py = (i+.5+(h(i, j, 1)-.5)*.8)*cell, (j+.5+(h(i, j, 2)-.5)*.8)*cell; r = cell*(.55+.40*h(i, j, 3)); d = np.sqrt((x-px)**2+(y-py)**2)/r; v = np.sqrt(np.clip(1-d*d, 0, 1))*(.55+.45*h(i, j, 4)); m = v > best; best = np.where(m, v, best); idn = np.where(m, h(i, j, 5), idn)
    return best, idn
def hills(r0, depth, na=1500, nr=120, seed=3):
    """ring of wooded hills, z=0 at the lake. tb = (tree number, height in the crown, distance 0..1)"""
    a = np.arange(na)/na*TAU; q = np.linspace(0, 1, nr)**1.35; A, Q = np.meshgrid(a, q, indexing="ij"); R = r0+Q*depth+4*np.sin(A*11)+2.5*np.sin(A*23+1); X, Y = R*np.cos(A), R*np.sin(A); z = np.maximum(0, Q-.02)**.8*np.maximum(14, 34+26*np.sin(A*3+1)+16*np.sin(A*7+2)+9*np.sin(A*17))*1.4-1.; c, i = crowns(X, Y, 11., seed); c2, _ = crowns(X, Y, 3.6, seed+1); on = np.clip(Q/.012, 0, 1); z = z+on*(c*8.5+c2*1.6)
    F = np.stack([np.arange(na)[:, None]*nr+np.arange(nr-1)[None], ((np.arange(na)+1) % na)[:, None]*nr+np.arange(nr-1)[None], ((np.arange(na)+1) % na)[:, None]*nr+np.arange(1, nr)[None], np.arange(na)[:, None]*nr+np.arange(1, nr)[None]], -1).reshape(-1, 4)[:, ::-1]; return [part(np.stack([X, Y, z], -1).reshape(-1, 3), F, np.stack([A.ravel()*40, Q.ravel()*20], 1), np.stack([i.ravel(), c.ravel(), Q.ravel()], 1))]

# ------------------------------------------------------------------ egret
def egret(phase, seed=0):
    """white heron in flight, body length about 1 (beak to feet), span 1.6, head towards +x, back +z. phase 0..1 of the wing beat. mats: 0 feathers, 1 beak and legs. tb = (along, across the span 0..1, wing)"""
    f = phase*TAU; out = []
    def lathe(C, rad, mat, n=10):
        C = np.asarray(C, float); a = np.arange(n)/n*TAU; t = nrm(np.gradient(C, axis=0)); Y = np.tile([0, 1., 0], (len(C), 1)); Z = np.cross(t, Y); V = (C[:, None]+(np.cos(a)[None, :, None]*Y[:, None]+np.sin(a)[None, :, None]*Z[:, None])*np.asarray(rad)[:, None, None]).reshape(-1, 3); k = np.repeat(np.linspace(0, 1, len(C)), n); return part(V, grid_faces(len(C), n, wrap=True), None, np.stack([k, 0*k, 0*k], 1), mat)
    bob = -.035*math.sin(f); u = np.linspace(0, 1, 22); x = .30-.62*u; out.append(lathe(np.stack([x, 0*u, bob+.02*np.sin(u*pi)], 1), np.interp(u, [0, .1, .3, .6, .85, 1], [.018, .045, .072, .060, .030, .012]), 0, 12))
    s = np.linspace(0, 1, 16); out.append(lathe(np.stack([.27+.13*np.sin(s*pi)*1.0+.05*s, 0*s, bob+.005-.055*np.sin(s*pi)+.075*s], 1), np.interp(s, [0, .5, .85, 1], [.040, .026, .024, .014]), 0, 8)); s = np.linspace(0, 1, 6); out.append(lathe(np.stack([.315+.15*s, 0*s, bob+.080-.012*s], 1), .011*(1-s)+.001, 1, 6))
    for q in (-.014, .014): s = np.linspace(0, 1, 6); out.append(lathe(np.stack([-.30-.30*s, q+0*s, bob-.005+.01*s], 1), .006+0*s, 1, 5))
    nu, nv = 22, 7; a, b = np.meshgrid(np.linspace(0, 1, nu), np.linspace(0, 1, nv), indexing="ij"); th1 = math.radians(12+34*math.sin(f)); th2 = math.radians(6+34*math.sin(f)+26*math.sin(f-1.1)); sp = np.linspace(0, .80, nu); an = th1+(th2-th1)*ss(sp, .25, .55); ds = np.gradient(sp); y = np.cumsum(np.cos(an)*ds); z = np.cumsum(np.sin(an)*ds); y -= y[0]; z -= z[0]
    ch = np.interp(sp, [0, .15, .40, .65, .76, .80], [.24, .27, .25, .19, .11, .03]); le = np.interp(sp, [0, .28, .45, .80], [.10, .17, .16, -.02])
    fing = .018*np.abs(np.sin(a*26))*b*(a > .5)
    for sg in (-1, 1): V = np.stack([le[:, None]-b*ch[:, None]+fing, sg*(.035+y[:, None]+0*b), bob+.045+z[:, None]+.045*np.sin(np.clip(b*1.2, 0, 1)*pi)*(1-a*.6)-.02*b], -1).reshape(-1, 3); F = grid_faces(nu, nv); out.append(part(V, F if sg > 0 else F[:, ::-1], np.stack([a.ravel(), b.ravel()], 1), np.stack([b.ravel(), a.ravel(), np.ones(nu*nv)], 1), 0))
    return out
