"""Hokusai's claws as free hooks of water at the front edge of the crest.  Pure numpy (no Blender).  build() -> verts in wall coordinates (x, depth, z), quads, foam, thin"""
import numpy as np, os
HERE = os.path.dirname(os.path.abspath(__file__)); FL = .045; R0 = (-4.6, 4.2); WO, WH, WB = 14.0, 9.488, 2.4
nrm = lambda v: v/np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-9)
def to_world(w): s = 1+FL*w[:, 1]; return np.stack([R0[0]+(w[:, 0]-R0[0])*s, -w[:, 1], R0[1]+(w[:, 2]-R0[1])*s], 1)
def to_wall(p): s = 1+FL*(-p[:, 1]); return np.stack([R0[0]+(p[:, 0]-R0[0])/s, -p[:, 1], R0[1]+(p[:, 2]-R0[1])/s], 1)
def tube(P, T, N, rad, k, seed, u, flat=0.):
    """tube along the points P with ridges like twisted strands of water"""
    B = nrm(np.cross(T, N)); a = np.linspace(0, 2*np.pi, k+1)[None]; uu = u[:, None]; h = np.random.default_rng(seed); p1, p2, tw = h.uniform(0, 6.3), h.uniform(0, 6.3), h.uniform(-2.5, 2.5)
    rid = np.sin(3*a+tw*uu+p1)*.5+.5; rid2 = np.sin(7*a-tw*1.7*uu+p2)*.5+.5; lump = np.sin(uu*21+p2+2*np.sin(a+p1))*.5+.5
    r = rad[:, None]*(.80+.26*rid**1.5+.08*rid2+.09*lump*(1-uu)); fl = flat*(1-uu)**1.1; wob = 1+.35*fl*np.sin(uu*13+p1)*np.sign(np.sin(a)); wN = 1.12-.62*fl; wB = (.86+1.5*fl)*wob; V = P[:, None]+r[..., None]*((np.cos(a)*wN)[..., None]*N[:, None]+(np.sin(a)*wB)[..., None]*B[:, None])+(fl*rad[:, None]*1.2*np.abs(np.sin(a))**2)[..., None]*N[:, None]          # big ones start as a curved torn sheet and end as a hook
    foam = np.clip(.34+.75*uu**.65+.75*rid**2.2*(.25+.75*uu)+.20*rid2*lump-.25*(1-rid)*(1-uu), 0, 1); thin = .25+.75*uu+.2*(1-rid); return V.reshape(-1, 3), foam.ravel(), thin.ravel()
def grid(n, k, o): i = np.arange(n-1)[:, None]*(k+1)+np.arange(k)[None]+o; return np.stack([i, i+1, i+k+2, i+k+1], -1).reshape(-1, 4)
class Bag:
    def __init__(s): s.v, s.f, s.w, s.t, s.n = [], [], [], [], 0; s.tips = []; s.roots = []; s.u = []; s.c = []; s.l = []
    def claw(s, p, d, c, L, r0, curl, r, depth=0, sd=0, small=False):
        """hook: starts at p along d, curls towards c"""
        if depth == 0: s.roots.append((*p, L))
        n = max(12, int(12+26*min(1, L/1.8))) if depth == 0 else max(9, int(9+16*min(1, L))); k = 14 if depth == 0 else 10; u = np.linspace(0, 1, n); c = nrm(c-d*np.dot(c, d)); side = np.cross(d, c); th = curl*(.18*u+.82*u**1.9); T = np.cos(th)[:, None]*d+np.sin(th)[:, None]*c+side*(.22*np.sin(u*3+sd)*r.uniform(-1, 1))[:, None]; T = nrm(T); P = p+np.concatenate([np.zeros((1, 3)), np.cumsum((T[1:]+T[:-1])/2*(L/(n-1)), 0)]); N = nrm(-np.sin(th)[:, None]*d+np.cos(th)[:, None]*c); N = nrm(N-T*(N*T).sum(1, keepdims=True))
        if small: k = 8 if depth == 0 else 6; n = min(n, 14); u = np.linspace(0, 1, n); th = curl*(.18*u+.82*u**1.9); T = nrm(np.cos(th)[:, None]*d+np.sin(th)[:, None]*c); P = p+np.concatenate([np.zeros((1, 3)), np.cumsum((T[1:]+T[:-1])/2*(L/(n-1)), 0)]); N = nrm(-np.sin(th)[:, None]*d+np.cos(th)[:, None]*c)
        rad = r0*np.clip(1-u, .004, 1)**1.22; rad = rad*(1+.45*np.exp(-u/.10)); s.u.append(np.repeat(u, (k if L < 1. else k+8)+1)); v, fo, th_ = tube(P, T, N, rad, k if L < 1. else k+8, sd*7+depth, u, 0. if small else float(np.clip((L-.55)/1., 0, 1))*(.6+.4*((sd*.618) % 1))); s.f.append(grid(n, k if L < 1. else k+8, s.n)); s.c.append(np.repeat(P, (k if L < 1. else k+8)+1, 0)); s.l.append(np.full(len(v), L)); s.v.append(v); s.w.append(fo); s.t.append(th_); s.n += len(v); (None if small else s.tips.append((P[-1], T[-1], r0)))
        if small and depth == 0:
            for j in range(int(r.integers(1, 3))): i = int(r.uniform(.25, .7)*(n-1)); s.claw(P[i], nrm(T[i]*.5-N[i]*.9+side*r.normal(0, .5)), N[i], L*r.uniform(.4, .6), rad[i]*.7, curl, r, 1, sd*3+j, True)
        if small: return
        if depth < 2 and L > (.55 if depth == 0 else .75):
            for j in range(int(r.integers(2, 5)) if depth == 0 else 1):
                q = r.uniform(.16, .80); i = int(q*(n-1)); dd = nrm(T[i]*r.uniform(.25, .9)-N[i]*r.uniform(.5, 1.)+side*r.normal(0, .45)); s.claw(P[i]-T[i]*r0*.2, dd, N[i]*.9+T[i]*.35, L*r.uniform(.28, .55)*(1.15-.5*q), rad[i]*r.uniform(.50, .74), curl*r.uniform(.8, 1.25), r, depth+1, sd*5+j+1)
def seeds(M, step=3, low=False):
    sea, fr, dist, cl = [M[k][::step, ::step] for k in ("sea", "front", "dist", "claw")]; H, W = sea.shape; fo = M["foam"][::step, ::step]; ys, xs = np.nonzero(sea & (fr > 6.2) & ((dist < 16) | ((cl > .35) & (fr > 8.2)))) if not low else np.nonzero(sea & (fr > 1.1) & (cl > .55) & (fo > .45) & (dist > 3) & ((fr < 7.) | (dist > 30))); w0 = np.stack([-WO/2+(xs+.5)*WO/W, fr[ys, xs], WB+WH-(ys+.5)*WH/H], 1); P = to_world(w0); gy, gx = np.gradient(dist); o2 = np.stack([-gx[ys, xs], np.zeros(len(xs)), gy[ys, xs]], 1); o2 = nrm(o2); from_edge = np.clip(1-dist[ys, xs]/30., 0, 1); f_ = fr; sy, sx = np.gradient(f_, WO/W); n3 = nrm(np.stack([-sx[ys, xs].clip(-2, 2), -np.ones(len(xs)), sy[ys, xs].clip(-2, 2)], 1)); return P, o2, n3, from_edge, w0[:, 1]
def build(seed=4, dmin=.42, M=None, small=.36):
    M = M if M is not None else np.load(HERE+"/sim/work/maps.npz"); r = np.random.default_rng(seed); P, o2, n3, e, D = seeds(M); order = np.argsort(-(D+4*e+r.random(len(D))*2.5)); keep = []; K = np.zeros((0, 3))
    for i in order:
        need = dmin*(1.05 if e[i] > .4 else 2.45)*(.8+.5*r.random())
        if len(K) and np.min(((K-P[i])**2).sum(1)) < need*need: continue
        keep.append(i); K = np.r_[K, P[i][None]]
    b = Bag(); dn = np.array([-.30, .22, -1.])
    for q, i in enumerate(keep):
        k = np.clip((D[i]-6.)/7., 0, 1); d = nrm(o2[i]*e[i]*1.0+n3[i]*(.55+.5*(1-e[i]))+np.array([.12, -.55, .10])+r.normal(0, .20, 3)); up = max(0., d[2]); big = r.random() < .30 and k > .35; L = (1.7+1.5*r.random()*k if big else .35+.95*k*r.random()**1.3+.2*r.random())*(1. if e[i] > .4 else .8); L = min(L, 1.75) if d[2] > .5 else L; b.claw(P[i]-d*.16, d, dn+r.normal(0, .28, 3), L, (.045+.068*L*r.uniform(.75, 1.2)), r.uniform(2.3, 4.3), r, 0, q+1)
    # the small hooks on the rest of the foam
    P, o2, n3, e, D = seeds(M, 3, True); order = np.argsort(r.random(len(D))-.5*e); K = np.zeros((0, 3)); keep2 = []
    for i in order:
        need = small*(.75+1.5*r.random()**2)*(.8 if e[i] > .5 else 1.35)
        if len(K) and np.min(((K-P[i])**2).sum(1)) < need*need: continue
        keep2.append(i); K = np.r_[K, P[i][None]]
        if len(keep2) >= 1150: break
    for q, i in enumerate(keep2): d = nrm(o2[i]*e[i]*.8+n3[i]*(.25+.55*r.random())+np.array([.30, -.12, .95])+r.normal(0, .22, 3)); L = (.12+1.05*r.random()**2.4)*(1.25 if e[i] > .5 else 1.); b.claw(P[i]-d*.05, d, np.array([.75, -.25, -.75])+r.normal(0, .45, 3), L, .016+.050*L, r.uniform(.7, 3.4), r, 0, 5000+q, True)      # drawn out along the flow, no two alike
    # hooks that hang over the lower edge, where the water pours out of the frame
    D0 = M["front"][-1]; D0 = np.convolve(np.pad(D0, 40, "edge"), np.ones(81)/81, "valid")
    for q in range(170):
        x = r.uniform(-6.75, 6.75); dd = np.interp((x+7)/14*len(D0), np.arange(len(D0)), D0); p = to_world(np.array([[x, dd-.05, WB+r.uniform(.04, .75)]]))[0]; d = nrm(np.array([r.normal(0, .4), -1., r.uniform(-.25, .45)])); L = .30+.95*r.random()**1.8; b.claw(p-d*.12, d, np.array([r.normal(0, .3), .15, -1.]), L, .040+.070*L, r.uniform(1.4, 3.2), r, 0, 9000+q)
    global ROOTS, TIPU; TIPU = np.concatenate(b.u).astype(np.float32); q_ = np.array(b.roots); ROOTS = np.c_[to_wall(q_[:, :3]), q_[:, 3]]            # where the hooks stand: white foam round their feet (hall_water.wave_mesh)
    keep = keep+keep2; v = np.concatenate(b.v); global SOLID; SOLID = (v, np.concatenate(b.c), np.concatenate(b.l), np.concatenate(b.f), np.concatenate(b.w), TIPU); return to_wall(v).astype(np.float32), np.concatenate(b.f), np.concatenate(b.w).astype(np.float32), np.concatenate(b.t).astype(np.float32), b.tips, len(keep)
def points(n, seed=9):
    """the hooks as white water: n drops inside the hooks, dense in the core, thin at the skin, in strands; the last part of every hook is only flying drops.  -> wall coordinates, radius, own speed (call build() first)"""
    r = np.random.default_rng(seed); V, C, L, F, fo, U = SOLID; q = V[F]; A = np.linalg.norm(np.cross(q[:, 2]-q[:, 0], q[:, 1]-q[:, 3]), axis=1)/2; uf = U[F].mean(1); w = A*(.12+fo[F].mean(1)**2.2)*(np.clip((uf-.62)/.16, 0, 1)+.10); c = np.cumsum(w); k = np.minimum(np.searchsorted(c, r.random(n)*c[-1]), len(F)-1); f = F[k]
    a, b = r.random(n)[:, None], r.random(n)[:, None]; bl = lambda X: (X[f[:, 0]]*(1-a)+X[f[:, 1]]*a)*(1-b)+(X[f[:, 3]]*(1-a)+X[f[:, 2]]*a)*b
    v, m = bl(V), bl(C); u = bl(U[:, None])[:, 0]; l = L[f[:, 0]]; e = np.clip((u-.74)/.26, 0, 1); rho = np.where(u < .70, 1.+.16*r.random(n)**2, np.minimum(1.02, r.random(n)**.42)); g = r.random(n)**2.; p = m+(v-m)*rho[:, None]+r.normal(0, 1, (n, 3))*(.0015+.10*l*e**2*r.random(n)**1.8)[:, None]+np.array([.12, -.10, -1.])*(l*.60*e**2*g)[:, None]
    rad = np.where(rho > .80, .0065+.0125*r.random(n)**2., .0035+.0085*r.random(n)**2.)*(.62+.38*np.clip(l/.8, 0, 1))*(1-.35*e)*np.where(u < .70, .45, 1.); return to_wall(p).astype(np.float32), rad, r.normal(0, 1, (n, 3))*(.008+.50*e*g+.07*r.random(n)**9)[:, None]
if __name__ == "__main__":
    import time; t = time.time(); from PIL import Image
    w, f, fo, th, tips, n = build(); P = to_world(w); print("claws", n, "verts", len(w), "quads", len(f), "%.1fs" % (time.time()-t)); T = np.array([q[0] for q in tips]); print("nearest tip", T[np.argmin(T[:, 1])], "x", T[:, 0].min(), T[:, 0].max(), "z", T[:, 2].min(), T[:, 2].max())
    m = np.load(HERE+"/sim/work/maps.npz"); sea, foam, fr = m["sea"], m["foam"], m["front"]; H, W = sea.shape; ys, xs = np.nonzero(sea); A = to_world(np.stack([-WO/2+(xs+.5)*WO/W, fr[ys, xs], WB+WH-(ys+.5)*WH/H], 1)); gy, gx = np.gradient(fr, WO/W); An = nrm(np.stack([-gx, -np.ones_like(gx), gy], -1))[ys, xs]; Fo = foam[ys, xs]
    q = P[f]; Cn = nrm(np.cross(q[:, 2]-q[:, 0], q[:, 1]-q[:, 3])); U = [q.mean(1)]+[q[:, a]*.6+q[:, (a+1) % 4]*.4 for a in range(4)]; C = np.concatenate(U); Cn = np.tile(Cn, (5, 1)); Cf = np.tile(fo[f].mean(1), 5); print("claw z", P[:, 2].min(), P[:, 2].max(), "y", P[:, 1].min())
    im = []
    for cam in ((.5, -28.4, 2.35, 9.7), (.3, -25.6, 1.9, 13.)):
        w_, h_ = 720, 900; I = np.zeros((h_, w_, 3))+np.array([.10, .012, .012]); pi = np.radians(cam[3])
        for Q, N_, F_ in ((A, An, Fo), (C, Cn, Cf)):
            v = Q-np.array(cam[:3]); d = v[:, 1]*np.cos(pi)+v[:, 2]*np.sin(pi); u = v[:, 2]*np.cos(pi)-v[:, 1]*np.sin(pi); sx = (w_/2+v[:, 0]/d*w_/1.2).astype(int); sy = (h_/2-u/d*w_/1.2).astype(int); s = np.clip(N_ @ nrm(np.array([.45, -.55, .65])), 0, 1)*.8+np.clip(N_ @ nrm(np.array([-.3, .2, -.9])), 0, 1)*.25+.06; c = (np.array([.015, .06, .14])*(1-F_[:, None])+np.array([.9, .95, 1.])*F_[:, None])*s[:, None]; ok = (d > .3) & (sx >= 0) & (sx < w_-1) & (sy >= 0) & (sy < h_-1); o = np.argsort(-d[ok]); X, Y, Cc, D_ = sx[ok][o], sy[ok][o], c[ok][o], d[ok][o]
            if Q is A: zb = np.full((h_, w_), 1e9)
            for ax in (0, 1):
                for ay in (0, 1): k = D_ < zb[Y+ay, X+ax]; I[Y[k]+ay, X[k]+ax] = Cc[k]
            if Q is A:
                for ax in (0, 1):
                    for ay in (0, 1): zb[Y+ay, X+ax] = D_
        im.append(np.sqrt(np.clip(I, 0, 1)))
    Image.fromarray((np.concatenate(im, 1)*255).astype(np.uint8)).save(HERE+"/sim/work/claws.png")
