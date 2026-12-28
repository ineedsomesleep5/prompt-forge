"""STARRY: stone houses of Provence and the church, as numpy meshes. mesh = (verts, faces (list of tuples), material index per face, uv per corner). Materials: 0 stone, 1 tile, 2 wood, 3 glow (window), 4 earth, 5 slate, 6 trim stone, 7 leaded church glass"""
import numpy as np
class M:
    def __init__(s): s.v, s.f, s.m, s.uv, s.n, s.r = [], [], [], [], 0, []
    def add(s, v, f, m, uv=None, rnd=0.):
        v = np.asarray(v, float); s.v.append(v)
        for i, q in enumerate(f):
            s.f.append(tuple(int(a)+s.n for a in q)); s.m.append(m); s.r.append(rnd)
            if uv is not None: s.uv.append([tuple(uv[a]) for a in q])
            else:
                p = v[list(q)]; n = np.cross(p[1]-p[0], p[2]-p[0]); k = np.argmax(np.abs(n)); ax = [(1, 2), (0, 2), (0, 1)][k]; s.uv.append([(a[ax[0]], a[ax[1]]) for a in p])
        s.n += len(v)
    def box(s, c, d, m, rot=None, rnd=0.):
        c, d = np.array(c, float), np.array(d, float)/2; v = np.array([[x, y, z] for z in (-1, 1) for y in (-1, 1) for x in (-1, 1)])*d
        if rot is not None: v = v@np.asarray(rot).T
        s.add(v+c, [(0, 2, 3, 1), (4, 5, 7, 6), (0, 1, 5, 4), (2, 6, 7, 3), (0, 4, 6, 2), (1, 3, 7, 5)], m, rnd=rnd)
    def arrays(s): return np.concatenate(s.v), s.f, np.array(s.m, np.int32), [c for u in s.uv for c in u], np.array(s.r, np.float32)
def wall(m, o, ux, L, H, holes, th=.42, mat=0, gable=0., r=None, glow=3):
    """wall from o along ux (unit), outside = ux x up. holes = (x, z, w, h, kind); kind: w window with shutters, s small window, d door, a arched church window"""
    ux = np.array(ux, float); n = np.cross(ux, [0, 0, 1.]); P = lambda x, z, y=0.: o+ux*x+np.array([0, 0, 1.])*z+n*y
    xs = sorted({0, L, *[a for h in holes for a in (h[0], h[0]+h[2])], *np.arange(1.6, L-.8, 1.6)}); zs = sorted({-1.2, 0, H, *[a for h in holes for a in (h[1], h[1]+h[3])]})
    for i in range(len(xs)-1):
        for j in range(len(zs)-1):
            cx, cz = (xs[i]+xs[i+1])/2, (zs[j]+zs[j+1])/2
            if any(h[0] < cx < h[0]+h[2] and h[1] < cz < h[1]+h[3] for h in holes): continue
            m.add([P(xs[i], zs[j]), P(xs[i+1], zs[j]), P(xs[i+1], zs[j+1]), P(xs[i], zs[j+1])], [(0, 1, 2, 3)], mat, uv=[(xs[i], zs[j]), (xs[i+1], zs[j]), (xs[i+1], zs[j+1]), (xs[i], zs[j+1])])
    if gable: m.add([P(0, H), P(L, H), P(L/2, H+gable)], [(0, 1, 2)], mat, uv=[(0, H), (L, H), (L/2, H+gable)])
    R = np.stack([ux, n, [0, 0, 1.]], 1)
    for x, z, w, h, k in holes:
        d = -.26; q = [P(x, z), P(x+w, z), P(x+w, z+h), P(x, z+h)]; b = [P(x, z, d), P(x+w, z, d), P(x+w, z+h, d), P(x, z+h, d)]; m.add(q+b, [(0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)], 6)
        if k == "d": m.add([P(x, z, d), P(x+w, z, d), P(x+w, z+h, d), P(x, z+h, d)], [(0, 1, 2, 3)], 2); m.box(P(x+w/2, z+h+.13, .02), (w+.5, .12, .26), 6, R); m.box(P(x+w/2, z+.03, .2), (w+.4, .5, .16), 6, R); continue
        m.add([P(x, z, d+.02), P(x+w, z, d+.02), P(x+w, z+h, d+.02), P(x, z+h, d+.02)], [(0, 1, 2, 3)], 7 if k == "a" else glow, uv=[(0, 0), (1, 0), (1, 1), (0, 1)], rnd=r.random() if r is not None else .5)
        fr = .055
        for a in ((x+w/2, z+fr/2, w, fr), (x+w/2, z+h-fr/2, w, fr)): m.box(P(a[0], a[1], d+.06), (a[2], .06, a[3]), 2, R)
        for a in (x+fr/2, x+w-fr/2, x+w/2): m.box(P(a, z+h/2, d+.06), (fr, .06, h), 2, R)
        for a in ((1, 2) if k != "a" else (1, 2, 3, 4, 5, 6, 7)): m.box(P(x+w/2, z+h*a/(3 if k != "a" else 8), d+.06), (w, .04, .035), 2, R)
        m.box(P(x+w/2, z-.06, .06), (w+.3, .28, .12), 6, R); m.box(P(x+w/2, z+h+.1, .015), (w+.34, .1, .22), 6, R)
        if k == "w":
            for sd in (-1, 1):
                op = r.uniform(.05, .35) if r is not None else .1; cx = x-w/4-.03 if sd < 0 else x+w+w/4+.03; c_, s_ = np.cos(op), np.sin(op)*sd; R2 = R@np.array([[c_, -s_, 0], [s_, c_, 0], [0, 0, 1]]); c = P(cx, z+h/2, .05+np.sin(op)*w/4)
                for e in (-1, 1): m.box(c+R2@np.array([e*(w/4-.03), 0, 0]), (.06, .045, h), 2, R2); m.box(c+R2@np.array([0, 0, e*(h/2-.03)]), (w/2, .045, .06), 2, R2)
                for q_ in np.linspace(-h/2+.09, h/2-.09, max(5, int(h/.075))): m.box(c+R2@np.array([0, 0, q_]), (w/2-.1, .012, .062), 2, R2@np.array([[1, 0, 0], [0, .82, -.57], [0, .57, .82]]))
def tiles(m, a, b, c, d, r, tw=.235, tl=.40, mat=1, lod=0):
    """barrel tiles on the roof plane a-b (eave, left to right seen from outside), d-c (ridge above a, b)"""
    a, b, c, d = (np.array(x, float) for x in (a, b, c, d)); U = b-a; L = np.linalg.norm(U); U /= L; Sl = d-a; H = np.linalg.norm(Sl); Sl /= H; N = np.cross(U, Sl); nx, ny = max(2, int(round(L/tw))), max(2, int(round(H/tl))); tw, tl = L/nx, H/ny; ns = 6 if lod == 0 else 4
    th = np.linspace(np.pi, 0, ns)
    if lod == 2: m.add([a+N*.06, b+N*.06, c+N*.06, d+N*.06], [(0, 1, 2, 3)], mat, rnd=.4); return
    for j in range(ny):
        for i in range(nx):
            for k in ((0, 1) if lod == 0 else (0,)):                          # 0 cover tile, 1 channel tile
                if r.random() < .006: continue
                x0 = (i+.5+(0 if k == 0 else .5))*tw; R0 = tw*(.40 if k == 0 else .36); yaw = r.normal(0, .022); lift = r.normal(0, .008); y0 = j*tl-.05+r.normal(0, .012); v = []; ln = tl*1.18
                for e, (t, s_) in enumerate(((0, 1.08), (1, .88))):
                    for q in th: px = np.cos(q)*R0*s_; pz = (np.sin(q)*R0*s_*(1 if k == 0 else -.6))+(.055 if k == 0 else .06)+(.045 if e == 0 else 0)+lift; y = y0+t*ln; v.append(a+U*(x0+px+yaw*(t-.5)*ln)+Sl*y+N*pz)
                f = [(q, q+1, ns+q+1, ns+q) for q in range(ns-1)]; rr = r.random(); m.add(v, f, mat, uv=[(q/ns+i, t+j) for t in (0, 1) for q in range(ns)], rnd=rr)
                if lod == 0 and k == 0: w = [p-N*.022 for p in v[:ns]]; m.add(v[:ns]+w, [(q+1, q, ns+q, ns+q+1) for q in range(ns-1)], mat, rnd=rr)
    m.add([a-N*.02, b-N*.02, c-N*.02, d-N*.02], [(0, 1, 2, 3)], 2)
def clod(m, w, d, r, depth=4.4):
    """torn earth under a house: a lumpy cone in strata, with stones stuck in it, broken paving at the rim and roots that hang out"""
    n, k = 64, 20; v = []; ph = r.uniform(0, 6.28, 14); fr = r.integers(2, 13, 14); S = {}
    def P(a, t, out=0.):
        c, s = np.cos(a), np.sin(a); sq = min(1/max(abs(c)/(w/2+.9), abs(s)/(d/2+.9)), max(w, d)*.62); nz = sum(np.sin(fr[q]*a+ph[q]+t*6*(q % 4-1.3))/(q+2.2) for q in range(14)); R = sq*(1-t**1.5*.90)*(1+.15*nz*(.3+t))+out+.16*np.sin(t*26+nz*3)*(t > .05); return np.array([R*c, R*s, -.12-depth*(t**.85)*(1+.20*nz)])
    for j in range(k):
        for i in range(n): v.append(P(2*np.pi*i/n, j/(k-1))+r.normal(0, .05, 3)*(j > 0))
    f = [(j*n+i, (j+1)*n+i, (j+1)*n+(i+1) % n, j*n+(i+1) % n) for j in range(k-1) for i in range(n)]; m.add(v, f+[tuple(range((k-1)*n, k*n))[::-1]], 4); m.add(v[:n], [tuple(range(n))], 4)
    for _ in range(46):                                                        # stones
        a, t = r.uniform(0, 6.283), r.uniform(.02, .9); c = P(a, t, r.uniform(-.1, .12)); q = r.normal(0, 1, (3, 3)); q = np.linalg.qr(q)[0]; e = np.array([.5, .36, .28])*r.uniform(.4, 1.5); box = np.array([[x, y, z] for z in (-1, 1) for y in (-1, 1) for x in (-1, 1)], float)*r.uniform(.72, 1., (8, 3)); m.add((box*e)@q.T+c, [(0, 2, 3, 1), (4, 5, 7, 6), (0, 1, 5, 4), (2, 6, 7, 3), (0, 4, 6, 2), (1, 3, 7, 5)], (r.random(), 4)[1])
    for _ in range(38):                                                        # roots
        a, t = r.uniform(0, 6.283), r.uniform(.05, .97); p = P(a, t, -.15); o = np.array([np.cos(a), np.sin(a), 0]); dr = o*r.uniform(.2, .9)+[0, 0, -r.uniform(.4, 1.1)]; R0 = r.uniform(.025, .085); ln = r.uniform(.12, .34); K = 9; pts = [p]
        for _k in range(K-1): dr = dr/np.linalg.norm(dr)+r.normal(0, .30, 3)+[0, 0, -.10]; dr /= np.linalg.norm(dr); pts.append(pts[-1]+dr*ln)
        V = []
        for q, c in enumerate(pts):
            R_ = R0*(1-q/(K-1))**.8+.004
            for i in range(4): an = i*np.pi/2; V.append(c+np.array([np.cos(an)*R_, np.sin(an)*R_, 0])+np.array([0, 0, 1.])*np.sin(an*2)*0)
        m.add(V, [(q*4+i, q*4+(i+1) % 4, (q+1)*4+(i+1) % 4, (q+1)*4+i) for q in range(K-1) for i in range(4)], 4)
def house(w, d, h, seed, lod=0, pitch=.62):
    """gable house, origin = middle of the floor, ridge along y. w x d x h (eave)"""
    r = np.random.default_rng(seed); m = M(); g = w/2*pitch; two = h > 5.0; z2 = h*.55
    def holes(L, front):
        o = []; n = max(1, int(L//3.1));
        for i in range(n):
            x = L*(i+.5)/n-.5
            if front and i == n//2: o.append((x, 0, 1.05, 2.15, "d"))
            elif r.random() < .85: o.append((x, .95, 1.0, 1.25, "w" if r.random() < .8 else "s"))
            if two and r.random() < .88: o.append((x+.05, z2+.55, .9, 1.1, "w"))
        return o
    c = [np.array(p, float) for p in ((-w/2, -d/2, 0), (w/2, -d/2, 0), (w/2, d/2, 0), (-w/2, d/2, 0))]
    gh = holes(w, True);
    if g > 1.6: gh = gh+[(w/2-.35, h+g*.12, .7, .8, "s")] if False else gh
    wall(m, c[0], (1, 0, 0), w, h, gh, gable=g, r=r); wall(m, c[1], (0, 1, 0), d, h, holes(d, False), r=r); wall(m, c[2], (-1, 0, 0), w, h, holes(w, False), gable=g, r=r); wall(m, c[3], (0, -1, 0), d, h, holes(d, False), r=r)
    ov, oe = .38, .30; k = pitch; e = w/2+ov; zr = h+g+.10; ze = zr-e*k; y0, y1 = -d/2-oe, d/2+oe
    tiles(m, (e, y0, ze), (e, y1, ze), (0, y1, zr), (0, y0, zr), r, lod=lod); tiles(m, (-e, y1, ze), (-e, y0, ze), (0, y0, zr), (0, y1, zr), r, lod=lod)
    n = int((y1-y0)/.42); th = np.linspace(np.pi, 0, 7)
    for i in range(n): y = y0+(y1-y0)*i/n; q = (y1-y0)/n*1.12; m.add([(np.cos(a)*.17*s, y+t*q, zr+.02+np.sin(a)*.15*s+(.02 if t == 0 else 0)) for t, s in ((0, 1.08), (1, .92)) for a in th], [(a, a+1, 7+a+1, 7+a) for a in range(6)], 1, rnd=r.random())
    for y in np.arange(y0+.2, y1, .62):                                      # rafters under the eaves
        for s in (-1, 1): m.box((s*(w/2+ov*.45), y, ze+ov*k*.55-.10), (ov*1.3, .10, .12), 2, np.array([[np.cos(.55), 0, s*np.sin(.55)], [0, 1, 0], [-s*np.sin(.55), 0, np.cos(.55)]]))
    cy, cx = r.uniform(-d*.32, d*.32), r.choice([-1, 1])*w*.2; ct = zr+.75; m.box((cx, cy, (ct+h)/2), (.75, .62, ct-h), 0); m.box((cx, cy, ct+.05), (.92, .80, .12), 6)
    for s in (-.18, .18): m.box((cx+s, cy, ct+.24), (.26, .30, .3), 1, rnd=.5)
    m.box((cx, cy, ct+.42), (.95, .78, .07), 6); clod(m, w, d, r); return m, (cx, cy, ct+.5)
def church(lod=0):
    """origin = middle of the tower's foot, nave towards -x, 42 m to the tip of the spire"""
    r = np.random.default_rng(77); m = M(); A = lambda L, n, z, h, w=.95: [(L*(i+.5)/n-w/2, z, w, h, "a") for i in range(n)]
    def block(cx, cy, w, d, h, hs, gab=None, pitch=1.15, slate=5):
        """ridge along x if gab == 'x'"""
        c = [np.array((cx+a*w/2, cy+b*d/2, 0)) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; gx = d/2*pitch if gab == "x" else 0; gy = w/2*pitch if gab == "y" else 0
        wall(m, c[0], (1, 0, 0), w, h, hs[0], gable=gy, r=r); wall(m, c[1], (0, 1, 0), d, h, hs[1], gable=gx, r=r); wall(m, c[2], (-1, 0, 0), w, h, hs[2], gable=gy, r=r); wall(m, c[3], (0, -1, 0), d, h, hs[3], gable=gx, r=r)
        if gab == "x":
            e = d/2+.4; zr = h+gx+.1; ze = zr-e*pitch
            tiles(m, (cx-w/2-.3, cy-e, ze), (cx+w/2+.3, cy-e, ze), (cx+w/2+.3, cy, zr), (cx-w/2-.3, cy, zr), r, tw=.30, tl=.36, mat=slate, lod=max(1, lod)); tiles(m, (cx+w/2+.3, cy+e, ze), (cx-w/2-.3, cy+e, ze), (cx-w/2-.3, cy, zr), (cx+w/2+.3, cy, zr), r, tw=.30, tl=.36, mat=slate, lod=max(1, lod))
        if gab == "y":
            e = w/2+.4; zr = h+gy+.1; ze = zr-e*pitch
            tiles(m, (cx+e, cy-d/2-.3, ze), (cx+e, cy+d/2+.3, ze), (cx, cy+d/2+.3, zr), (cx, cy-d/2-.3, zr), r, tw=.30, tl=.36, mat=slate, lod=max(1, lod)); tiles(m, (cx-e, cy+d/2+.3, ze), (cx-e, cy-d/2-.3, ze), (cx, cy-d/2-.3, zr), (cx, cy+d/2+.3, zr), r, tw=.30, tl=.36, mat=slate, lod=max(1, lod))
    block(-10.5, 0, 15, 8.4, 7.2, (A(15, 4, 2.4, 3.6), [], A(15, 4, 2.4, 3.6), A(8.4, 1, 3, 3.8, 1.5)), "x"); block(-8.5, 0, 6.4, 15, 6.6, (A(6.4, 1, 2.6, 3.8, 1.4), A(15, 3, 2.2, 2.8), A(6.4, 1, 2.6, 3.8, 1.4), []), "y")
    for x in (-17, -13.2, -4.6):
        for s in (-1, 1): m.box((x, s*4.6, 2.6), (.7, 1.0, 5.2), 0); m.box((x, s*4.45, 5.4), (.76, .7, .5), 6)
    T, H = 5.4, 16.; block(0, 0, T, T, H, [[(T/2-.6, 11.4, 1.2, 3., "a")]+([(T/2-.7, 0, 1.4, 2.6, "d")] if q == 0 else [(T/2-.4, 5.2, .8, 1.6, "a")]) for q in range(4)])
    for z in (4.4, 10.4, 15.8): m.box((0, 0, z), (T+.36, T+.36, .26), 6)
    for a in (-1, 1):
        for b in (-1, 1): m.box((a*(T/2-.1), b*(T/2-.1), H/2), (.7, .7, H), 6); m.add([(a*(T/2-.1)+q*.42, b*(T/2-.1)+w*.42, H+.1) for q, w in ((-1, -1), (1, -1), (1, 1), (-1, 1))]+[(a*(T/2-.1), b*(T/2-.1), H+3.)], [(0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4)], 5)
    n = 8; z0, z1 = H+.1, 41.; K = 46                                              # the spire: eight sides in courses of slate
    for j in range(K):
        a, b = j/K, (j+1)/K; ra, rb = (T/2+.25)*(1-a)**1.06+.05, (T/2+.25)*(1-b)**1.06+.05; za, zb = z0+(z1-z0)*a, z0+(z1-z0)*b+.06
        for i in range(n):
            t0, t1 = 2*np.pi*(i-.5)/n+np.pi/8*0, 2*np.pi*(i+.5)/n; w = max(1, int((1-a)*7))
            for q in range(w):
                u0, u1 = t0+(t1-t0)*q/w, t0+(t1-t0)*(q+1)/w; P = lambda t, R, z: ((lambda k: (np.cos(t0)*(1-k)+np.cos(t1)*k)*R)((t-t0)/(t1-t0)), (lambda k: (np.sin(t0)*(1-k)+np.sin(t1)*k)*R)((t-t0)/(t1-t0)), z); o = r.uniform(0, .03); m.add([P(u0, ra+.05+o, za), P(u1, ra+.05+o, za), P(u1, rb, zb), P(u0, rb, zb)], [(0, 1, 2, 3)], 5, rnd=r.random())
    m.box((0, 0, 41.6), (.09, .09, 1.9), 2); m.box((0, 0, 41.9), (.75, .07, .07), 2); m.box((0, 0, 41.), (.26, .26, .26), 2); clod(m, 9, 9, r, 7.); return m
if __name__ == "__main__":
    import time
    t = time.time(); m, c = house(8, 11, 5.4, 1); print("house", len(m.f), "faces %.1fs" % (time.time()-t)); t = time.time(); c = church(); print("church", len(c.f), "faces %.1fs" % (time.time()-t))
