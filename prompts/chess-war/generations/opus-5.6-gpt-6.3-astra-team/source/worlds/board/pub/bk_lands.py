"""64 living lands: 8 light + 8 dark designs, each as "p" (free square, peak in the middle) and "f" (flat foot for a chess piece), + burned versions.
One slab = 10 x 10 units, top about z = 0, thickness T, origin in the middle of the top. One mesh per design, instanced by the scene.  run:  blender -b --python bk_lands.py  -> cache/lands.blend"""
import os, sys, math, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [r"{{FOLDER}}\shared", HERE]
import bpy, army
from army import N, FIRE, _vnoise
from math import pi
HW, T = 4.90, 5.0            # half width of the land inside the gold rim, thickness
LIGHT, DARK = "SGDWLCKT", "OVJPNXBA"
NAMES = dict(S="snow", G="glacier", D="desert", W="wheat", L="lagoon", C="cherry", K="cloud", T="terraces", O="ocean", V="volcano", J="jungle", P="pines", N="city", X="storm", B="basalt", A="amethyst")

def sm(a, b, x): t = np.clip((np.asarray(x, float)-a)/(b-a), 0, 1); return t*t*(3-2*t)
def fbm(p, o=5, seed=0, g=.5, lac=2.03):
    r, a, s = 0., 1., 0.
    for k in range(o): r = r+a*_vnoise(p*lac**k+k*7.13, seed+k); s += a; a *= g
    return r/s
def ridged(p, o=6, seed=0, g=.5):
    r, a, w, s = 0., 1., 1., 0.
    for k in range(o): n = (1-np.abs(_vnoise(p*2.05**k+k*3.7, seed+k)))**2; r = r+a*n*w; w = np.clip(n*1.6, 0, 1); s += a; a *= g
    return r/s
def P3(x, y, z=0.): return np.stack([x, y, np.broadcast_to(np.asarray(z, float), np.shape(x))], -1)
def lerp(a, b, t): t = np.asarray(t)[..., None]; return np.asarray(a, float)*(1-t)+np.asarray(b, float)*t
def worley(p, seed=0):
    """F1, F2, cell random; 2D points"""
    i = np.floor(p).astype(np.int64); f1 = np.full(p.shape[:-1], 9.); f2 = f1.copy(); cid = np.zeros(p.shape[:-1])
    for dx in (-1, 0, 1):
        for dy in (-1, 0, 1):
            c = i+[dx, dy]; h = (c[..., 0]*374761393+c[..., 1]*668265263+seed*1274126177) & 0x7FFFFFFF; h = ((h ^ (h >> 13))*1274126177) & 0x7FFFFFFF; h ^= h >> 16
            a, b, r = (h & 1023)/1023., ((h >> 10) & 1023)/1023., ((h >> 20) & 1023)/1023.; d = np.hypot(c[..., 0]+.1+.8*a-p[..., 0], c[..., 1]+.1+.8*b-p[..., 1])
            n = d < f1; f2 = np.where(n, f1, np.minimum(f2, d)); cid = np.where(n, r, cid); f1 = np.where(n, d, f1)
    return f1, f2, cid

# ---------------------------------------------------------------- collecting geometry
MATS = ["land", "water", "pool", "ice", "lava", "cloud", "storm", "city", "crystal", "fall", "gold", "street"]
class Acc:
    def __init__(s): s.V, s.F, s.M, s.C, s.E, s.n = [], {3: [], 4: []}, {3: [], 4: []}, [], [], 0
    def add(s, V, F, mat="land", col=(.5, .5, .5), emi=0.):
        V = np.asarray(V, np.float32).reshape(-1, 3); m = MATS.index(mat)
        for f in (F if isinstance(F, list) else [F]):
            f = np.asarray(f, np.int64)
            if len(f): s.F[f.shape[1]].append(f+s.n); s.M[f.shape[1]].append(np.full(len(f), m, np.int32))
        s.V.append(V); s.C.append(np.broadcast_to(np.asarray(col, np.float32), (len(V), 3))); s.E.append(np.broadcast_to(np.asarray(emi, np.float32), (len(V),))); s.n += len(V)
    def mesh(s, name, smooth=38.):
        q, t = ([np.concatenate(s.F[k])] if s.F[k] else [] for k in (4, 3)); mi = np.concatenate([x for k in (4, 3) for x in s.M[k]]); me = army.mesh(name, np.concatenate(s.V), q+t, [mat(x) for x in MATS], mi, True, smooth)
        M = np.isin(mi, [MATS.index("cloud"), MATS.index("storm")])
        if M.any() and "sharp_edge" in me.attributes:                               # clouds have no edges
            e = np.empty(len(me.loops), np.int32); me.loops.foreach_get("edge_index", e); tot = np.empty(len(me.polygons), np.int32); me.polygons.foreach_get("loop_total", tot); sh = me.attributes["sharp_edge"].data; v = np.empty(len(me.edges), bool); sh.foreach_get("value", v); v[e[np.repeat(M, tot)]] = False; sh.foreach_set("value", v)
        C = np.concatenate(s.C); a = me.attributes.new("col", "FLOAT_COLOR", "POINT"); a.data.foreach_set("color", np.concatenate([C, np.ones((len(C), 1), np.float32)], 1).ravel())
        a = me.attributes.new("emi", "FLOAT", "POINT"); a.data.foreach_set("value", np.concatenate(s.E)); return me
def grid(n, m=None, wrap=False):
    m = m or n; i, j = np.meshgrid(np.arange(n-1), np.arange(m if wrap else m-1), indexing="ij"); a = i*m+j; b = i*m+(j+1) % m; return np.stack([a, a+m, b+m, b], -1).reshape(-1, 4)
def scatter(acc, tpl, pos, scale, rot=None, col=None, mat="land", tilt=0., rng=None, emi=0., sz=None):
    """many copies of a template (V, F, C) as real geometry. col: Nx3 multiplier"""
    V, F, C = tpl; k = len(pos)
    if not k: return
    rng = rng or np.random.default_rng(1); rot = rng.uniform(0, 2*pi, k) if rot is None else np.broadcast_to(rot, k); scale = np.broadcast_to(scale, k); c, s = np.cos(rot), np.sin(rot); sz = scale if sz is None else sz
    X = V[None, :, 0]*scale[:, None]; Y = V[None, :, 1]*scale[:, None]; Z = V[None, :, 2]*np.broadcast_to(sz, k)[:, None]; W = np.stack([X*c[:, None]-Y*s[:, None], X*s[:, None]+Y*c[:, None], Z], -1)
    if tilt: W[..., :2] += Z[..., None]*rng.normal(0, tilt, (k, 1, 2))
    W += np.asarray(pos)[:, None, :]; m = len(V); fs = [(f[None]+np.arange(k)[:, None, None]*m).reshape(-1, f.shape[1]) for f in (F if isinstance(F, list) else [F])]
    cc = np.broadcast_to(C, (k, m, 3))*(1 if col is None else np.asarray(col)[:, None, :]); acc.add(W.reshape(-1, 3), fs, mat, cc.reshape(-1, 3), emi)

# ---------------------------------------------------------------- small models, about 1 high
_ico = {}
def ico(sub):
    if sub not in _ico:
        import bmesh; b = bmesh.new(); bmesh.ops.create_icosphere(b, subdivisions=sub, radius=1); _ico[sub] = np.array([v.co for v in b.verts]), np.array([[l.index for l in f.verts] for f in b.faces]); b.free()
    return _ico[sub]
def merge(*t):
    V, F, C, n = [], [], [], 0
    for v, f, c in t:
        f = np.asarray(f); f = np.concatenate([f[:, :3], f[:, [0, 2, 3]]]) if f.shape[1] == 4 else f
        V.append(v); F.append(f+n); C.append(np.broadcast_to(c, (len(v), 3))); n += len(v)
    return np.concatenate(V), np.concatenate(F), np.concatenate(C)
def tube(P, r, k=5, col=(.10, .065, .04)):
    P = np.asarray(P, float); r = np.broadcast_to(r, len(P)); a = np.arange(k)/k*2*pi; V = np.concatenate([p+np.stack([np.cos(a)*q, np.sin(a)*q, 0*a], -1) for p, q in zip(P, r)]); return V, grid(len(P), k, True)[:, ::-1], np.array(col)
def conifer(seed, tiers=7, pts=9, green=(.030, .060, .030), snow=0.):
    g = np.random.default_rng(seed); parts = [tube([(0, 0, 0), (0, 0, .3)], (.035, .03))]
    for i in range(tiers):
        t = i/(tiers-1); z0 = .12+.70*t; r = .27*(1-t)**.85+.035; h = .30*(1-t*.45); a = (np.arange(pts*2)+g.random())/(pts*2)*2*pi; rr = r*np.where(np.arange(pts*2) % 2, .52, 1.)*g.uniform(.82, 1.15, pts*2)
        ring = np.stack([rr*np.cos(a), rr*np.sin(a), z0-.10*rr/max(r, .01)*r*2.2+g.normal(0, .008, pts*2)], -1); V = np.concatenate([[[0, 0, z0+h]], ring, [[0, 0, z0+.03]]]); j = np.arange(pts*2); F = np.concatenate([np.stack([0*j, 1+j, 1+(j+1) % (pts*2)], -1), np.stack([0*j+1+pts*2, 1+(j+1) % (pts*2), 1+j], -1)])
        b = np.concatenate([[1.], np.where(j % 2, .55, 1.5), [.3]])[:, None]; C = np.array(green)*b
        if snow: C = C*(1-snow)+np.array((.80, .82, .86))*snow*np.clip(b, 0, 1)
        parts.append((V, F, C))
    return merge(*parts)
def broadleaf(seed, blobs=5, col=(.05, .10, .03), sub=2, trunk=True, flat=.8):
    """a crown of real leaf tufts round dark cores (fewer faces than the old balls, and no balls to see)"""
    g = np.random.default_rng(seed); parts = [tube([(0, 0, 0), (.02, .01, .3), (.0, .03, .55)], (.05, .035, .02))] if trunk else []; v, f = ico(1); m = 105 if sub > 1 else 62
    for i in range(blobs):
        a = i*2.4+g.random(); r = .20*(i > 0)*g.uniform(.7, 1.15); c = np.array([r*math.cos(a), r*math.sin(a), .62+g.uniform(-.10, .16)]); s = g.uniform(.19, .29)*(1.15 if i == 0 else 1); d = 1+.34*_vnoise(v*3.1+seed*3+i*9, seed); parts.append((v*d[:, None]*s*.80*[1, 1, flat]+c, f, np.array(col)*(np.clip(.30+.30*v[:, 2:3], .12, .6))))
        n = g.normal(size=(m, 3)); n[:, 2] = np.where(n[:, 2] < -.5, -n[:, 2], n[:, 2]); n /= np.linalg.norm(n, axis=1)[:, None]; q = n*(1+.34*_vnoise(n*3.1+seed*3+i*9, seed)+.16*_vnoise(n*7+i, seed+3))[:, None]*s*[1, 1, flat]*g.uniform(.84, 1.10, (m, 1))+c
        w = n+g.normal(0, .55, (m, 3)); w /= np.linalg.norm(w, axis=1)[:, None]; e1 = np.cross(w, g.normal(size=(m, 3))); e1 /= np.linalg.norm(e1, axis=1)[:, None]; e2 = np.cross(w, e1); z = s*g.uniform(.17, .34, (m, 1)); V = np.stack([q-e1*z, q-e2*z*.62+w*z*.25, q+e1*z, q+e2*z*.62+w*z*.25], 1).reshape(-1, 3); k = np.arange(m)[:, None]*4
        C = np.array(col)*np.repeat(np.clip(.66+.60*n[:, 2:3], .22, 1.4)*g.uniform(.72, 1.45, (m, 1)), 4, 0); parts.append((V, np.concatenate([k, k+1, k+2, k+3], 1), C))
    return merge(*parts)
def palm(seed):
    g = np.random.default_rng(seed); b = g.uniform(.1, .25); parts = [tube([(b*t*t, 0, .8*t) for t in np.linspace(0, 1, 6)], np.linspace(.030, .018, 6), 5, (.20, .15, .10))]
    for i in range(10):
        a = i/10*2*pi+g.uniform(-.2, .2); L = g.uniform(.34, .46); t = np.linspace(0, 1, 6); m = np.stack([t*L*math.cos(a), t*L*math.sin(a), .10*np.sin(t*pi*.75)-.20*t*t], -1)+[b, 0, .8]; s = np.array([-math.sin(a), math.cos(a), 0])*.05; w = np.sin(np.clip(t*1.05, 0, 1)*pi*.92+.12)[:, None]
        V = np.concatenate([m+s*w-[0, 0, .02], m, m-s*w-[0, 0, .02]]); k = 6; j = np.arange(k-1); F = np.concatenate([np.stack([j, j+1, j+k+1, j+k], -1), np.stack([j+k, j+k+1, j+2*k+1, j+2*k], -1)]); parts.append((V, F, np.array((.055, .115, .03))*g.uniform(.8, 1.3)))
    return merge(*parts)
def box(w, d, h, col): V = np.array([(x*w/2, y*d/2, z*h) for z in (0, 1) for y in (-1, 1) for x in (-1, 1)], float); return V, np.array([(0, 2, 3, 1), (4, 5, 7, 6), (0, 1, 5, 4), (2, 6, 7, 3), (0, 4, 6, 2), (1, 3, 7, 5)]), np.array(col)
def crystal(seed):
    g = np.random.default_rng(seed); parts = []
    for i in range(6):
        a = i*1.1+g.random(); t = .0 if i == 0 else g.uniform(.25, .75); h = (1. if i == 0 else g.uniform(.35, .75)); r = .10*h+.03; k = 6; b = np.arange(k)/k*2*pi; ax = np.array([math.sin(t)*math.cos(a), math.sin(t)*math.sin(a), math.cos(t)]); u = np.cross(ax, (0, 0, 1.) if t > .1 else (1., 0, 0)); u /= np.linalg.norm(u); v = np.cross(ax, u)
        ring = np.outer(np.cos(b), u)+np.outer(np.sin(b), v); c = np.array([math.cos(a), math.sin(a), 0])*.12*(i > 0); V = np.concatenate([c+ring*r*.8, c+ax*h*.78+ring*r, [c+ax*h+u*r*.3]]); j = np.arange(k); F = np.concatenate([np.stack([j, (j+1) % k, k+(j+1) % k], -1), np.stack([j, k+(j+1) % k, k+j], -1), np.stack([k+j, k+(j+1) % k, 0*j+2*k], -1)])[:, ::-1]; parts.append((V, F, np.concatenate([np.full((k, 1), .35), np.full((k, 1), .9), [[1.5]]])*np.array((1, 1, 1.))))
    return merge(*parts)
def cumulus(g, centers, radii, seed=0, kids=15, sub=2, k0=.42):
    C, Q = [], []
    for c, r in zip(centers, radii):
        C.append(c); Q.append(r*.86); d = g.normal(size=(kids, 3)); d[:, 2] = np.abs(d[:, 2])*.9+.05; d /= np.linalg.norm(d, axis=1)[:, None]; a = g.uniform(k0*.6, k0*1.25, kids)*r; C += list(np.asarray(c)+d*[1, 1, .8]*(r*.80)); Q += list(a)
    return puffs(g, C, Q, sub, seed, .30)
def puffs(g, centers, radii, sub=3, seed=0, rough=.34):
    """sculpted cumulus from displaced balls"""
    V, F, n = [], [], 0; big = np.median(radii)*1.25            # smooth round heads only: the fine cauliflower relief is in the material (more relief than vertices looks like crumpled paper)
    for i, (c, r) in enumerate(zip(centers, radii)):
        v, f = ico(sub+(1 if r > big and sub < 3 else 0)); q = v+i*5.3; w1 = np.abs(_vnoise(q*1.5, seed)); w2 = np.abs(_vnoise(q*2.9, seed+1)); d = 1+rough*1.25*(w1-.3)+(rough*.55*(w2-.3) if sub > 2 or r > big else 0); V.append(v*d[:, None]*r*[1, 1, .8]+c); F.append(f+n); n += len(v)
    return np.concatenate(V), np.concatenate(F)

# ---------------------------------------------------------------- the 16 designs.  each returns height field + colours and scatters its things
G_N = 221
def field():
    a = np.linspace(-HW, HW, G_N); X, Y = np.meshgrid(a, a, indexing="ij"); R = np.hypot(X, Y); E = HW-np.maximum(np.abs(X), np.abs(Y)); return X, Y, R, E
def slope(Z): gx, gy = np.gradient(Z, 2*HW/(G_N-1)); return np.hypot(gx, gy)
def at(Z, x, y): i = np.clip(((np.asarray(x)+HW)/(2*HW)*(G_N-1)).round().astype(int), 0, G_N-1); j = np.clip(((np.asarray(y)+HW)/(2*HW)*(G_N-1)).round().astype(int), 0, G_N-1); return Z[i, j]
def points(g, step, mask=None, edge=.12, jit=.42):
    a = np.arange(-HW+edge, HW-edge, step); x, y = np.meshgrid(a, a, indexing="ij"); x = (x+g.uniform(-jit, jit, x.shape)*step).ravel(); y = (y+g.uniform(-jit, jit, y.shape)*step).ravel(); k = np.maximum(np.abs(x), np.abs(y)) < HW-edge*.6
    x, y = x[k], y[k]
    if mask is not None: p = at(mask, x, y); k = g.random(len(x)) < p; x, y = x[k], y[k]
    return x, y
FOOTS = dict(p=0., s=3.02, f=3.78)      # radius the piece needs: s = pawns, f = everything up to the king
def land(code, var, burned=False):
    """-> Acc without the sides, top edge heights, side kind"""
    g = np.random.default_rng(ord(code)*7+(var == "p")*3); X, Y, R, E = field(); A = Acc(); q = P3(X, Y)*1.; sd = ord(code)
    FOOT = FOOTS[var]; flat = var != "p"; wob = .55*np.maximum(fbm(q*.55+3, 3, sd+9)+.25, 0); hero = var == "s"; var = "f" if flat else "p"; F = sm(FOOT-.02, FOOT+1.7, R-wob*.6) if flat else np.ones_like(R); rim = sm(0, .7, E); free = (R > FOOT+.05+wob).astype(float) if flat else np.ones_like(R); mats = "land"; emi = 0.; side = "soil"; Z = 0*X
    cx, cy = g.uniform(-.8, .8, 2)
    if code == "S":
        rg = ridged(q*.36+11, 7, sd, .52); pk = np.exp(-((X-cx)**2+(Y-cy)**2)/7.5) if var == "p" else 0; Z = (rg*1.15+.0)*F*(.25+.75*rim)*(1. if var == "p" else 1.9)+pk*(2.6+1.9*(rg-.3))*rim-.12*(1-F); s = slope(Z); C = lerp((.88, .90, .94), (.20, .20, .23), sm(1.15, 2.0, s+.35*fbm(q*3, 4, 3))); side = "rock"
        x, y = points(g, .24, (Z < 1.5)*(s < 1.0)*free*.38); scatter(A, conifer(1, 5, 7, snow=.35), P3(x, y, at(Z, x, y)-.01), g.uniform(.20, .36, len(x)), rng=g)
    elif code == "G":
        w = np.stack([X, Y], -1)*.95+.35*np.stack([fbm(q*.7, 3, 5), fbm(q*.7+9, 3, 6)], -1); f1, f2, c = worley(w, 7); cr = sm(.02, .20, f2-f1); Z = (c*1.1+.15+.12*fbm(q*2.4, 4, 2))*cr*F*(1.25 if var == "p" else 1.5)*(.55+.45*rim); C = lerp((.14, .46, .64), (.82, .93, .98), cr*.75+.25*c); mats = "ice"; side = "ice"
    elif code == "D":
        w = X*.8+Y*.45+1.1*fbm(q*.30, 3, 4)*2.2; ph = (w*.62) % 1.; dune = np.where(ph < .68, (ph/.68)**1.35, 1-((ph-.68)/.32)**.75); am = .45+.55*sm(-.4, .5, fbm(q*.22+5, 3, 8)); Z = (dune*am*1.05)*F*(.35+.65*rim)+.02*np.sin(w*42+3*fbm(q*2, 2, 3))*F*.35; C = lerp((.74, .47, .20), (.96, .74, .42), sm(.1, .9, dune+.2*fbm(q*3, 3, 1))); side = "sand"
        if var == "p":
            for px, py, s_ in ((1.5, -1.2, 1.9), (-1.6, 1.3, 1.45), (-2.5, -2.4, .95)):
                n = 14; V, Fq = [], []
                for i in range(n): h0, h1 = i/n, (i+1)/n; r = s_*(1-h0)*.98; V += [(px+a*r, py+b*r, z*s_*1.22) for z in (h0-.15*(i == 0), h1) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; k = i*8; Fq += [(k, k+1, k+5, k+4), (k+1, k+2, k+6, k+5), (k+2, k+3, k+7, k+6), (k+3, k, k+4, k+7), (k+4, k+5, k+6, k+7)]
                A.add(V, np.array(Fq), "land", (.74, .54, .30))
        x, y = points(g, .8, free*.22); scatter(A, palm(2), P3(x, y, at(Z, x, y)-.02), g.uniform(.35, .55, len(x)), rng=g)
    elif code == "W":
        Z = (.35+.45*fbm(q*.32, 3, 2))*F*(.3+.7*rim); u, v = X*.95+.31*Y, Y*.95-.31*X; pu, pv = np.floor(u/2.3+.2), np.floor(v/1.7+.3); r = _vnoise(P3(pu*3.7+.5, pv*5.1+.5), 5)*.5+.5; row = .5+.5*np.sin(np.where(r > .5, u, v)*46); Z += .035*row*F; C = lerp((.78, .50, .10), (1., .76, .24), .55*r+.45*row)*(1+.12*fbm(q*2, 3, 1))[..., None]; hed = np.minimum(np.abs(u/2.3+.2-np.round(u/2.3+.2))*2.3, np.abs(v/1.7+.3-np.round(v/1.7+.3))*1.7); C = lerp((.10, .15, .035), C, sm(.03, .07, hed))
        x, y = points(g, .17, (hed < .06)*free*.8); scatter(A, broadleaf(3, 4, (.09, .15, .03), 1), P3(x, y, at(Z, x, y)-.02), g.uniform(.16, .30, len(x)), rng=g)
        x, y = points(g, 2.4, free*(E > .6)*.8); 
        for a, b in zip(x, y):
            z = float(at(Z, a, b)); rt = g.uniform(0, pi); scatter(A, box(.30, .18, .14, (.78, .72, .62)), [(a, b, z-.02)], 1., rt); scatter(A, (np.array([(-.17, -.11, 0), (.17, -.11, 0), (.17, .11, 0), (-.17, .11, 0), (-.17, 0, .11), (.17, 0, .11)]), [np.array([(0, 1, 5, 4), (2, 3, 4, 5)]), np.array([(1, 2, 5), (3, 0, 4)])], np.array((.105, .046, .030))), [(a, b, z+.12)], 1., rt); u_, w_ = np.array([np.cos(rt), np.sin(rt)]), np.array([-np.sin(rt), np.cos(rt)]); yard = np.array([a, b])+w_*.16; scatter(A, box(.86, .74, .02, (.40, .31, .20)), [(yard[0], yard[1], z+.012)], 1., rt)
            for du, dw, L_, W_, H_, turn in ((-.30, .26, .30, .15, .10, pi/2), (.33, .22, .20, .13, .08, pi/2), (.22, .46, .12, .10, .06, 0.)):          # barns and sheds round the yard
                q = np.array([a, b])+u_*du+w_*dw; scatter(A, box(L_, W_, H_, (.46, .36, .26)), [(q[0], q[1], z)], 1., rt+turn); l2, w2 = L_/2+.02, W_/2+.02; scatter(A, (np.array([(-l2, -w2, 0), (l2, -w2, 0), (l2, w2, 0), (-l2, w2, 0), (-l2, 0, W_*.55), (l2, 0, W_*.55)]), [np.array([(0, 1, 5, 4), (2, 3, 4, 5)]), np.array([(1, 2, 5), (3, 0, 4)])], np.array((.10, .072, .056))), [(q[0], q[1], z+H_)], 1., rt+turn)
    elif code == "L":
        isl = .55-.17*np.hypot(X-cx, Y-cy)*1.15+.55*fbm(q*.42, 4, 9) if var == "p" else .13-.62*sm(FOOT-.35, FOOT+.95, R)+.26*fbm(q*.55, 4, 9); Z = np.clip(isl, -.5, .5); Z = np.where(Z > 0, Z*.9, Z)*np.clip(F+.0, 0, 1); C = lerp((.10, .62, .60), (.90, .83, .66), sm(-.32, .02, Z)); C = lerp(C, (.18, .34, .08), sm(.16, .30, Z)*.8); side = "lagoon"
        x, y = points(g, .30, sm(.08, .2, Z)*free*.75); scatter(A, palm(4), P3(x, y, at(Z, x, y)-.02), g.uniform(.38, .66, len(x)), rng=g)
        n = 90; a = np.linspace(-HW, HW, n); x, y = np.meshgrid(a, a, indexing="ij"); d = at(Z, x, y); wz = .0+.012*fbm(P3(x, y)*2.2, 3, 4); A.add(P3(x, y, wz).reshape(-1, 3), grid(n), "pool", lerp((.93, .97, .94), lerp((.22, .86, .80), (.04, .56, .66), sm(-.12, -.45, -(-d))), sm(.0, .07, -d)).reshape(-1, 3))
    elif code == "C":
        Z = (.30+.55*fbm(q*.35, 4, 6))*F*(.3+.7*rim); C = lerp((.86, .52, .56), (.58, .62, .26), sm(-.1, .5, fbm(q*1.1, 4, 3))); st = np.abs(fbm(q*.25+3, 2, 3)); riv = sm(.05, .02, st)*(var == "p"); Z -= .15*riv; C = lerp(C, (.45, .70, .74), riv)
        x, y = points(g, .33, (1-riv)*free*.86); tp = [broadleaf(s, 5, (.92, .42, .52), 2 if hero else 1) for s in (11, 12)]; k = g.random(len(x)) < .5; cl = lerp((1., .82, .86), (.98, 1.45, 1.35), g.random(len(x)))
        for t, m in zip(tp, (k, ~k)): scatter(A, t, P3(x[m], y[m], at(Z, x[m], y[m])-.03), g.uniform(.40, .72, m.sum()), rng=g, col=cl[m])
        if var == "p":
            z0 = float(at(Z, 1.2, 1.0))
            for i in range(5): s_ = 1-.15*i; scatter(A, box(.72*s_, .72*s_, .30, (.62, .12, .06)), [(1.2, 1.0, z0+i*.42)], 1., .3); r = np.array([(-.68, -.68, 0), (.68, -.68, 0), (.68, .68, 0), (-.68, .68, 0), (-.25, -.25, .20), (.25, -.25, .20), (.25, .25, .20), (-.25, .25, .20)])*[s_, s_, 1]; scatter(A, (r, np.array([(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7), (3, 2, 1, 0), (4, 5, 6, 7)]), np.array((.10, .11, .13))), [(1.2, 1.0, z0+i*.42+.26)], 1., .3)
    elif code in "KX":
        n = 66 if var == "p" else 54; c = np.stack([g.uniform(-4.3, 4.3, n), g.uniform(-4.3, 4.3, n), g.uniform(.0, .3, n)], -1); r = g.uniform(.55, 1.15, n); d = np.hypot(c[:, 0], c[:, 1])
        if var == "f": out = d < FOOT+.35; c[out, 2] = -.75; r[out] = np.minimum(r[out], .9); c[~out, 2] = .25
        else: c[:, 2] += 1.7*np.exp(-((c[:, 0]-cx)**2+(c[:, 1]-cy)**2)/4.5); r *= 1+.35*np.exp(-d*d/6)
        c[:, :2] = np.clip(c[:, :2], -(HW-.15)+r[:, None]*.8, (HW-.15)-r[:, None]*.8); V, Fc = cumulus(g, c, r, sd); V[:, :2] = np.clip(V[:, :2], -HW, HW); V[:, 2] = np.maximum(V[:, 2], -1.2)
        if var == "f": rr = np.hypot(V[:, 0], V[:, 1]); V[:, 2] = np.where(rr < FOOT+.1, np.minimum(V[:, 2], -.02), V[:, 2])
        V[:, 2] = np.where(V[:, 2] > -.2, -.2+(V[:, 2]+.2)*(.22 if code == "K" else .45), V[:, 2]); k = "cloud" if code == "K" else "storm"; A.add(V, Fc, k, (.93, .92, .92) if code == "K" else (.055, .052, .072), 0. if code == "K" else sm(.55, -.5, V[:, 2])*sm(.0, .5, fbm(V*.55, 3, 4))); Z = 0*X-.55; C = lerp((.86, .86, .90), (.92, .92, .94), 0*X) if code == "K" else lerp((.03, .03, .045), (.05, .045, .07), 0*X); side = "cloud" if code == "K" else "storm"; mats = k
    elif code == "T":
        b = (1.75*np.exp(-((X-cx)**2+(Y-cy)**2)/9) if var == "p" else .35*F)+.42*fbm(q*.45, 4, 3)*F; k = 7.; lv = np.floor(b*k); fr = b*k-lv; Z = np.maximum((lv+sm(.0, .18, fr)*1.)/k*F, -.05)*(.4+.6*rim); lip = sm(.24, .14, np.abs(fr-.24)); Z += .035*lip*F; pool = sm(.36, .48, fr)*(b > .15)*(F > .05); C = lerp((.90, .87, .80), (.22, .70, .76), pool*.9); C = lerp(C, (.80, .62, .42), sm(.02, .10, fr)*sm(.2, .1, fr)*.6); side = "chalk"; Z -= .012*pool
    elif code == "O":
        A2 = ocean_grid(var); return A2
    elif code == "V":
        r = np.hypot(X-cx*.5, Y-cy*.5); th = np.arctan2(Y-cy*.5, X-cx*.5)
        if var == "p": cone = 4.3*np.exp(-r*.62)+.35*ridged(np.stack([np.cos(th)*2.2, np.sin(th)*2.2, r*.22], -1), 5, 3)*np.exp(-r*.35)*1.1; Z = np.where(r < .62, 4.3*np.exp(-.62*.62)-1.1*(1-(r/.62)**2), cone)*(.35+.65*rim)
        else: Z = (.35+.75*ridged(q*.5, 5, 4))*F*(.4+.6*rim)
        ch = np.abs(fbm(np.stack([np.cos(th)*1.7, np.sin(th)*1.7, r*.35], -1)*(1. if var == "p" else .0)+q*(.05 if var == "p" else .75), 4, 5)); lv = sm(.055, .02, ch)*(np.maximum(sm(4.9, 2., r), .35) if var == "p" else free); lv = np.maximum(lv, sm(.60, .50, r)*(var == "p")); Z -= .10*lv*sm(.0, .1, F); C = lerp((.012, .010, .011), (.055, .046, .046), sm(-.2, .5, fbm(q*1.6, 5, 2))); emi = lv; side = "lava"
    elif code == "J":
        Z = (.25+.7*fbm(q*.4, 4, 5)+.3)*F*(.35+.65*rim)*(1.5 if var == "p" else 1); C = lerp((.010, .022, .007), (.022, .040, .012), sm(-.2, .5, fbm(q*2, 3, 5))); x, y = points(g, .235, free*.97)
        tp = [broadleaf(s, b, (.020, .050, .012), 2 if s == 21 else 1) for s, b in ((21, 4), (22, 5), (23, 4))]; k = g.integers(0, 3, len(x)); cl = lerp((.7, .9, .8), (1.7, 1.35, .9), g.random(len(x))**2)
        for i, t in enumerate(tp): m = k == i; scatter(A, t, P3(x[m], y[m], at(Z, x[m], y[m])-.05), g.uniform(.38, .72, m.sum())*(1+.35*(g.random(m.sum()) < .1)), rng=g, col=cl[m])
        x, y = points(g, .8, free*.55); scatter(A, palm(9), P3(x, y, at(Z, x, y)), g.uniform(.75, 1.05, len(x)), rng=g, col=np.tile((.45, .55, .5), (len(x), 1)))
    elif code == "P":
        Z = (.4+.95*fbm(q*.33, 5, 7)+.2)*F*(.35+.65*rim)*(1.6 if var == "p" else 1); s = slope(Z); C = lerp((.018, .020, .012), (.055, .05, .045), sm(.8, 1.6, s)); lake = sm(.16, .10, Z)*sm(.6, 1.2, R)*(var == "p"); C = lerp(C, (.02, .05, .07), lake)
        x, y = points(g, .195, (s < 1.5)*(1-lake)*free*.95); k = g.integers(0, 3, len(x))
        for i in range(3): m = k == i; scatter(A, conifer(30+i, 5 if hero else 4, 8 if hero else 7, (.013, .030, .017)), P3(x[m], y[m], at(Z, x[m], y[m])-.02), g.uniform(.34, .68, m.sum()), rng=g, col=lerp((.8, .9, 1.), (1.5, 1.35, .9), g.random(m.sum())))
    elif code == "N":
        Z = 0*X+.02; C = lerp((.10, .098, .092), (.17, .165, .155), .5+.5*_vnoise(P3(X, Y)*3.1, 9)); mats = "street"; city(A, g, var, FOOT, cx, cy)
        side = "city"
    elif code == "B":
        s = .33; j = np.round(Y/(s*.866)); i = np.round(X/s-(j % 2)*.5); hx, hy = (i+(j % 2)*.5)*s, j*s*.866; best = np.full(X.shape, 9.); H = 0*X
        for di in (-1, 0, 1):
            for dj in (-1, 0, 1): jj = j+dj; ii = np.round(X/s-(jj % 2)*.5)+di; px, py = (ii+(jj % 2)*.5)*s, jj*s*.866; d = (X-px)**2+(Y-py)**2; n = d < best; best = np.where(n, d, best); hx = np.where(n, px, hx); hy = np.where(n, py, hy)
        hh = P3(hx, hy); H = .35+.55*fbm(hh*.45, 3, 4)+.24*_vnoise(hh*9.1, 3)+(1.9*np.exp(-((hx-cx)**2+(hy-cy)**2)/3.4) if var == "p" else 0); Z = np.maximum(H, .02)*F*(.5+.5*rim); C = lerp((.012, .013, .016), (.050, .050, .058), _vnoise(hh*7.7, 5)*.5+.5); C = lerp(C, (.045, .06, .015), sm(.2, .6, fbm(q*.8, 4, 8))*.5); side = "basalt"
    elif code == "A":
        Z = (.25+.55*ridged(q*.55, 5, 9))*F*(.4+.6*rim); C = lerp((.006, .003, .012), (.020, .009, .038), sm(0, .8, ridged(q*1.7, 4, 2))); x, y = points(g, .52, free*.62); big = np.exp(-((x-cx)**2+(y-cy)**2)/4) if var == "p" else .2
        for i in range(3): m = np.arange(len(x)) % 3 == i; scatter(A, crystal(40+i), P3(x[m], y[m], at(Z, x[m], y[m])-.06), (g.uniform(.35, .9, len(x))*(1+1.9*big))[m], rng=g, mat="crystal", col=lerp((.085, .016, .26), (.22, .020, .26), g.random(m.sum())), emi=.8)
        side = "amethyst"
    if var == "f": Z = np.where(R < FOOT-.05, np.minimum(Z, .0), Z)
    if code in "KX": k = slice(None, None, 44); A.add(P3(X, Y, Z)[k, k].reshape(-1, 3), grid(len(X[k])), mats, C[k, k].reshape(-1, 3), 0.)          # flat and hidden under the clouds
    else: A.add(P3(X, Y, Z).reshape(-1, 3), grid(G_N), mats, C.reshape(-1, 3), np.broadcast_to(emi, X.shape).ravel())
    return A, Z, side

CP, CF, CS = .036, .042, 2*HW/9                                                   # window pitch, floor height, distance of the streets
def city(A, g, var, FOOT, cx, cy):
    """blocks with lots, setbacks, roof machines, masts. every wall is a whole number of windows wide"""
    B, K, W = [], [], []; snap = lambda v, m=2: max(round(v/CP), m)*CP
    def add(x, y, z, w, d, h, k, win): B.append((x, y, z, w, d, h)); K.append(k); W.append(win)
    masts = []
    for i in range(9):
        for j in range(9):
            bx, by = -HW+CS*(i+.5), -HW+CS*(j+.5); b = CS-.17; m = g.random(); nx_, ny_ = (2, 2) if m < .16 else ((3, 2) if m < .40 else ((2, 3) if m < .64 else (3, 3))); lots = [((q_+.5)/nx_*b-b/2, (r_+.5)/ny_*b-b/2, b/nx_, b/ny_) for q_ in range(nx_) for r_ in range(ny_)]
            for lx, ly, lw, ld in lots:
                x, y = bx+lx, by+ly; R = math.hypot(x, y)
                if max(abs(x)+lw/2, abs(y)+ld/2) > HW-.10 or (var != "p" and R-.5*max(lw, ld) < FOOT+.10): continue
                rr = math.hypot(x-cx, y-cy); h = .24+.95*g.random()**2.1; h = h+(2.5*math.exp(-rr*rr/2.6)*g.uniform(.35, 1.)**1.2 if var == "p" else .25*g.random()**3); k = (g.random(), g.random(), g.random()); n = 1+(h > .42)+(h > .95)+(h > 1.6); sh = g.uniform(.5, 1., n); sh[0] += .5; sh /= sh.sum(); z = 0.; w, d = snap(lw-.022, 3), snap(ld-.022, 3); ox = oy = 0.
                for q in range(n):
                    hh = max(round(h*sh[q]/CF), 2)*CF; add(x+ox, y+oy, z, w, d, hh, k, 1.); z += hh; add(x+ox, y+oy, z, w+.006, d+.006, .008, k, 0.)          # cornice
                    if q == n-1:
                        for _ in range(int(g.integers(2, 6))): rw, rd = g.uniform(.022, .075, 2); add(x+ox+g.uniform(-.36, .36)*(w-rw), y+oy+g.uniform(-.36, .36)*(d-rd), z+.006, rw, rd, g.uniform(.014, .055), k, 0.)
                        if h > 1.25: masts.append((x+ox, y+oy, z, h))
                    else: w2, d2 = snap(w*g.uniform(.60, .86)), snap(d*g.uniform(.60, .86)); ox += round(g.uniform(-.5, .5)*(w-w2)/CP)*CP*.5; oy += round(g.uniform(-.5, .5)*(d-d2)/CP)*CP*.5; w, d = w2, d2
    for x, y, z, h in masts: add(x, y, z, .020, .020, h*.07, (.5, .9, .5), 0.); add(x, y, z+h*.07, .009, .009, h*.09, (.5, .9, .5), 0.); scatter(A, box(1, 1, 1, (1., .05, .01)), P3(np.array([x]), np.array([y]), np.array([z+h*.16])), .012, 0., emi=1.2)
    B = np.array(B); u, f, _ = box(1, 1, 1, (1, 1, 1)); V = B[:, None, :3]+u[None]*B[:, None, 3:]; A.add(V.reshape(-1, 3), (f[None]+np.arange(len(B))[:, None, None]*8).reshape(-1, 4), "city", np.repeat(np.array(K), 8, 0), np.repeat(np.array(W), 8))
def ocean_grid(var):
    """still sea for the slab; the moving one replaces it in the scene"""
    A = Acc(); X, Y, R, E = field(); Z, foam = sea(X, Y, 0.); cr = sm(.12, .62, Z); C = lerp((.003, .030, .052), (.020, .26, .27), cr**1.5); C = lerp(C, (.80, .86, .88), foam)
    A.add(P3(X, Y, Z).reshape(-1, 3), grid(G_N), "water", C.reshape(-1, 3), foam.ravel()); return A, Z, "water"
def sea(X, Y, t):
    Z = 0*X; J = 0*X; g = np.random.default_rng(5)
    for i in range(16): L = 3.4*.80**i; a = .55+g.normal(0, .55); k = 2*pi/L; ph = k*(X*math.cos(a)+Y*math.sin(a))+g.uniform(0, 6)-t*math.sqrt(9.8*k)*.35; s = np.sin(ph); Z += L*.040*(1.6*((s+1)/2)**1.9-.6); J += L*k*.030*np.maximum(s, 0)**3
    w = Y+3.55+.32*np.sin(X*.62+1.)+.18*fbm(P3(X, Y)*.8, 3, 12); b = 1.05*np.where(w < 0, np.exp(-(w/.34)**2), np.exp(-(w/1.15)**2))*(.72+.28*np.sin(X*.9+.4)); back = .45*np.exp(-((Y-.6+.5*np.sin(X*.5))/.55)**2)          # a breaker that rolls to the front edge, one more behind it
    q = P3(X, Y); f1, f2, _ = worley(np.stack([X, Y], -1)*1.9+.5*np.stack([fbm(q*1.2, 3, 21), fbm(q*1.2, 3, 22)], -1), 5); lace = sm(.16, .03, f2-f1)          # foam is a net, not a paint
    fo = sm(.86, 1.22, J+.30*_vnoise(q*4.3, 3))+sm(.35, -.05, w)*sm(-2.2, -.2, w)*(.35+.65*lace)+sm(.05, .30, w)*sm(1.9, .4, w)*lace*.75+.45*lace*sm(-.1, .5, fbm(q*.45, 3, 31))
    return Z*1.0+.08+b+back, np.clip(fo, 0, 1)

SIDE = {  # depth layers: (depth fraction, colour), rough = how torn the cut is
    "soil": ([(0, (.16, .10, .05)), (.10, (.11, .062, .030)), (.24, (.30, .18, .09)), (.40, (.20, .115, .062)), (.56, (.36, .27, .18)), (.75, (.22, .19, .17)), (1, (.12, .11, .11))], .16),
    "rock": ([(0, (.86, .88, .92)), (.10, (.62, .66, .72)), (.16, (.24, .23, .24)), (.5, (.34, .32, .31)), (.8, (.19, .18, .19)), (1, (.11, .11, .12))], .24),
    "ice": ([(0, (.80, .91, .97)), (.25, (.42, .74, .90)), (.6, (.14, .48, .72)), (1, (.03, .20, .40))], .15),
    "sand": ([(0, (.86, .62, .33)), (.15, (.74, .44, .18)), (.32, (.86, .56, .27)), (.5, (.60, .27, .11)), (.68, (.78, .46, .22)), (.85, (.46, .19, .09)), (1, (.27, .12, .07))], .12),
    "lagoon": ([(0, (.55, .90, .86)), (.12, (.16, .70, .70)), (.30, (.90, .80, .60)), (.55, (.76, .62, .44)), (.8, (.52, .42, .32)), (1, (.30, .25, .21))], .12),
    "chalk": ([(0, (.90, .87, .80)), (.3, (.80, .74, .64)), (.5, (.90, .85, .76)), (.75, (.68, .56, .44)), (1, (.42, .35, .30))], .16),
    "cloud": ([(0, (.92, .92, .94)), (.5, (.80, .82, .88)), (1, (.60, .64, .74))], .35),
    "storm": ([(0, (.05, .048, .068)), (.5, (.028, .026, .042)), (1, (.012, .011, .02))], .35),
    "water": ([(0, (.05, .17, .22)), (.3, (.012, .075, .12)), (1, (.002, .016, .035))], .07),
    "lava": ([(0, (.035, .030, .030)), (.5, (.022, .018, .018)), (1, (.012, .010, .010))], .24),
    "basalt": ([(0, (.05, .05, .058)), (.5, (.030, .030, .036)), (1, (.012, .012, .016))], .10),
    "city": ([(0, (.06, .06, .065)), (.2, (.035, .035, .04)), (.4, (.075, .055, .04)), (.7, (.045, .035, .03)), (1, (.02, .02, .022))], .08),
    "amethyst": ([(0, (.05, .022, .085)), (.4, (.028, .013, .05)), (1, (.012, .006, .022))], .24)}
DK = {"soil": 1.}
def sides(A, Z, kind, code):
    """the cut faces of the slice of cake + a rough underside"""
    i = np.arange(G_N-1); a = np.linspace(-HW, HW, G_N); top = np.concatenate([Z[i, 0], Z[-1, i], Z[i[::-1]+1, -1], Z[0, i[::-1]+1]]); px = np.concatenate([a[i], np.full(G_N-1, HW), a[i[::-1]+1], np.full(G_N-1, -HW)]); py = np.concatenate([np.full(G_N-1, -HW), a[i], np.full(G_N-1, HW), a[i[::-1]+1]])
    L, rough = SIDE[kind]; m = 36; d = np.linspace(0, 1, m); PX, D = np.meshgrid(px, d, indexing="ij"); PY = np.broadcast_to(py[:, None], PX.shape); TZ = top[:, None]; und = T+.55*fbm(P3(px, py)*.7, 4, 8)[:, None]+.25; ZZ = TZ*(1-D)**1.5-D*und; Q = P3(PX, PY, ZZ)
    s = max(ord(code), 1); tear = (.55*fbm(Q*[1, 1, 1.6], 5, s)+.45*(ridged(Q*[.9, .9, 1.9], 4, s+4)-.55))*rough*2.1
    if kind == "basalt": u = PX+PY; tear = .12*np.abs(np.sin(u*9.5))-.06+.05*_vnoise(P3(np.floor(u*3.02), np.floor(ZZ*1.1+_vnoise(P3(np.floor(u*3.02), 0*u), 2)*2)), 3)
    if kind == "ice": tear += .10*(ridged(Q*[1.3, 1.3, .35], 4, 5)-.5)
    if kind == "water": tear = .06*fbm(Q*[2.6, 2.6, .35], 4, 6)
    inw = np.clip(-tear, -.05, .6)*sm(0, .05, D)+.35*D**3; nx = np.where(np.abs(PX) >= HW-1e-6, np.sign(PX), 0); ny = np.where(np.abs(PY) >= HW-1e-6, np.sign(PY), 0); X2, Y2 = PX-nx*inw, PY-ny*inw
    lay = np.clip(D+.045*fbm(Q*[.8, .8, .3], 3, s+1)+.012*fbm(Q*[3, 3, 1], 3, s+2), 0, 1); st = [x for x, _ in L]; C = np.stack([np.interp(lay, st, [c[k] for _, c in L]) for k in range(3)], -1); C = C*(1+.55*fbm(Q*[.9, .9, 11.], 3, s+3)+.40*fbm(Q*4, 4, s+5))[..., None]*(1-.45*sm(.02, .25, inw-.35*D**3))[..., None]
    e = 0.; mt = {"ice": "ice", "cloud": "cloud", "storm": "storm", "water": "fall"}.get(kind, "land")
    if kind == "lava": cr = np.abs(fbm(Q*[.8, .8, .55], 4, 9)); e = sm(.045, .012, cr)*(1.05-D*.6)
    if kind == "amethyst": e = 0.; C = C+np.array((.10, .02, .20))*sm(.74, .9, ridged(Q*1.3, 4, 3))[..., None]
    if kind == "city": e = .8*sm(.02, .012, np.abs(D-.30-.02*np.round(PX+PY)*0))*(np.sin((PX+PY)*22) > 0); C = np.where((e > .3)[..., None], (1., .55, .15), C)
    A.add(np.stack([X2, Y2, ZZ], -1).reshape(-1, 3), grid(len(px), m)[:, ::-1] if False else ring_faces(len(px), m), mt, np.clip(C, 0, 1).reshape(-1, 3), np.broadcast_to(e, PX.shape).ravel())
    if kind == "soil":                                                          # roots hanging out of the cut
        g = np.random.default_rng(s); 
        for _ in range(110):
            k = g.integers(len(px)); z0 = -g.uniform(.05, .8)**1.5*2; n = 7; o = np.array([np.sign(px[k])*(abs(px[k]) > HW-1e-6), np.sign(py[k])*(abs(py[k]) > HW-1e-6), 0.]); q = np.array([px[k], py[k], z0])-o*.10; P = [q]; dr = o*.10+g.normal(0, .06, 3); ln = g.uniform(.08, .30)
            for _ in range(n-1): dr = dr*.7+g.normal(0, .05, 3)+[0, 0, -.045]; P.append(P[-1]+dr*ln*4)
            v, f, c = tube(P, np.linspace(.030, .005, n)*g.uniform(.5, 1.3), 4, (.20, .13, .075)); A.add(v, f, "land", c)
    u = 40; a = np.linspace(-HW+.35, HW-.35, u); x, y = np.meshgrid(a, a, indexing="ij"); z = -T-.35-.55*fbm(P3(x, y)*.7, 4, 8)-1.1*ridged(P3(x, y)*.5, 4, 5)*sm(0, 1.2, HW-np.maximum(np.abs(x), np.abs(y))); A.add(P3(x, y, z).reshape(-1, 3), grid(u)[:, ::-1], mt if mt != "fall" else "land", np.array(L[-1][1])*.8, 0.)
def ring_faces(n, m): i, j = np.meshgrid(np.arange(n), np.arange(m-1), indexing="ij"); a = i*m+j; b = ((i+1) % n)*m+j; return np.stack([a, a+1, b+1, b], -1).reshape(-1, 4)
def rim(A, w=.10, h=.075, dn=.32):
    o, i = 5.0-.012, HW-.02; c = .02; pr = [(i, -dn), (i, h-c), (i+c, h), (o-c, h), (o, h-c), (o, -dn)]; V = [(sx*r, sy*r, z) for r, z in pr for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; F = []
    for k in range(len(pr)-1): F += [(k*4+j, (k+1)*4+j, (k+1)*4+(j+1) % 4, k*4+(j+1) % 4) for j in range(4)]
    A.add(V, np.array(F)[:, ::-1], "gold", (1., .7, .25))
def burned(code, var, seed):
    """the scarred twin: ash on light squares, char on dark ones"""
    g = np.random.default_rng(seed); X, Y, R, E = field(); q = P3(X, Y); A = Acc(); lt = code in LIGHT; FOOT = 3.78; F = sm(FOOT-.05, 5.6, R) if var == "f" else np.ones_like(R); rm = sm(0, .7, E); free = (R > FOOT+.05)*1. if var == "f" else np.ones_like(R); Z = (.25+.55*fbm(q*.42, 5, seed))*F*(.35+.65*rm)
    for _ in range(7 if var == "p" else 4):
        x, y = g.uniform(-4, 4, 2); r = g.uniform(.45, 1.25); d = np.hypot(X-x, Y-y)/r; Z += (np.where(d < 1, -.42*(1-d*d), 0)+.16*np.exp(-((d-1.08)/.18)**2))*r*F*free
    cr = np.abs(fbm(q*.62+seed, 4, seed+3)); em = sm(.030, .008, cr)*free*sm(-.25, .25, fbm(q*.35, 2, seed+5)); fire = sm(.35, .6, fbm(q*.55+9, 4, seed+7)); C = lerp((.30, .285, .28), (.46, .44, .43), sm(-.3, .4, fbm(q*1.9, 5, seed+1))) if lt else lerp((.008, .007, .008), (.028, .024, .024), sm(-.3, .4, fbm(q*1.9, 5, seed+1))); C = lerp(C, (.035, .030, .030), fire*(.55 if lt else .8)); em = np.maximum(em, .55*sm(.62, .72, fbm(q*1.3+4, 4, seed+2)*.5+.5)*free)
    A.add(P3(X, Y, Z).reshape(-1, 3), grid(G_N), "land", C.reshape(-1, 3), em.ravel()); x, y = points(g, .42, free*(E > .3)*.55); V, Fq, Cc = stump(3); scatter(A, (V, Fq, Cc), P3(x, y, at(Z, x, y)-.03), g.uniform(.25, .65, len(x)), rng=g, tilt=.22)
    sd = "soil" if lt else "lava"; sides(A, Z, sd, code); rim(A); return A.mesh("BD_burn_%s_%s_%d" % ("light" if lt else "dark", var, seed))
def stump(seed):
    g = np.random.default_rng(seed); p = [tube([(0, 0, 0), (.02, 0, .4), (0, .03, .8), (.03, .02, 1.)], (.06, .045, .028, .006), 5, (.015, .012, .011))]
    for i in range(6): z = .35+.1*i; a = i*2.2; L = .30*(1.1-z); p.append(tube([(0, 0, z), (L*.6*math.cos(a), L*.6*math.sin(a), z+.08), (L*math.cos(a), L*math.sin(a), z+.20)], (.018, .011, .003), 3, (.015, .012, .011)))
    return merge(*p)

# ---------------------------------------------------------------- materials
def cauli(n, P, scale, detail=1.6):
    """cauliflower heads for clouds: fractal round cells, 0..1.  plain F1 on purpose: SMOOTH_F1 cost 20 s per full-size frame"""
    v = n("ShaderNodeTexVoronoi", out=None, feature="F1", voronoi_dimensions="3D"); n.put(v.inputs["Vector"], P)
    for p, x in (("Scale", scale), ("Detail", detail), ("Roughness", .55), ("Lacunarity", 2.4)): v.inputs[p].default_value = x
    return n.sub(1., n.mul(v.outputs[0], v.outputs[0]))
def mat(kind):
    name = "BD_"+kind; m = bpy.data.materials.get(name)
    if m: return m
    if kind == "gold": m = army.gold(1); return m
    m = bpy.data.materials.new(name); m.use_nodes = True; m.node_tree.nodes.clear(); m.cycles.emission_sampling = "NONE"; n = N(m.node_tree); P = n("ShaderNodeTexCoord", out=3); col = n("ShaderNodeAttribute", attribute_name="col", out=0); emi = n("ShaderNodeAttribute", attribute_name="emi", out=2)
    gl = n.add(1., n.prop("land_glow"))
    if kind == "land":                                                             # earth, rock, snow, plants (colour from the mesh); emi = heat: crust plates with glowing cracks of very different width
        a = n.noise(P, 7.5, 5., .62); lo = n.noise(P, .95, 3., .6); c = n.mix(1., col, n.ramp(a, (.3, .55), (.7, 1.45)), "MULTIPLY"); w0 = n.v("SUBTRACT", n.noise(P, 1.1, 5., .62, col=True), (.5, .5, .5)); cw = n.v("ADD", P, n.sc(w0, 1.15)); k1 = n.vor(cw, .95, "DISTANCE_TO_EDGE"); k2 = n.vor(n.v("ADD", cw, (3.7, 1.1, 5.3)), 2.9, "DISTANCE_TO_EDGE"); wide = n.mr(lo, .36, .68, .025, .17)
        r1 = n.m("POWER", n.mr(n.m("DIVIDE", k1, wide), 1., .0, it="LINEAR"), 1.4); r2 = n.mul(n.m("POWER", n.mr(k2, .060, .0, it="LINEAR"), 1.3), n.mr(lo, .42, .62)); ht = n.mul(emi, n.add(n.mul(n.mx(r1, n.mul(r2, .72)), n.mr(a, .25, .60, .55, 1.)), n.mul(n.mr(lo, .55, .72), n.mr(a, .5, .72), .30), .05)); fire = n.ramp(ht, *FIRE); hot_ = n.mr(emi, .02, .25)
        lampy = n.mr(n("ShaderNodeSeparateColor", col, out=0), .5, .6); lamp = n.mix(lampy, fire, col); h = n.add(a, n.mul(hot_, n.add(n.mul(n.mx(r1, n.mul(r2, .6)), -1.5), n.mul(n.noise(P, 22., 3., .65), .35))))
        s = n("ShaderNodeBsdfPrincipled", Base_Color=n.mix(n.mul(hot_, n.mr(ht, .02, .2), .8), c, (.012, .009, .008)), Roughness=n.sub(.82, n.mul(hot_, n.mr(a, .4, .7), .30)), Specular_IOR_Level=.3, Normal=n.bump(h, .60, .06), Emission_Color=lamp, Emission_Strength=n.mul(n.mix(lampy, n.add(n.mul(ht, 1.7), .4), n.mul(emi, 2.4)), n.m("GREATER_THAN", emi, .004), gl, n.add(n.mul(emi, .4), .8)))
    elif kind in ("water", "pool"):
        tm = time_node(m); wn = n("ShaderNodeTexNoise", out=None, noise_dimensions="4D"); n.put(wn.inputs["Vector"], P); n.put(wn.inputs["W"], n.mul(tm, .030)); wn.inputs["Scale"].default_value = 5. if kind == "water" else 3.; wn.inputs["Detail"].default_value = 4.; wn.inputs["Roughness"].default_value = .6; a = wn.outputs[0]; c = col; s = n("ShaderNodeBsdfPrincipled", Base_Color=c, Roughness=n.add(.045, n.mul(emi, .5)), IOR=1.33, Normal=n.bump(a, .35 if kind == "water" else .16, .06), Specular_IOR_Level=.6)
    elif kind == "ice":                                                            # old glacier ice: cracks and bubbles under the skin, wind-packed snow on top, dirt bands
        geo = n("ShaderNodeNewGeometry", out=None); inc = geo.outputs["Incoming"]; a = n.noise(P, 3.2, 6., .62, .5); inn = n.v("SUBTRACT", P, n.sc(inc, .09)); wp = n.v("ADD", inn, n.sc(n.noise(P, 2.3, 3., .6, col=True), .35)); ck = n.mx(n.mr(n.vor(wp, 1.9, "DISTANCE_TO_EDGE"), .035, .0), n.mul(n.mr(n.vor(wp, 5.3, "DISTANCE_TO_EDGE"), .022, .0), .55)); cloudy = n.mr(n.noise(inn, 2.1, 4., .6), .40, .68)
        up = n("ShaderNodeSeparateXYZ", geo.outputs["Normal"], out=2); snow = n.mr(n.add(up, n.mul(n.sub(a, .5), .55)), .72, .88); band = n.mul(n.mr(n.noise(n.v("MULTIPLY", P, (.7, .7, 7.)), 1., 3.), .58, .70), n.sub(1., snow), .55); f = n("ShaderNodeLayerWeight", Blend=.35, out=1)
        c = n.mix(1., col, (.62, .84, .96), "MULTIPLY"); c = n.mix(n.mul(cloudy, .55), c, (.70, .86, .92)); c = n.mix(n.mul(ck, .75), c, (.93, .97, 1.)); c = n.mix(band, c, (.16, .17, .17)); c = n.mix(n.mul(f, .25), c, (.90, .97, 1.)); c = n.mix(snow, c, (.90, .91, .94))
        s = n("ShaderNodeBsdfPrincipled", Base_Color=c, Roughness=n.add(n.mix(snow, n.mr(a, .3, .7, .05, .34), .85), n.mul(band, .3)), IOR=1.31, Specular_IOR_Level=.6, Normal=n.bump(n.add(a, n.mul(ck, -.15)), .45, .08), Emission_Color=n.mix(1., col, (.30, .72, 1.), "MULTIPLY"), Emission_Strength=n.mul(n.sub(1., snow), .07))
    elif kind in ("cloud", "storm"):
        a = n.noise(P, 2.6, 6., .62); cf = cauli(n, P, 2.4); fl = n.prop("land_flash"); f = n("ShaderNodeLayerWeight", Blend=.5, out=1); inner = n.mul(emi, n.m("POWER", a, 1.5))
        s = n("ShaderNodeBsdfPrincipled", Base_Color=n.sc(col, .35) if kind == "storm" else col, Roughness=1., Specular_IOR_Level=0., Normal=n.bump(cf, .22 if kind == "storm" else .05, .22), Emission_Color=(.55, .50, 1., 1) if kind == "storm" else (1., .82, .66, 1), Emission_Strength=n.add(n.mul(inner, n.add(n.mul(fl, 11.), .45)), .0) if kind == "storm" else n.mul(f, .16))
    elif kind == "city":                                                           # col = (tone, kind of facade, number of the house), emi = 1 where windows are
        cs = n("ShaderNodeSeparateColor", col, out=None); tone, ty, hid = cs.outputs[0], cs.outputs[1], cs.outputs[2]; N_ = n("ShaderNodeTexCoord", out=1); nx = n.m("GREATER_THAN", n.m("ABSOLUTE", n("ShaderNodeSeparateXYZ", N_, out=0)), .5); top = n.m("GREATER_THAN", n("ShaderNodeSeparateXYZ", N_, out=2), .5); pz = n("ShaderNodeSeparateXYZ", P, out=None); z = pz.outputs[2]
        u = n.m("DIVIDE", n.add(n.mul(pz.outputs[1], nx), n.mul(pz.outputs[0], n.sub(1., nx))), CP); v = n.m("DIVIDE", z, CF); u = n.add(u, n.mul(0., hid)); cu, cv, fu, fv = n.m("FLOOR", u), n.m("FLOOR", v), n.m("FRACT", u), n.m("FRACT", v); glass = n.m("LESS_THAN", ty, .46); h1 = n.mul(hid, 917.)
        inside = lambda x, a, b: n.mul(n.m("GREATER_THAN", x, a), n.m("LESS_THAN", x, b)); wa = n.mul(inside(fu, .07, .93), n.m("GREATER_THAN", fv, .20)); wb = n.mul(inside(fu, .24, .76), inside(fv, .24, .80)); win = n.mul(n.add(n.mul(wa, glass), n.mul(wb, n.sub(1., glass))), n.sub(1., top), n.m("GREATER_THAN", emi, .5))
        w = n("ShaderNodeTexWhiteNoise", n("ShaderNodeCombineXYZ", n.add(cu, h1), cv, n.add(nx, h1)), out=None, noise_dimensions="3D"); fl = n("ShaderNodeTexWhiteNoise", n("ShaderNodeCombineXYZ", h1, cv, 3.), out=0, noise_dimensions="3D"); lit = n.mul(win, n.mx(n.m("POWER", n.mr(w.outputs[0], .62, 1., it="LINEAR"), 1.6), n.mul(n.m("GREATER_THAN", fl, .84), glass, .55))); hue = n("ShaderNodeSeparateColor", w.outputs[1], out=1)
        dirt = n.noise(P, 5., 4., .6); streak = n.noise(n.v("MULTIPLY", P, (30., 30., 1.5)), 1., 2.); wall = n.mix(tone, (.16, .115, .085), (.46, .415, .36)); wall = n.mix(n.m("GREATER_THAN", ty, .86), wall, (.055, .062, .075)); wall = n.mix(1., wall, n.ramp(n.add(n.mul(dirt, .5), n.mul(streak, .5)), (.3, .55), (.7, 1.2)), "MULTIPLY"); wall = n.mix(glass, wall, n.mix(tone, (.045, .05, .055), (.20, .20, .20))); roof = n.mix(dirt, (.030, .030, .032), (.17, .16, .15)); base = n.mix(top, wall, roof); base = n.mix(win, base, n.mix(tone, (.010, .016, .022), (.020, .030, .034)))
        geo = n("ShaderNodeNewGeometry", out=1); jit = n.v("ADD", geo, n.sc(n.v("SUBTRACT", w.outputs[1], (.5, .5, .5)), n.mul(win, .012))); street = n.mul(n.m("EXPONENT", n.mul(z, -9.)), n.sub(1., top), .34)
        s = n("ShaderNodeBsdfPrincipled", Base_Color=base, Roughness=n.mix(win, .78, n.mr(dirt, .3, .7, .04, .14)), Specular_IOR_Level=n.mix(win, .3, .9), IOR=1.5, Normal=n.v("NORMALIZE", jit), Emission_Color=n.mix(n.m("GREATER_THAN", lit, .01), (1., .30, .055), n.ramp(hue, (.0, (1., .40, .10)), (.60, (1., .56, .22)), (.90, (1., .74, .46)), (1., (.66, .82, 1.)))), Emission_Strength=n.mul(n.add(n.mul(lit, 1.55), n.mul(street, n.m("LESS_THAN", lit, .01))), gl))
    elif kind == "street":                                                         # asphalt, kerbs, lamps and tiny cars: white lights come, red lights go
        tm = time_node(m); pz = n("ShaderNodeSeparateXYZ", P, out=None); cars = []; road = 0.; lamp = 0.
        for a_, b_, k in ((pz.outputs[0], pz.outputs[1], 0), (pz.outputs[1], pz.outputs[0], 1)):
            q = n.add(n.m("DIVIDE", n.add(b_, HW), CS), .5); rid = n.m("FLOOR", q); e = n.mul(n.sub(n.m("FRACT", q), .5), CS); ae = n.m("ABSOLUTE", e); road = n.mx(road, n.mr(ae, .066, .060)); lp = n.m("ABSOLUTE", n.sub(n.m("FRACT", n.mul(a_, 6.5)), .5)); lamp = n.mx(lamp, n.mul(n.mr(lp, .075, .02), n.mr(n.m("ABSOLUTE", n.sub(ae, .070)), .012, .003)))
            for sg in (1., -1.):
                x = n.add(n.mul(a_, 14.), n.mul(tm, -.085*sg)); c = n.m("FLOOR", x); on = n("ShaderNodeTexWhiteNoise", n("ShaderNodeCombineXYZ", c, rid, sg*3.+k*7.), out=0, noise_dimensions="3D"); cars.append((sg, n.mul(n.m("GREATER_THAN", on, .42), n.mr(n.m("ABSOLUTE", n.sub(n.m("FRACT", x), .5)), .15, .06), n.mr(n.m("ABSOLUTE", n.sub(e, .028*sg)), .011, .004))))
        wh = n.mx(cars[0][1], cars[2][1]); rd = n.mx(cars[1][1], cars[3][1]); a = n.noise(P, 6., 4., .6); c = n.mix(1., n.mix(road, col, (.030, .031, .036)), n.ramp(a, (.3, .6), (.7, 1.3)), "MULTIPLY")
        em = n.v("ADD", n.v("ADD", n.sc((1., .80, .52), n.mul(wh, 2.6)), n.sc((1., .020, .004), n.mul(rd, 1.8))), n.v("ADD", n.sc((1., .52, .16), n.mul(lamp, 1.1)), n.sc((1., .34, .07), n.add(n.mul(road, .055), .018)))); s = n("ShaderNodeBsdfPrincipled", Base_Color=c, Roughness=n.mix(road, .85, .42), Emission_Color=em, Emission_Strength=gl)
    elif kind == "crystal":                                                        # amethyst: broken planes inside, clear tips, a dirty foot
        inc = n("ShaderNodeNewGeometry", out=None).outputs["Incoming"]; inn = n.v("SUBTRACT", P, n.sc(inc, .10)); v_ = n("ShaderNodeTexVoronoi", n.v("MULTIPLY", inn, (1., 1., .42)), Scale=5.5, out=None); cell = n("ShaderNodeSeparateColor", v_.outputs[1], out=0); crk = n.mr(n.vor(n.v("ADD", inn, n.sc(n.noise(P, 4., 2., col=True), .16)), 3.1, "DISTANCE_TO_EDGE"), .030, .0); f = n("ShaderNodeLayerWeight", Blend=.45, out=1); a = n.noise(P, 2.2, 5., .6); z = n("ShaderNodeSeparateXYZ", P, out=2); foot = n.mul(n.mr(n.add(z, n.mul(n.sub(a, .5), 1.1)), .75, .15), .92)
        c = n.mix(1., col, n.mix(cell, (.30, .30, .30), (1.5, 1.4, 1.35)), "MULTIPLY"); c = n.mix(n.mul(crk, .55), c, (.70, .60, .80)); c = n.mix(foot, c, (.040, .030, .026)); s = n("ShaderNodeBsdfPrincipled", Base_Color=c, Roughness=n.add(n.mr(a, .35, .7, .04, .26), n.mul(foot, .6)), IOR=1.55, Specular_IOR_Level=.7, Coat_Weight=.4, Coat_Roughness=.03, Normal=n.bump(a, .10, .05), Emission_Color=c, Emission_Strength=n.mul(n.add(n.mul(n.sub(1., f), n.m("POWER", cell, 2.), 1.25), .12), n.sub(1., foot), gl))
    elif kind == "fall":
        tm = time_node(m); q = n.v("ADD", n.v("MULTIPLY", P, (3.2, 3.2, .42)), n("ShaderNodeCombineXYZ", 0., 0., n.mul(tm, .055))); a = n.noise(q, 2.4, 5., .65); z = n("ShaderNodeSeparateXYZ", P, out=2); fo = n.mr(n.add(a, n.mul(n.mr(z, -1.6, .2), .20)), .45, .66); s = n("ShaderNodeBsdfPrincipled", Base_Color=n.mix(fo, col, (.78, .85, .88)), Roughness=n.mr(fo, 0., 1., .06, .7), IOR=1.33, Normal=n.bump(a, .5, .12))
    elif kind == "lava": return army.lava(.6)
    o = n("ShaderNodeOutputMaterial", out=None); n.put(o.inputs[0], s); return m
def time_node(m):
    """frame clock: king runs ... 1799, 1800, board goes on with 1, 2 ...: value = frame (king: frame - 1800)"""
    v = m.node_tree.nodes.new("ShaderNodeValue"); v.name = "BD_TIME"; return v.outputs[0]

def all_lands(which=None):
    import time; out = {}; t = time.time()
    for code in which or LIGHT+DARK:
        for var in "psf": A, Z, side = land(code, var); sides(A, Z, side, code); rim(A); me = A.mesh("BD_%s_%s" % (NAMES[code], var)); out[me.name] = me; print(me.name, len(me.polygons), "%.0fs" % (time.time()-t), flush=True)
    if not which:
        for code in "SO":
            for var in "pf":
                for s in ((51, 52) if var == "p" else (53,)): me = burned(code, var, s); out[me.name] = me; print(me.name, len(me.polygons), "%.0fs" % (time.time()-t), flush=True)
    return out
if __name__ == "__main__":
    import ctypes; k = ctypes.windll.kernel32; k.SetPriorityClass(k.GetCurrentProcess(), 0x4000); import ramgate; ramgate.enter(heavy=False)
    for o in list(bpy.data.objects): bpy.data.objects.remove(o)
    L = all_lands(); bpy.data.libraries.write(os.path.join(HERE, "cache", "lands.blend"), set(L.values()), fake_user=True, compress=False); print("LANDSIZE k faces:", ", ".join("%s %d" % (k[3:], len(m.polygons)//1000) for k, m in sorted(L.items(), key=lambda q: -len(q[1].polygons)))); print("LANDS", len(L), sum(len(m.polygons) for m in L.values()), "faces")
