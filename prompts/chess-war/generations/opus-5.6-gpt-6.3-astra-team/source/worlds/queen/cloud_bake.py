"""densities for shared/cloudkit.py (system python, numba). python cloud_bake.py tower_a tower_b bank sea  -> shared/tex/clouds/<name>.npy (uint8 density, x y z)
Cumulus = spheres on spheres on spheres (each generation sits on the upper side of its parent), joined softly, then eaten away by billow noise; flat, frayed base."""
import os, sys, math, time
os.environ.setdefault("NUMBA_NUM_THREADS", "6")
import numpy as np, numba as nb
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from qn_num import gn, fbm, TAU
OUT = r"{{FOLDER}}\shared\tex\clouds"; T0 = time.time()
def log(*a): print("%.1fs" % (time.time()-T0), *a, flush=True)
def children(P, R, g, n, k, up, spread=.92):
    """n children on every sphere, radius k times the parent, preferably on the upper and outer side"""
    m = len(P); u = g.normal(size=(m*n, 3)); u /= np.linalg.norm(u, axis=1)[:, None]; u[:, 2] = u[:, 2]*.8+up; u /= np.linalg.norm(u, axis=1)[:, None]; p = np.repeat(P, n, 0); r = np.repeat(R, n); return p+u*(r*spread)[:, None], r*k*np.clip(g.lognormal(-.08, .42, m*n), .35, 1.9)
@nb.njit(cache=True, fastmath=True)
def splat(F, P, R, k, wrap):
    """log-sum-exp union of spheres: F accumulates exp(k (r - d)), distances in voxels"""
    nx, ny, nz = F.shape
    for q in range(len(R)):
        x, y, z = P[q]; r = R[q]; e = r+5/k
        for i in range(int(x-e), int(x+e)+2):
            ii = i % nx if wrap else i
            if ii < 0 or ii >= nx: continue
            for j in range(int(y-e), int(y+e)+2):
                jj = j % ny if wrap else j
                if jj < 0 or jj >= ny: continue
                a = (i-x)**2+(j-y)**2
                if a > e*e: continue
                for l in range(max(0, int(z-e)), min(nz, int(z+e)+2)):
                    d = r-math.sqrt(a+(l-z)**2)
                    if d > -5/k: F[ii, jj, l] += math.exp(k*min(d, 30.))
@nb.njit(cache=True, fastmath=True)
def pn(x, y, z, s, px, py):
    """gradient noise, periodic in x, y when px > 0 (period in lattice cells)"""
    if px <= 0: return gn(x, y, z, s)
    # blend of four shifted copies = seamless tile
    u = (x % px)/px; v = (y % py)/py; x0, y0 = u*px, v*py; wu = u*u*(3-2*u); wv = v*v*(3-2*v)
    n = gn(x0, y0, z, s)*(1-wu)*(1-wv)+gn(x0-px, y0, z, s)*wu*(1-wv)+gn(x0, y0-py, z, s)*(1-wu)*wv+gn(x0-px, y0-py, z, s)*wu*wv
    return n/math.sqrt(((1-wu)**2+wu**2)*((1-wv)**2+wv**2))
@nb.njit(cache=True, fastmath=True, parallel=True)
def erode(F, k, O, base, wrap, amp, soft, seed, foot=9.):
    nx, ny, nz = F.shape
    for i in nb.prange(nx):
        for j in range(ny):
            for l in range(nz):
                a = F[i, j, l]
                if a <= 0: continue
                f = math.log(a+1e-9)/k                                                 # voxels inside the surface
                if f < -9: continue
                px = float(nx) if wrap else 0.
                if f < 30:
                    e = 0.; lo = pn(i/85. if not wrap else i/(nx/8.), j/85. if not wrap else j/(nx/8.), l/85., seed+60, 8. if wrap else 0., 8. if wrap else 0.); A = amp*max(.34, min(1.5, .70+1.5*lo))
                    for o in range(4):
                        L = (30., 15., 7.5, 3.8)[o]
                        if wrap: L = nx/round(nx/L)
                        n = pn(i/L, j/L, l/L, seed+o*5, px/L, px/L); e -= A*(min(1.1, abs(n)*2.6)-.60)*L*.40; A *= .86
                    f -= e
                w = pn(i/70. if not wrap else i/(nx/6.), j/70. if not wrap else j/(nx/6.), l/70., seed+40, 6. if wrap else 0., 6. if wrap else 0.); s = 1.3+soft*max(0., w+.12)**1.3*14; h = (l-base)/foot+w*(.9 if foot > 20 else .3)
                b = max(0., min(1., h)); b = b*b*(3-2*b); s += (1-b)*10; d = max(0., min(1., f/s)); O[i, j, l] = d*d*(3-2*d)*b
def tower(name, seed, n=(336, 336, 432), lean=.10, top=1., flat=False):
    g = np.random.default_rng(seed); N = np.array(n, float); c = N[:2]/2; H = n[2]
    if not flat:                                                                   # trunk: broad shoulders, one to three heads
        m = 26; t = np.sort(g.random(m))**.9; ang = g.uniform(0, TAU, m); rad = (.24*(1-t)**.7+.035)*n[0]*np.sqrt(g.random(m)); P = np.stack([c[0]+np.cos(ang)*rad+lean*t*n[0], c[1]+np.sin(ang)*rad, (.09+.66*t*top)*H], 1); R = (.155-.075*t)*n[0]*g.uniform(.8, 1.2, m)
    else:
        m = 34; a = g.uniform(0, TAU, m); r = np.sqrt(g.random(m))*.33*n[0]; q = 1-(r/(.33*n[0]))**2; P = np.stack([c[0]+np.cos(a)*r, c[1]+np.sin(a)*r*.8, (.14+.22*q*g.random(m))*H], 1); R = (.050+.050*q)*n[0]*g.uniform(.8, 1.25, m)
    L = [(P, R)]
    for k, q, up in ((7, .52, .45), (6, .48, .35), (5, .46, .25)): P, R = children(P, R, g, k, q, up); L.append((P, R))
    P = np.concatenate([a for a, b in L]); R = np.concatenate([b for a, b in L]); F = np.zeros(n, np.float32); splat(F, P, R, .75, False); log(name, len(R), "spheres")
    O = np.zeros(n, np.float32); erode(F, .75, O, .05*H, False, 1., .55, seed, .055*H if flat else .24*H)
    # wind: torn veils that trail off on one side (+x)
    q = np.nonzero(P[:, 0]-c[0]-lean*n[0]*P[:, 2]/H > .10*n[0])[0]; q = g.choice(q, 34 if not flat else 20); W, WR = [], []
    for i in q:
        r0 = g.uniform(.022, .050)*n[0]; st = g.uniform(.30, .5)*r0; dy, dz = g.normal(0, .35), g.normal(-.05, .28)
        for t in range(int(g.integers(6, 13))): W.append(P[i]+np.array([st*t*1.5, dy*st*t, dz*st*t])); WR.append(r0*(1-t/15)*g.uniform(.6, 1.35))
    F2 = np.zeros(n, np.float32); splat(F2, np.array(W), np.array(WR), .75, False); O2 = np.zeros(n, np.float32); erode(F2, .75, O2, .05*H, False, 2.1, 3.5, seed+9, .2*H); O = np.maximum(O, O2*.11)
    for a in (0, 1, 2): r = np.arange(n[a]); q = np.clip(np.minimum(r, n[a]-1-r)/22., 0, 1) if a < 2 else np.clip((n[a]-1-r)/14., 0, 1); O *= (q*q*(3-2*q)).reshape([-1 if i == a else 1 for i in range(3)]).astype(np.float32)
    save(name, O)
def sea(name="sea", seed=5, n=(640, 640, 104)):
    """one seamless tile of a closed sea of clouds, seen from above: rolling banks with cauliflower heads, dark lanes between them"""
    g = np.random.default_rng(seed); nx, ny, nz = n; m = 420; xy = g.uniform(0, nx, (m, 2)); big = np.array([pn(x/(nx/3.), y/(nx/3.), 1.5, 77, 3., 3.) for x, y in xy]); R = nx*(.016+.036*g.random(m)**1.6)*(1+.7*np.clip(big, -.5, 1)); z = nz*(.20+.13*np.clip(big, -1, 1)); P = np.stack([xy[:, 0], xy[:, 1], z], 1); L = [(P, R)]
    for k, q, up in ((8, .5, .55), (6, .48, .4), (4, .46, .3)): P, R = children(P, R, g, k, q, up); L.append((P, R))
    P = np.concatenate([a for a, b in L]); R = np.concatenate([b for a, b in L]); F = np.zeros(n, np.float32); splat(F, P, R, .75, True); U = np.array([[pn(x/(nx/5.), y/(nx/5.), 3.5, 91, 5., 5.) for y in range(0, nx, 8)] for x in range(0, nx, 8)]); U = np.repeat(np.repeat(U, 8, 0), 8, 1); F += np.exp(.75*np.clip((19+9*U)[..., None]-np.arange(nz)[None, None], -12, 26)).astype(np.float32); log(name, len(R), "spheres"); O = np.zeros(n, np.float32); erode(F, .75, O, -30., True, 1., .45, seed); save(name, O)
def save(name, O):
    O[0] = O[-1] = 0 if name != "sea" else O[0]; O[..., -1] = 0; np.save(os.path.join(OUT, name+".npy"), (O*255+.5).astype(np.uint8)); log(name, O.shape, "filled %.2f" % (O > .01).mean(), "top", np.nonzero(O.max((0, 1)) > .1)[0].max())
    import cv2; T = np.cumprod(1-np.minimum(O*.35, .99), 1); a = (O*.35*np.concatenate([np.ones_like(T[:, :1]), T[:, :-1]], 1)); up = np.exp(-.10*(np.cumsum(O[..., ::-1], 2)[..., ::-1])); cv2.imwrite(os.path.join(os.path.dirname(os.path.abspath(__file__)), "work", "cl_"+name+".png"), (np.clip((a*(.15+.85*up)).sum(1), 0, 1).T[::-1]*255).astype(np.uint8))
if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True); w = sys.argv[1:] or ["tower_a", "tower_b", "bank", "sea"]
    if "tower_a" in w: tower("tower_a", 3)
    if "tower_b" in w: tower("tower_b", 14, (400, 400, 352), -.06, .92)
    if "bank" in w: tower("bank", 8, (512, 448, 208), 0, 1, True)
    if "sea" in w: sea()
