r"""THE GOLDEN FRAME of the whole film. Owner: hall. Baroque carving: acanthus, scrolls, shells, beads, egg-and-dart, burnished gold leaf on red bole.

    import sys; sys.path.append(r"D:\Blender Videos\museum\shared"); import frame
    ob = frame.build(w, h, lod=0, name="FRAME", collection=None, back=False, width=None, seed=0, material=None)
        w, h   = size of the OPENING (the picture) in your units; any proportion.
        width  = width of the carved moulding, default 0.175*min(w, h).  depth = about 0.5*width towards the viewer, 0.30*width behind the picture plane.
        Local axes: opening in the XY plane, centre = origin, +Y is up in the picture, +Z looks at the viewer (same as the root empty of gate.add_gate,
        so rim=None there, and parent this object to the gate's root).
        lod 0  hero, 1.0-1.6 M triangles (fills the picture)     lod 1  about 130 k (a third of the picture)     lod 2  about 9 k (small, by the hundred)
        back=True closes the frame behind (wood) so it can fly and turn.
    frame.mesh(w, h, lod=0, name="FRAME", back=False, ...) -> only the mesh (instance it yourself).
    frame.fragments(n=8, size=.3, seed=0, lod=0, prefix="FRAG") -> list of n mesh datablocks: broken pieces of carving with raw gesso and wood on the broken side
    frame.flakes(n=12, size=.05, seed=0, prefix="LEAF") -> list of n mesh datablocks: crumpled sheets of gold leaf      (material: leaf_material)
    frame.gold_material(), frame.leaf_material(), frame.wood_material(), frame.gesso_material(): shared by name, made once per .blend
Attributes on the mesh, if you make your own material: "cav" (0 = ridge, worn, bright ... 1 = deep hollow, dust and red bole).
"""
import bpy, math, os, sys
import numpy as np

# ------------------------------------------------------------------ small mesh kit (numpy): a part = (verts Nx3, quads Mx4, cav N)
def _grid(nu, nv):
    i = np.arange(nu*nv).reshape(nu, nv); return np.stack([i[:-1, :-1], i[1:, :-1], i[1:, 1:], i[:-1, 1:]], -1).reshape(-1, 4)
def _cat(parts):
    V, F, C, n = [], [], [], 0
    for v, f, c in parts: V.append(v); F.append(f+n); C.append(c); n += len(v)
    return np.concatenate(V), np.concatenate(F), np.concatenate(C)
def _tr(p, loc=(0, 0, 0), rot=0., s=1., mirror=False, tilt=0.):
    """place a part that lies in the XY plane: mirror y, tilt about y (nose up), turn about z, scale, move"""
    v, f, c = p; v = v*(np.array(s) if np.ndim(s) else s)
    if mirror: v = v*np.array([1, -1, 1]); f = f[:, ::-1]
    if tilt: ct, st = math.cos(tilt), math.sin(tilt); v = np.stack([v[:, 0]*ct-v[:, 2]*st, v[:, 1], v[:, 0]*st+v[:, 2]*ct], 1)
    cr, sr = math.cos(rot), math.sin(rot); v = np.stack([v[:, 0]*cr-v[:, 1]*sr, v[:, 0]*sr+v[:, 1]*cr, v[:, 2]], 1); return v+np.array(loc), f, c
def _sm(x, a, b): t = np.clip((x-a)/(b-a), 0, 1); return t*t*(3-2*t)

Q = {0: (15, 13), 1: (7, 7), 2: (4, 3)}
def _lobe(L, W, bend, lod, fingers=3, skirt=.10):
    """one carved finger-lobe of an acanthus leaf: starts at the origin, runs along +x and bends sideways by `bend` rad; convex, grooved, notched edge"""
    nu, nv = Q[lod]; nv += 2; u = np.linspace(0, 1, nu)[:, None]; v = np.linspace(-1, 1, nv-2)[None]; v = np.concatenate([v[:, :1], v, v[:, -1:]], 1); edge = np.zeros_like(v); edge[:, 0] = edge[:, -1] = 1
    a = bend*u; cx = L*(np.sin(a)/bend if abs(bend) > 1e-3 else u); cy = L*((1-np.cos(a))/bend if abs(bend) > 1e-3 else 0*u)
    w = W*np.sin(np.pi*np.clip(u, 0, 1)**.62*.985+.02)**.75
    if lod < 2: w = w*(1-.30*(.5-.5*np.cos(2*np.pi*fingers*u))**2*_sm(u, .15, .5))
    y = v*w*(1-.06*edge); z = W*(.62*np.sqrt(np.clip(1-np.abs(v)**2.2, 0, 1))*np.sin(np.pi*(u*.86+.07))**.6)
    if lod < 2: z = z-W*(.26*np.exp(-(v/.13)**2)+.12*np.exp(-((np.abs(v)-.52)/.10)**2))*np.sin(np.pi*u)**.5
    cav = np.clip(1-z/(W*.55), 0, 1)*.8+.0*u; z = z-edge*skirt*L*.6; cav = np.maximum(cav, edge*np.ones_like(u))
    V = np.stack([cx-np.sin(a)*y, cy+np.cos(a)*y, z+0*y], -1).reshape(-1, 3); return V, _grid(nu, nv), np.broadcast_to(cav, (nu, nv)).reshape(-1).copy()
def _bend(p, L, prof, cup=.0):
    """bend a flat part along x: prof(t) = angle of the centre line (rad) at t = x/L"""
    v, f, c = p; t = np.linspace(-.3, 1.3, 400); a = prof(t); dx = L*(t[1]-t[0]); X = np.cumsum(np.cos(a))*dx; Z = np.cumsum(np.sin(a))*dx; k = np.searchsorted(t, 0); X -= X[k]; Z -= Z[k]
    q = v[:, 0]/L; A = np.interp(q, t, a); z = v[:, 2]+cup*v[:, 1]**2/L; return np.stack([np.interp(q, t, X)-np.sin(A)*z, v[:, 1], np.interp(q, t, Z)+np.cos(A)*z], 1), f, c
def leaf(L=1., W=.42, n=6, lod=0, curl=2.2, rise=.55, seed=0):
    """an acanthus leaf along +x, base at the origin, tip curling back over itself"""
    r = np.random.default_rng(seed); parts = []; n = {0: n, 1: max(3, n-2), 2: 2}[lod]
    for k in range(n):
        t = .04+.80*k/n; e = math.sin(math.pi*(.20+.74*t))**.8; ll = W*1.18*e*(1+r.uniform(-.06, .06)); ang = math.radians(74-46*t); ww = L/n*(.62 if lod else .66)*(1.05-.35*t)
        for s in (0, 1):
            p = _lobe(ll, ww, -.75, lod); parts.append(_tr(p, (L*t, 0, .012*L*k/n+(.004*L if s else 0)), ang, 1, tilt=.14) if not s else _tr(_tr(p, (0, 0, 0), ang, 1, tilt=.14), (L*t, 0, .012*L*k/n+.004*L), 0, 1, mirror=True))
    parts.append(_tr(_lobe(L*.30, W*.20, .001, lod), (L*.76, 0, .02*L)))                                              # tip
    nu, nv = Q[lod]; nu *= 2; u = np.linspace(0, 1, nu)[:, None]; v = np.linspace(-1, 1, nv)[None]; ww = W*.105*(1-.72*u); z = ww*1.25*np.sqrt(np.clip(1-v*v, 0, 1))+.02*L-ww*.55*np.exp(-(v/.25)**2)*(lod < 2)
    parts.append((np.stack([np.broadcast_to(L*.94*u, z.shape), v*ww, z], -1).reshape(-1, 3), _grid(nu, nv), np.broadcast_to(np.clip(np.abs(v)**3, 0, 1), z.shape).reshape(-1).copy()))  # midrib
    return _bend(_cat(parts), L, lambda t: rise*(1-_sm(t, 0, .6))-curl*_sm(t, .52, 1.08), cup=-.55)
def scroll(R=1., turns=2.1, lod=0, tail=.9, thick=.30):
    """volute: a tail that rolls up into a spiral with an eye; the centre of the eye is the origin, the tail leaves along -x"""
    nu, nv = {0: (90, 15), 1: (36, 7), 2: (16, 4)}[lod]; T = turns*2*math.pi; th = np.linspace(-tail, T, nu); r = R*np.exp(-.21*np.maximum(th, 0)); a = th+math.pi/2
    x, y = r*np.cos(a), r*np.sin(a); m = th < 0; x[m], y[m] = R*th[m]*1.15, R*(1-.28*th[m]**2); u = np.linspace(0, 1, nu); w = R*thick*(1-.80*np.clip(th/T, 0, 1))*_sm(u, -.12, .16)
    dx, dy = np.gradient(x), np.gradient(y); l = np.hypot(dx, dy)+1e-9; nx, ny = -dy/l, dx/l; v = np.linspace(-1, 1, nv)[None]; rise = R*.42*np.clip(th/T, 0, 1)[:, None]**1.3
    z = w[:, None]*1.15*np.sqrt(np.clip(1-np.abs(v)**3, 0, 1))-w[:, None]*.62*np.exp(-(v/.42)**4)*(lod < 2)+rise; z = np.where(np.abs(v) > .999, -.10*R, z)
    V = np.stack([x[:, None]+nx[:, None]*v*w[:, None], y[:, None]+ny[:, None]*v*w[:, None], z], -1).reshape(-1, 3); c = np.clip(np.exp(-(v/.42)**4)*.75+np.abs(v)**8, 0, 1)*np.ones((nu, 1)); e = ball(R*.17, lod, 1.1)
    return _cat([(V, _grid(nu, nv), c.reshape(-1)), _tr(e, (0, 0, R*.40))])
def ball(r=1., lod=0, sz=1.):
    nu, nv = {0: (9, 16), 1: (5, 8), 2: (3, 5)}[lod]; u = np.linspace(0, math.pi*.58, nu)[:, None]; v = np.linspace(0, 2*math.pi, nv+1)[None]; o = np.ones_like(v)
    return np.stack([r*np.sin(u)*np.cos(v), r*np.sin(u)*np.sin(v), r*sz*np.cos(u)*o], -1).reshape(-1, 3), _grid(nu, nv+1), (np.clip(1.15-np.cos(u)*1.3, 0, 1)*o).reshape(-1)
def shell(R=1., ribs=11, lod=0, span=2.15):
    """scallop shell: hinge at the origin, opens towards +y"""
    nu, nv = {0: (26, ribs*10+1), 1: (10, ribs*4+1), 2: (4, ribs+1)}[lod]; u = np.linspace(0, 1, nu)[:, None]; q = np.linspace(-1, 1, nv)[None]; a = q*span; rib = np.abs(np.cos(np.pi*ribs*(q+1)/2))
    rm = R*(1-.30*np.abs(q)**2.2)*(1+.075*rib); r = rm*(.10+.90*u); z = R*(.50*np.sin(np.pi*(.10+.74*u))**.8+.10*(rib-.4)*u**.7+.10*_sm(u, .86, 1)); z = np.where(u > .999, z-.10*R, z)
    V = np.stack([r*np.sin(a), r*np.cos(a), z], -1).reshape(-1, 3); c = np.clip((1-rib)*1.1*u**.4+.35*(1-u), 0, 1); return V, _grid(nu, nv), np.broadcast_to(c, (nu, nv)).reshape(-1).copy()
def egg(r=1., lod=0):
    """egg with its raised lip, egg-and-dart unit, length 2.3 r along x"""
    e = _tr(ball(r*.66, lod, .95), s=(1, 1.35, 1));
    if lod == 2: return e
    nu, nv = {0: (26, 7), 1: (12, 4)}[lod]; a = np.linspace(-math.pi*1.02, .02*math.pi, nu)[:, None]; v = np.linspace(-1, 1, nv)[None]; w = r*.13; rr = r*.92+v*w; z = w*1.7*np.sqrt(1-v*v*.96)-.02
    lip = np.stack([rr*np.cos(a), 1.22*rr*np.sin(a)+.10*r, z*np.ones_like(a)], -1).reshape(-1, 3), _grid(nu, nv), np.broadcast_to(np.abs(v)**3*.8, (nu, nv)).reshape(-1).copy()
    d = _tr(ball(r*.17, 1, 1.), (r*1.15, -.15*r, 0), s=(1, 4.6, 1.4)); return _cat([e, lip, d])

# ------------------------------------------------------------------ the frame
PROF = [(0, -.10), (0, .10), (.012, .135), (.030, .15), (.078, .15), (.090, .13), (.100, .06), (.125, .015), (.165, .00), (.205, .04), (.232, .14), (.240, .24), (.262, .255), (.275, .24), (.300, .33), (.350, .52), (.420, .66), (.500, .72), (.580, .69), (.655, .57), (.705, .42), (.722, .33), (.735, .33), (.750, .36), (.765, .33), (.775, .24), (.800, .20), (.965, .26), (.985, .24), (1., .17), (1., -.10), (.955, -.30), (.90, -.72)]   # (across / width, height / depth)
def _z(c): return np.interp(c, [p[0] for p in PROF[1:-3]], [p[1] for p in PROF[1:-3]])
def _parts(w, h, W, lod, seed):
    """everything in one list of parts, in frame coordinates"""
    r = np.random.default_rng(seed); D = .42*W; out = []; g = {}
    def G(k, f):
        if k not in g: g[k] = f()
        return g[k]
    # moulding, mitred, with small irregularities of the hand
    P = np.array(PROF); nseg = {0: 160, 1: 30, 2: 1}[lod]; kk = [k for k in range(len(P)) if lod < 2 or k in (1, 5, 8, 12, 17, 21, 26, 29, 30, 32)]; P = P[kk]
    for s in range(4):
        half, other = ((w, h) if s % 2 == 0 else (h, w)); t = np.linspace(-1, 1, nseg+1)[:, None]; c = P[None, :, 0]*W; x = t*(half/2+c); y = -(other/2+c)+0*t; z = P[None, :, 1]*D+0*t
        if lod < 2: z = z+.006*D*(np.sin(x/W*9+s)+np.sin(x/W*23+2*s))*(P[None, :, 1] > 0)
        cav = np.interp(P[None, :, 0], [0, .05, .11, .16, .22, .25, .32, .5, .68, .75, .80, .88, .98, 1], [.4, .3, .8, 1, .8, .5, .55, .35, .6, .5, .95, .8, .2, .4])+0*t; a = s*math.pi/2
        v = np.stack([x, y, z], -1).reshape(-1, 3); out.append(_tr((v, _grid(nseg+1, P.shape[0])[:, ::-1], cav.reshape(-1)), rot=a))
        def put(p, along, across, dz=0., rot=0., mirror=False, sc=1., tilt=0.): q = _tr(p, (along, -(other/2+across*W), (_z(across)+dz)*D), rot, sc, mirror, tilt); out.append(_tr(q, rot=a))
        full = half+2*W
        # beads on the sight edge, eggs on the outer edge
        if lod < 2:
            step = .058*W; n = int((half+.09*W)/step); xs = np.linspace(-(half+.09*W)/2, (half+.09*W)/2, n+1); b = G("bead", lambda: ball(.026*W, 1 if lod == 0 else 2, 1.15)); X = np.repeat(xs, len(b[0]))
            B = np.tile(b[0], (n+1, 1)); B[:, 0] += X; B[:, 1] -= other/2+.054*W; B[:, 2] += .15*D; F = np.concatenate([b[1]+k*len(b[0]) for k in range(n+1)]); out.append(_tr((B, F, np.tile(b[2], n+1)), rot=a))
        e = G("egg", lambda: egg(.072*W, lod if lod else 0)); st = .172*W*(1 if lod < 2 else 2); L = half+1.72*W; n = max(2, int(L/st)); xs = np.linspace(-L/2, L/2, n+1)
        for x in xs: put(e, x, .885, -.02, 0, False)
        # running acanthus: scroll, leaf, scroll, leaf, mirrored from the middle
        run = (half+.62*W)/2-1.02*W-.55*W; unit = 1.06*W; n = max(1, int(round(run/unit))); u = run/n; sc = min(1.12, max(.8, u/unit))
        for side in (0, 1):
            m = -1 if side else 1; R = 0. if not side else math.pi
            def pp(p, x, c, dz, rot, mir, s): put(p, m*x, c, dz, rot if not side else math.pi-rot, mir != bool(side), s)
            for k in range(n):
                x = .60*W+u*(k+.5); up = k % 2; S = -1 if up else 1; cy = .49+.055*S;
                pp(G("scr", lambda: scroll(.185*W, 2.0, lod, 1.7, .32)), x, cy, .02, 0, bool(up), sc)
                pp(G("lfA%d" % (k % 3), lambda: leaf(.66*W, .30*W, 6, lod, 2.3, .62, k)), x-.40*u, .49-.09*S, .02, S*-.42, False, sc)
                pp(G("lfB%d" % (k % 2), lambda: leaf(.40*W, .19*W, 5, lod, 2.1, .7, k+7)), x-.02*u, .49-.14*S, -.05, S*.55, True, sc)
                if lod < 2:
                    pp(G("lfC", lambda: leaf(.26*W, .13*W, 4, lod, 2.0, .8, 11)), x+.20*u, .49+.17*S, -.12, S*1.25, False, sc); pp(G("lfC", None), x-.22*u, .49+.18*S, -.12, S*2.1, True, sc)
        # middle: a shell between two scrolls, a little crown over the outer edge
        big = 1.25 if s == 2 else 1.
        put(G("shell", lambda: shell(.36*W, 11, lod)), 0, .50, .15, math.pi, False, big, .0)
        for sd in (0, 1):
            m = -1 if sd else 1; put(G("scrM", lambda: scroll(.17*W, 2.1, lod, 1.2, .34)), m*.40*W*big, .62, .10, math.pi if not sd else 0, not sd, big)
            put(G("lfM", lambda: leaf(.62*W, .28*W, 6, lod, 2.2, .7, 3)), m*.20*W, .46, .1, .28 if not sd else math.pi-.28, sd == 1, big); put(G("lfN", lambda: leaf(.46*W, .20*W, 5, lod, 2.4, .9, 5)), m*.13*W, .74, .12, -.95 if not sd else math.pi+.95, sd == 1, big)
        put(G("lfN", None), 0, .28, .15, math.pi/2, False, .85); put(G("ballM", lambda: ball(.085*W, lod, 1.1)), 0, .50, .75, 0, False, big)
        # corner (at the +x end of each side): leaves along the mitre and both sides, scrolls, a shell on top
        cx = half/2; cc = .50
        def corner(p, along, across, dz, rot, mir, s=1.): q = _tr(p, (cx+along*W, -(other/2+across*W), (.70+dz)*D), rot, s, mir); out.append(_tr(q, rot=a))
        dg = -math.pi/4; corner(G("lfK", lambda: leaf(.92*W, .44*W, 7, lod, 2.3, .55, 21)), .42, .42, .12, dg, False)
        for sg in (1, -1):
            corner(G("lfL", lambda: leaf(.88*W, .36*W, 7, lod, 2.2, .5, 22)), .46, .46, .02, dg+sg*2.30, sg < 0); corner(G("lfP", lambda: leaf(.60*W, .27*W, 6, lod, 2.3, .8, 23)), .50, .50, .05, dg+sg*.92, sg < 0)
            corner(G("scrK", lambda: scroll(.17*W, 2.1, lod, 1.3, .34)), .50+.30*(1 if sg > 0 else -.42), .50+.30*(-.42 if sg > 0 else 1), .18, dg+sg*1.9, sg > 0)
        corner(G("lfN", None), .46, .46, .25, dg+math.pi, False, .9); corner(G("shK", lambda: shell(.27*W, 9, lod)), .50, .50, .35, dg-math.pi/2, False); corner(G("ballM", None), .50, .50, .90, 0, False, .8)
    return out
def _to_mesh(name, v, f, c, mats, mi=None, smooth=True):
    me = bpy.data.meshes.new(name); n, m = len(v), len(f); me.vertices.add(n); me.vertices.foreach_set("co", np.asarray(v, np.float32).ravel()); me.loops.add(m*4); me.loops.foreach_set("vertex_index", np.asarray(f, np.int32).ravel())
    me.polygons.add(m); me.polygons.foreach_set("loop_start", np.arange(0, m*4, 4, dtype=np.int32)); me.polygons.foreach_set("use_smooth", np.full(m, smooth))
    if mi is not None: me.polygons.foreach_set("material_index", np.asarray(mi, np.int32))
    me.attributes.new("cav", "FLOAT", "POINT").data.foreach_set("value", np.asarray(c, np.float32))
    for x in mats: me.materials.append(x)
    me.update(calc_edges=True); return me
def mesh(w=1., h=1.25, lod=0, name="FRAME", back=False, width=None, seed=0, material=None):
    W = width or .175*min(w, h); v, f, c = _cat(_parts(w, h, W, lod, seed)); mi = np.zeros(len(f), int); D = .42*W
    if back:                                                                        # wooden back ring
        a, b = (w/2, h/2), (w/2+.90*W, h/2+.90*W); z = -.72*D; q = np.array([(-a[0], -a[1], z), (a[0], -a[1], z), (a[0], a[1], z), (-a[0], a[1], z), (-b[0], -b[1], z), (b[0], -b[1], z), (b[0], b[1], z), (-b[0], b[1], z), (-a[0], -a[1], -.1*D), (a[0], -a[1], -.1*D), (a[0], a[1], -.1*D), (-a[0], a[1], -.1*D)])
        n = len(v); fb = [(i, 4+i, 4+(i+1) % 4, (i+1) % 4) for i in range(4)]+[(8+i, i, (i+1) % 4, 8+(i+1) % 4) for i in range(4)]; v = np.concatenate([v, q]); f = np.concatenate([f, np.array(fb)+n]); c = np.concatenate([c, np.ones(12)]); mi = np.concatenate([mi, np.ones(8, int)])
    me = _to_mesh(name, v, f, c, [material or gold_material(), wood_material()], mi); me["frame_opening"] = (w, h); me["frame_width"] = W; return me
def build(w=1., h=1.25, lod=0, name="FRAME", collection=None, back=False, width=None, seed=0, material=None):
    o = bpy.data.objects.new(name, mesh(w, h, lod, name, back, width, seed, material)); (collection or bpy.context.scene.collection).objects.link(o); return o

def fragments(n=8, size=.3, seed=0, lod=0, prefix="FRAG"):
    """broken pieces of the carving: leaf, scroll, shell, lengths of moulding, each on a lump of gesso and wood"""
    r = np.random.default_rng(seed+99); L = []
    for k in range(n):
        kind = k % 4; s = size*r.uniform(.6, 1.2)
        p = [lambda: _tr(leaf(1., .45, 6, lod, 2.2, .5, k), (-.45, 0, .08)), lambda: _tr(scroll(.42, 2.1, lod, 1.2), (.1, 0, .05)), lambda: _tr(shell(.55, 9, lod), (0, -.2, .05)), lambda: _cat([_tr(egg(.16, lod), (x, 0, .10)) for x in (-.37, 0, .37)]+[_tr(leaf(.7, .3, 5, lod, 2., .5, k), (-.4, .3, .1))])][kind]()
        nu, nv = 9, 14; u = np.linspace(0, 1, nu)[:, None]; a = np.linspace(0, 2*math.pi, nv+1)[None]; rad = np.interp(np.linspace(0, 1, nv+1), np.linspace(0, 1, 8), np.append(q := r.uniform(.55, 1.05, 7), q[0]))[None]
        rr = np.where(u < .5, u*2, 1.)*rad*.62; z = np.where(u < .5, .06, .06-.36*(u-.5)*2)+r.normal(0, .025, (nu, nv+1)); z[:, -1] = z[:, 0]; tp = np.where(u > .5, 1-.55*(u-.5)*2, 1); b = np.stack([rr*tp*np.cos(a), rr*tp*np.sin(a)*.8, z], -1).reshape(-1, 3), _grid(nu, nv+1), np.ones(nu*(nv+1))
        cb = np.zeros((nv, 4), int); cb[:, 0] = cb[:, 3] = (nu-1)*(nv+1); cb[:, 1] = (nu-1)*(nv+1)+np.arange(nv); cb[:, 2] = cb[:, 1]+1; v, f, c = _cat([p, b]); v = np.concatenate([v, [[0, 0, -.32]]]); c = np.append(c, 1.); base = len(p[0])
        f = np.concatenate([f, np.stack([np.full(nv, len(v)-1), cb[:, 1]+base, cb[:, 2]+base, cb[:, 2]+base], 1)[:, [0, 2, 1, 1]][:0]]) if True else f
        mi = np.concatenate([np.zeros(len(p[1]), int), np.where(np.arange(len(b[1])) < 4*nv, 0, np.where(np.arange(len(b[1])) < 6*nv, 1, 2))]); L.append(_to_mesh("%s_%d" % (prefix, k), (v[:-1])*s, f, c[:-1], [gold_material(), gesso_material(), wood_material()], mi))
    return L
def flakes(n=12, size=.05, seed=0, prefix="LEAF"):
    """crumpled, torn sheets of gold leaf"""
    r = np.random.default_rng(seed+5); L = []; k = 11
    for i in range(n):
        g = np.linspace(-1, 1, k); x, y = np.meshgrid(g, g, indexing="ij"); a = np.arctan2(y, x); m = np.maximum(np.abs(x), np.abs(y)); q = r.uniform(0, 6.28, 6); e = 1+.16*np.sin(3*a+q[0])+.12*np.sin(5*a+q[1])+.07*np.sin(9*a+q[2]); z = .22*np.sin(2.1*x+1.3*y+q[3])+.14*np.sin(4.3*y-2.2*x+q[4])+.05*np.sin(9*x+q[5])*np.sin(8*y)
        s = size*r.uniform(.5, 1.3); v = np.stack([x*e*s, y*e*s*r.uniform(.5, 1), z*s], -1).reshape(-1, 3); L.append(_to_mesh("%s_%d" % (prefix, i), v, _grid(k, k), np.zeros(k*k), [leaf_material()]))
    return L

# ------------------------------------------------------------------ materials
def _new(name):
    m = bpy.data.materials.new(name)
    if m.node_tree is None: m.use_nodes = True
    m.node_tree.nodes.clear(); return m, m.node_tree
def _n(nt, kind, inputs=None, **props):
    n = nt.nodes.new(kind)
    for k, v in props.items(): setattr(n, k, v)
    for k, v in (inputs or {}).items():
        if isinstance(v, bpy.types.NodeSocket): nt.links.new(v, n.inputs[k])
        else: n.inputs[k].default_value = v
    return n
def _math(nt, op, a, b=0., c=None, clamp=False): return _n(nt, "ShaderNodeMath", {0: a, 1: b} if c is None else {0: a, 1: b, 2: c}, operation=op, use_clamp=clamp).outputs[0]
def _map(nt, v, a, b, x=0., y=1.): return _n(nt, "ShaderNodeMapRange", {0: v, 1: a, 2: b, 3: x, 4: y}, interpolation_type="SMOOTHSTEP").outputs[0]
def _mix(nt, k, a, b): n = _n(nt, "ShaderNodeMix", {0: k}, data_type="RGBA"); [(nt.links.new(v, n.inputs[i]) if isinstance(v, bpy.types.NodeSocket) else setattr(n.inputs[i], "default_value", v)) for i, v in ((6, a), (7, b))]; return n.outputs[2]
def _coords(nt):
    """texture space that does not depend on the size of the frame: local position / carving width (attribute-free: object property, fallback 1)"""
    tc = _n(nt, "ShaderNodeTexCoord"); return tc.outputs["Object"]
def gold_material():
    m = bpy.data.materials.get("FRAME_gold")
    if m: return m
    m, nt = _new("FRAME_gold"); P = _coords(nt); cav = _n(nt, "ShaderNodeAttribute", attribute_name="cav").outputs["Fac"]
    n1 = _n(nt, "ShaderNodeTexNoise", {"Vector": P, "Scale": 3.1, "Detail": 7., "Roughness": .62}).outputs[0]; n2 = _n(nt, "ShaderNodeTexNoise", {"Vector": P, "Scale": 26., "Detail": 5., "Roughness": .7}).outputs[0]; n3 = _n(nt, "ShaderNodeTexNoise", {"Vector": P, "Scale": 170., "Detail": 3.}).outputs[0]
    c = _math(nt, "ADD", cav, _math(nt, "MULTIPLY", _math(nt, "SUBTRACT", n2, .5), .55))
    gold = _mix(nt, _map(nt, n1, .32, .70), (1., .66, .235, 1), (.93, .52, .145, 1))                               # laid leaf: two shades
    gold = _mix(nt, _map(nt, c, .45, 1.05), gold, (.50, .235, .065, 1))                                            # deeper, older tone in the hollows
    bole = _map(nt, _math(nt, "ADD", _math(nt, "MULTIPLY", _math(nt, "SUBTRACT", .22, cav), .55), n2), .665, .735)    # worn ridges show the red bole
    dust = _map(nt, _math(nt, "ADD", c, _math(nt, "MULTIPLY", n1, .35)), 1.02, 1.45, 0, .72)
    col = _mix(nt, dust, _mix(nt, bole, gold, (.21, .032, .016, 1)), (.115, .085, .058, 1)); met = _math(nt, "MULTIPLY", _math(nt, "SUBTRACT", 1., bole), _math(nt, "SUBTRACT", 1., dust))
    ro = _math(nt, "ADD", _math(nt, "ADD", .17, _math(nt, "MULTIPLY", cav, .20)), _math(nt, "ADD", _math(nt, "MULTIPLY", dust, .35), _math(nt, "MULTIPLY", _math(nt, "SUBTRACT", n2, .5), .30)), clamp=True); ro = _math(nt, "MAXIMUM", ro, .09)
    bu = _n(nt, "ShaderNodeBump", {"Height": _math(nt, "ADD", _math(nt, "MULTIPLY", n2, 1.), _math(nt, "MULTIPLY", n3, .22)), "Strength": .22, "Distance": .012})
    s = _n(nt, "ShaderNodeBsdfPrincipled", {"Base Color": col, "Metallic": met, "Roughness": ro, "Normal": bu.outputs[0]}); _n(nt, "ShaderNodeOutputMaterial", {0: s.outputs[0]}); m.diffuse_color = (.9, .6, .2, 1); return m
def leaf_material():
    m = bpy.data.materials.get("FRAME_leaf")
    if m: return m
    m, nt = _new("FRAME_leaf"); n = _n(nt, "ShaderNodeTexNoise", {"Vector": _coords(nt), "Scale": 90., "Detail": 4.}).outputs[0]; b = _n(nt, "ShaderNodeBump", {"Height": n, "Strength": .35, "Distance": .004})
    s = _n(nt, "ShaderNodeBsdfPrincipled", {"Base Color": (1., .70, .27, 1), "Metallic": 1., "Roughness": .16, "Normal": b.outputs[0]}); _n(nt, "ShaderNodeOutputMaterial", {0: s.outputs[0]}); return m
def wood_material():
    m = bpy.data.materials.get("FRAME_wood")
    if m: return m
    m, nt = _new("FRAME_wood"); mp = _n(nt, "ShaderNodeMapping", {0: _coords(nt), 3: (1.2, 14., 14.)}).outputs[0]; n = _n(nt, "ShaderNodeTexNoise", {"Vector": mp, "Scale": 5., "Detail": 7., "Roughness": .7}).outputs[0]
    s = _n(nt, "ShaderNodeBsdfPrincipled", {"Base Color": _mix(nt, _map(nt, n, .3, .7), (.06, .032, .016, 1), (.26, .15, .075, 1)), "Roughness": .72, "Normal": _n(nt, "ShaderNodeBump", {"Height": n, "Strength": .5, "Distance": .01}).outputs[0]}); _n(nt, "ShaderNodeOutputMaterial", {0: s.outputs[0]}); return m
def gesso_material():
    m = bpy.data.materials.get("FRAME_gesso")
    if m: return m
    m, nt = _new("FRAME_gesso"); n = _n(nt, "ShaderNodeTexNoise", {"Vector": _coords(nt), "Scale": 30., "Detail": 8., "Roughness": .7}).outputs[0]
    s = _n(nt, "ShaderNodeBsdfPrincipled", {"Base Color": _mix(nt, _map(nt, n, .35, .7), (.62, .56, .47, 1), (.80, .76, .68, 1)), "Roughness": .9, "Normal": _n(nt, "ShaderNodeBump", {"Height": n, "Strength": .6, "Distance": .01}).outputs[0]}); _n(nt, "ShaderNodeOutputMaterial", {0: s.outputs[0]}); return m

# ------------------------------------------------------------------ self test: blender -b --python shared/frame.py -- test
def _test():
    import time; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import look, ramgate; ramgate.enter()
    for o in list(bpy.data.objects): bpy.data.objects.remove(o)
    s = bpy.context.scene
    for l, x in ((0, 0), (1, 1.9), (2, 3.4)): t = time.time(); o = build(1., 1.25, lod=l, name="F%d" % l, back=True); o.location.x = x; print("LOD", l, "tris", len(o.data.polygons)*2, "%.1fs" % (time.time()-t), flush=True)
    for i, me in enumerate(fragments(8, .25)): o = bpy.data.objects.new(me.name, me); s.collection.objects.link(o); o.location = (-1.5+(i % 2)*.38, .55-(i//2)*.38, 0)
    for i, me in enumerate(flakes(12, .05)): o = bpy.data.objects.new(me.name, me); s.collection.objects.link(o); o.location = (-.3+(i % 4)*.18, .3-(i//4)*.2, .05)
    bk = bpy.data.meshes.new("wall"); bk.from_pydata([(-9, -9, -.08), (9, -9, -.08), (9, 9, -.08), (-9, 9, -.08)], [], [(0, 1, 2, 3)]); wl = bpy.data.objects.new("wall", bk); s.collection.objects.link(wl); m, nt = _new("w"); b = _n(nt, "ShaderNodeBsdfPrincipled", {"Base Color": (.16, .012, .012, 1), "Roughness": .6}); _n(nt, "ShaderNodeOutputMaterial", {0: b.outputs[0]}); bk.materials.append(m)
    for loc, e, sz, col in (((-1.2, 2.4, 1.6), 60, .5, (1, .85, .65)), ((2.5, .5, 3), 25, 2.5, (.55, .7, 1.)), ((0, -3, 2.), 8, 1., (1, .8, .6))):
        l = bpy.data.lights.new("a", "AREA"); l.energy = e; l.size = sz; l.color = col; o = bpy.data.objects.new("a", l); s.collection.objects.link(o); o.location = loc; from mathutils import Vector; o.rotation_euler = (Vector((0, 0, 0))-Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    s.world = s.world or bpy.data.worlds.new("w"); s.world.color = (.01, .01, .012); cd = bpy.data.cameras.new("c"); cam = bpy.data.objects.new("c", cd); s.collection.objects.link(cam); s.camera = cam; look.gpu(s); look.apply(s, "hall", 48, False); s.view_settings.exposure = 0
    d = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "worlds", "hall", "tests"); os.makedirs(d, exist_ok=True)
    for nme, loc, lens, rx, ry in (("frame_all", (.75, 0, 5.2), 35, 1500, 900), ("frame_corner", (.62, .72, 1.05), 45, 1100, 1100), ("frame_mid", (.2, -.72, .9), 50, 1300, 800), ("frame_frag", (-1.3, 0, 2.2), 42, 700, 1100)):
        cam.location = loc; cd.lens = lens; cd.clip_start = .01; s.render.resolution_x, s.render.resolution_y = rx, ry; s.render.resolution_percentage = 100; s.render.filepath = os.path.join(d, nme+".png"); t = time.time(); bpy.ops.render.render(write_still=True); print("SHOT", nme, "%.1fs" % (time.time()-t), flush=True)
if __name__ == "__main__" and "test" in sys.argv:
    if sys.platform == "win32":
        import ctypes; k = ctypes.windll.kernel32; k.SetPriorityClass(k.GetCurrentProcess(), 0x4000)
    _test()
