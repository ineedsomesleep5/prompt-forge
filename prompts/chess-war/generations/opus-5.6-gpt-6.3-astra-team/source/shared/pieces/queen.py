"""QUEEN piece. Owner: queen. build(side, lod, name) -> one joined mesh object. side "w"/"b", base centred on the origin, z = 0, +Y forward.
King height = 1.0 -> queen 0.90 high, base diameter 0.40. lod 0 hero (<= 400k faces), 1 middle (<= 25k), 2 far (<= 1.5k).
Material slots = army.slots(): 0 stone, 1 inlay (gold / ember), 2 inside (unused on the whole piece).
Extra for the queen world: build(..., opened=0..1) spreads the eight points of the crown like a flower; mesh_data(lod, opened) = numpy geometry."""
import bpy, math, os, sys
import numpy as np
TAU = 2*math.pi

# ------------------------------------------------------------- noise (vectorised gradient noise)
def _h(ix, iy, iz, seed):
    h = (ix.astype(np.uint32)*np.uint32(374761393)+iy.astype(np.uint32)*np.uint32(668265263)+iz.astype(np.uint32)*np.uint32(2147483647)+np.uint32(seed*1274126177 & 0xffffffff))
    h = (h ^ (h >> np.uint32(13)))*np.uint32(1274126177); h ^= h >> np.uint32(16); h = h*np.uint32(2654435769); return ((h ^ (h >> np.uint32(15))) & np.uint32(0xffffff)).astype(np.float32)/0xffffff
def noise(p, seed=0):
    """value noise -1..1, p (n,3)"""
    i = np.floor(p).astype(np.int64); f = (p-i).astype(np.float32); u = f*f*f*(f*(f*6-15)+10); r = 0
    for a in (0, 1):
        for b in (0, 1):
            for c in (0, 1):
                r = r+_h(i[:, 0]+a, i[:, 1]+b, i[:, 2]+c, seed)*(u[:, 0] if a else 1-u[:, 0])*(u[:, 1] if b else 1-u[:, 1])*(u[:, 2] if c else 1-u[:, 2])
    return r*2-1
def fbm(p, o=4, seed=0): return sum(noise(p*2**k+k*17.3, seed+k)*.5**k for k in range(o))
def sm(a, b, x): t = np.clip((x-a)/(b-a), 0, 1); return t*t*(3-2*t)

# ------------------------------------------------------------- the turned profile: (r, z, metal?)
def _bead(r, z0, z1, bulge, m=0, n=22): a = np.linspace(0, math.pi, n); return [(r+bulge*math.sin(t), (z0+z1)/2-(z1-z0)/2*math.cos(t), m) for t in a]
def _curve(pts, m=0, n=60):
    p = np.array(pts, float); t = np.r_[0, np.cumsum(np.hypot(*np.diff(p, axis=0).T))]; d = np.gradient(p, t, axis=0); q = np.linspace(0, t[-1], n); k = np.clip(np.searchsorted(t, q, "right")-1, 0, len(t)-2); h = (t[k+1]-t[k])[:, None]; u = ((q-t[k])[:, None])/h
    y = (2*u**3-3*u*u+1)*p[k]+(u**3-2*u*u+u)*h*d[k]+(-2*u**3+3*u*u)*p[k+1]+(u**3-u*u)*h*d[k+1]; return [(a, b, m) for a, b in y]
def _fallback():
    """only used while army.py cannot be imported"""
    return ([(0, 0, 0), (.10, 0, 0), (.186, 0, 0)]+_bead(.188, .001, .036, .012)+[(.185, .0385, 0)]+_bead(.1815, .040, .047, .0035, 1, 12)+_curve([(.180, .0485), (.176, .062), (.160, .080), (.136, .094), (.127, .099)])
            + _bead(.127, .101, .122, .012)+_bead(.118, .1235, .1300, .0035, 1, 12)+_bead(.110, .1315, .144, .0075)+_curve([(.105, .146), (.086, .180), (.071, .230), (.0600, .300), (.0530, .380), (.0500, .460), (.0520, .520), (.0570, .546)], n=110)
            + _bead(.0585, .548, .5550, .0038, 1, 12)+_curve([(.0595, .5565), (.068, .562), (.084, .568), (.0985, .5745)], n=26)+_bead(.0990, .5760, .5900, .0065)+_curve([(.0975, .5915), (.082, .597), (.069, .6045)], n=22))
def _army():
    d = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    if d not in sys.path: sys.path.insert(0, d)
    import army; return army
def foot_and_collar():
    """the common foot, stem and double collar of the whole set (army.py); ends at the neck, z = NECK"""
    try:
        army = _army(); p = army.base(.20, .0530, .470); p.curve(.0530, .500, .0545, .545, .0600, .5700); army.collar(p, .0640, .1060, .5700); P, M = p.flat(4)
        return [(r, z, m) for (r, z), m in zip(P, np.r_[M[0], M])]
    except Exception as e: print("QUEEN piece: common profile not usable:", repr(e)[:160]); return _fallback()
def body_profile():
    p = foot_and_collar(); r0, z0 = p[-1][:2]
    p += _curve([(r0-.0040, z0+.001), (.0585, z0+.010), (.0570, z0+.026), (.0610, .682), (.0700, .712), (.0800, .734), (.0880, .748)], n=80)
    p += _bead(.0885, .7490, .7580, .0050, 1, 14)+_curve([(.0830, .7595), (.0790, .772), (.066, .790), (.046, .806), (.026, .8165), (.0165, .8200)], n=50)
    p += _bead(.0150, .8210, .8285, .0050, 1, 12); c, R = .8668, .0332; a0 = math.asin(.0140/R)
    p += [(R*math.sin(t), c+R*-math.cos(t), 1) for t in np.linspace(a0, math.pi, 40)]
    return p
def rows(lod):
    p = np.array(body_profile()); keep = np.r_[True, np.hypot(*np.diff(p[:, :2], axis=0).T) > 1e-6]; p = p[keep]; tol, gap = ((3e-5, .0042), (7e-4, .05), (3.8e-3, 1.))[lod]
    def rdp(a, b):
        if b <= a+1: return []
        d = p[b, :2]-p[a, :2]; L = np.hypot(*d)+1e-12; q = p[a+1:b, :2]-p[a, :2]; e = np.abs(q[:, 0]*d[1]-q[:, 1]*d[0])/L; k = int(e.argmax()); k += a+1
        return rdp(a, k)+[k]+rdp(k, b) if e.max() > tol else []
    i = [0]+rdp(0, len(p)-1)+[len(p)-1]; out = [p[0]]
    for a, b in zip(i, i[1:]):
        n = max(1, int(math.ceil(np.hypot(*(p[b, :2]-p[a, :2]))/gap)))
        for k in range(1, n+1):
            if n == 1: out.append(p[b])
            else: s = a+(b-a)*k/n; j = min(int(s), len(p)-2); out.append(p[j]+(p[j+1]-p[j])*(s-j))
    return np.array(out)

# ------------------------------------------------------------- the crown: eight points = the eight roads of a queen
Z0, ZV, ZT = .7520, .7830, .8340                     # foot of the wall, valley, tip
def _wall(z): return .0880+.0300*sm(0, 1, (z-Z0)/(ZT-Z0))**1.0*((z-Z0)/(ZT-Z0)).clip(0, 1)**.35     # flares out like a cup
def crown_grid(nt, ns, opened=0., detail=True):
    """closed thin shell; returns points (rows, nt, 3)"""
    th = np.arange(nt)/nt*TAU; w = (.5+.5*np.cos(8*th)); w = w**1.35; top = ZV+(ZT-ZV)*w
    s = np.linspace(0, 1, ns); tk = .0062*(1-.45*s)                                          # wall thickness, thinner on top
    out = []
    for side in (1, -1):
        for k in (range(ns) if side == 1 else range(ns-1, -1, -1)):
            z = Z0+(top-Z0)*s[k]; r = _wall(z)+side*tk[k]*(1 if k < ns-1 else .45)*.5
            if side == 1 and detail: r = r+.0016*np.cos(8*th)*np.sin(math.pi*min(1, s[k]*1.02))+.0011*np.exp(-((((th*8/TAU+.5) % 1)-.5)/.045)**2)*sm(0, .15, s[k])*(1-sm(.8, 1, s[k]))
            out.append(np.stack([r, z+(0 if k < ns-1 else .0006), np.full(nt, s[k])], 1))
    P = np.array(out); r, z = P[..., 0], P[..., 1]
    if opened: r, z = _open(r, z, opened)
    return np.stack([r*np.cos(th), r*np.sin(th), z], 2), th
def _open(r, z, o):
    """bend the wall outwards: arc of growing angle, length preserved"""
    h = np.maximum(z-Z0, 0); L = ZT-Z0; a = o*1.75; k = a/L; d = r-_wall(z); ang = k*h                           # angle at height h
    lean = .30                                                                                                  # the cup already leans out
    R = np.where(h > 0, .0880+(np.cos(lean*(1-0))-np.cos(ang+lean))/k, r); Z = Z0+(np.sin(ang+lean)-math.sin(lean))/k
    R, Z = R+d*np.cos(ang+lean), Z-d*np.sin(ang+lean); b = min(1, o/.12)                                          # blend from the resting shape
    return r+(R-r)*b, z+(Z-z)*b
def tips(opened=0.):
    """8 pearls: (r, z)"""
    z = np.array([ZT+.0005]); r = _wall(z)
    if opened: r, z = _open(r, z, opened)
    return float(r[0]), float(z[0])

def _grid(P, close_top=False):
    m, n = P.shape[:2]; a, b = np.meshgrid(np.arange(m-1), np.arange(n), indexing="ij"); a, b = a.ravel(), b.ravel(); c = (b+1) % n
    return np.stack([a*n+b, a*n+c, (a+1)*n+c, (a+1)*n+b], 1)
def _ball(n, m, R, c):
    t = np.linspace(1e-3, math.pi-1e-3, m); a = np.arange(n)/n*TAU
    return np.stack([R*np.sin(t)[:, None]*np.cos(a)+c[0], R*np.sin(t)[:, None]*np.sin(a)+c[1], -R*np.cos(t)[:, None]*np.ones(n)+c[2]], 2)

def mesh_data(lod=0, opened=0.):
    nt = (640, 96, 24)[lod]; pr = rows(lod); th = np.arange(nt)/nt*TAU; r = np.repeat(pr[:, 0, None], nt, 1); z = np.repeat(pr[:, 1, None], nt, 1); T = np.repeat(th[None], len(pr), 0)
    if lod < 2:
        g = sm(.056, .064, z)*(1-sm(.092, .102, z)); lob = np.abs(np.cos(16*T))**.6; r = r+g*(.0040*lob-.0026)                                      # gadroons on the big round
        g = sm(.640, .668, z)*(1-sm(.722, .744, z))*(z < .75); lob = np.abs(np.cos(8*T))**.7; r = r+g*(.0040*lob-.0024)                                 # petals on the head
    if lod == 0:
        q = np.stack([r*np.cos(T), r*np.sin(T), z], 2).reshape(-1, 3); st = (pr[:, 2] < .5)[:, None]
        f = fbm(q*np.array([90, 90, 260]), 2, 5).reshape(r.shape); r = r-st*(1-sm(.030, .12, z))*(z > .0005)*np.abs(f)*.0011*(z < .2)                  # chisel marks near the base
        k = np.zeros(len(pr)); d = np.diff(pr[:, :2], axis=0); a = np.unwrap(np.arctan2(d[:, 1], d[:, 0])); k[1:-1] = np.diff(a)/(np.hypot(*d[1:].T)+np.hypot(*d[:-1].T))*2; k = np.convolve(k, np.ones(7)/7, "same")
        ed = sm(60, 260, k)[:, None]*st*(z > .002); c = fbm(q*34, 3, 9).reshape(r.shape); r = r-ed*sm(.52, .80, c)*.0055-ed*np.abs(f)*.0006            # chips on the sharp edges, a little wear everywhere
    V = [np.stack([r*np.cos(T), r*np.sin(T), z], 2)]; F = [_grid(V[0])]; M = [np.repeat((pr[1:, 2]+pr[:-1, 2])/2 > .5, nt)]; off = V[0].shape[0]*nt
    ns = (26, 7, 3)[lod]; C, _ = crown_grid(nt, ns, opened, lod < 2); V.append(C); F.append(_grid(C)+off); M.append(np.zeros(len(F[-1]), bool)); off += C.shape[0]*nt
    R, Z = tips(opened); n, m = ((40, 22), (10, 7), (4, 3))[lod]
    for i in range(8):
        a = i*TAU/8; B = _ball(n, m, .0118, (R*math.cos(a), R*math.sin(a), Z+.0075)); V.append(B); F.append(_grid(B)+off); M.append(np.ones(len(F[-1]), bool)); off += n*m
    V = np.concatenate([v.reshape(-1, 3) for v in V]); F = np.concatenate(F); M = np.concatenate(M)
    a = np.pi/2; V = np.stack([V[:, 1]*-1, V[:, 0], V[:, 2]], 1)                      # first point of the crown looks along +Y
    return V.astype(np.float32), F.astype(np.int32), M

def materials(side, lod):
    """(stone, inlay) from shared/army.py; simple stand-ins while army.py is missing"""
    d = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, d) if d not in sys.path else None
    try: return _army().slots(side, lod)
    except Exception as e: print("QUEEN piece: army.py not usable yet:", repr(e)[:120]); stone = None
    def mk(name, **k):
        m = bpy.data.materials.get(name)
        if m: return m
        m = bpy.data.materials.new(name); m.use_nodes = True; b = m.node_tree.nodes["Principled BSDF"]
        for a, v in k.items(): b.inputs[a].default_value = v
        return m
    inlay = mk("QNP_gold", **{"Base Color": (1., .62, .22, 1), "Metallic": 1., "Roughness": .16}) if side == "w" else mk("QNP_ember", **{"Base Color": (.02, .008, .004, 1), "Emission Color": (1., .22, .03, 1), "Emission Strength": 3., "Roughness": .3})
    if stone is None: stone = mk("QNP_marble", **{"Base Color": (.80, .78, .75, 1), "Roughness": .14}) if side == "w" else mk("QNP_obsidian", **{"Base Color": (.012, .010, .010, 1), "Roughness": .06})
    return [stone, inlay, inlay]

def to_mesh(name, V, F, M):
    me = bpy.data.meshes.new(name); me.vertices.add(len(V)); me.loops.add(F.size); me.polygons.add(len(F)); me.vertices.foreach_set("co", V.ravel()); me.loops.foreach_set("vertex_index", F.ravel())
    me.polygons.foreach_set("loop_start", np.arange(0, F.size, 4, dtype=np.int32)); me.polygons.foreach_set("material_index", M.astype(np.int32)); me.update(calc_edges=True); me.validate(); me.shade_smooth()
    try: me.set_sharp_from_angle(angle=math.radians(48))
    except Exception: pass
    return me
_cache = {}
def build(side="w", lod=0, name=None, opened=0.):
    V, F, M = _cache.setdefault((lod, round(opened, 4)), None) or mesh_data(lod, opened); _cache[(lod, round(opened, 4))] = (V, F, M)
    name = name or "QNP_queen_%s%d" % (side, lod); me = to_mesh(name, V, F, M)
    for m in materials(side, lod): me.materials.append(m)
    o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); return o
