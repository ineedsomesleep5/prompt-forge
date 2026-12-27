"""The fortress: every block is a rigid instance. Points carry the home position, one Geometry Nodes tree moves them (machine, explosion, snap back)."""
from rk_lib import *
import rook
RIN = 12.2; RCROWN_IN = rook.R_IN*S; ZDECK = rook.Z_WELL*S; ZGAP = rook.Z_GAP*S
GATE_W, GATE_Z0, GATE_ZS = 6.2, 25.5, 37.0                    # half width, sill, spring line of the arch
SLITS = [(a*pi/4+pi/8, z) for z in (47.0, 58.5) for a in range(8)]
LEVELS = [(52.0, 744, 1), (64.0, 753, -1), (76.0, 762, 1), (88.0, 770, 1)]         # chessboard ceilings: height, frame when they burst open, up or down

def table():
    P, M = rook.profile().flat(4); P = P*S; q, qm = rook.crown().flat(4); q = q*S; i = int(np.argmax(q[:, 1])); q, qm = q[:i+1], qm[:i]
    P = np.concatenate([P, q[1:]]); M = np.concatenate([M, qm]); Z = np.arange(0, 100.0001, .02); R = np.zeros_like(Z); G = np.zeros(len(Z), int)
    for (r0, z0), (r1, z1), m in zip(P, P[1:], M):
        if abs(z1-z0) < 1e-6: continue
        k = (Z >= min(z0, z1)-1e-6) & (Z <= max(z0, z1)+1e-6); r = r0+(r1-r0)*(Z-z0)/(z1-z0); u = k & (r > R); R[u] = r[u]; G[u] = m
    return Z, R, G
TZ, TR, TG = table()
def rad(z): return np.interp(z, TZ, TR)
def courses():
    """course borders: on every step of the profile, about 1.7 high in between"""
    f = [0, 5.4, 8.45, 12.3, 16.1, 18.9, 21.9]; f += list(np.linspace(21.9, 65.3, 27)[1:]); f += [68.0, 69.6, 72.6]; f += [75.2, 77.7, 80.2]; f += [83.2, 86.6, ZGAP]; f += [96.4, 100.]
    return f
def block_mesh(name, rc, ang, z0, z1, y0, y1, seed, mats, res=(12, 6, 3), bev=.16, boss=.13, back=0, chips=5):
    """one ashlar of a ring: outer face follows the profile of the castle. Origin = its own centre, outward = +Y"""
    hx = ang*rc/2-.035; hy = (y1-y0)/2-.02; hz = (z1-z0)/2-.03; V, F, T, U = rbox(hx, hy, hz, *res, min(bev, hz*.4), seed, chips, (.10, .32)); zc = (z0+z1)/2; ym = (y0+y1)/2; tag = T
    z = V[:, 2]+zc; w = (V[:, 1]/hy+1)/2; w = np.clip(w, 0, 1); out_ = V[:, 1] > hy-.35
    pr = rad(z)-y1; y = ym+V[:, 1]+pr*w; e = np.minimum(1-np.abs(U[:, 0]), 1); e2 = 1-np.abs(U[:, 2]); m = np.clip(np.minimum(e*hx, e2*hz)/.30-.6, 0, 1); m = m*m*(3-2*m)       # drafted margin, rough centre
    n = fnoise(np.stack([V[:, 0], z, np.full(len(V), seed*3.1)], 1), .9, 4, seed); y = y+np.where(out_, m*(boss+n*boss*1.6), 0)+np.where(~out_, n*.03, 0)
    th = V[:, 0]/rc; X = np.stack([y*np.sin(th), y*np.cos(th)-ym, V[:, 2]], 1); cz = V[F].mean(1); u = U[F].mean(1); mi = np.where((tag == 0) | (cz[:, 1] > hy-min(bev, .16)*1.4), 0, np.where((tag == 1) | (cz[:, 1] < -hy+.16*1.4), back, 1))
    zf = cz[:, 2]+zc; gi = TG[np.clip((zf/.02).round().astype(int), 0, len(TG)-1)] == 1; mi = np.where((mi == 0) & gi & (cz[:, 1] > 0), 1, mi); mi = inlay(mi, u, mats)
    me = army.mesh(name, X, [F], mats, mi, sharp=48); return me
def inlay(mi, u, mats):
    """the hidden faces are chess squares: a field of black or white marble in a gold frame"""
    if len(mats) < 4: return mi
    a = np.sort(np.abs(u), axis=1); return np.where((mi == 1) & (a[:, 2] > .93) & (a[:, 1] < .74), 3, mi)
class Kit:
    def __init__(s, colname): s.c = hidden(colname); s.n = 0; s.P = []; s.D = {k: [] for k in ("rk_ang", "rk_rad", "mid", "rk_rnd", "kind", "spin", "t0", "slide", "lay", "scl", "tilt")}
    def lib(s, me):
        o = bpy.data.objects.new("RKB_%04d" % s.n, me); s.c.objects.link(o); s.n += 1; return s.n-1
    def add(s, mid, ang, r, z, kind=0, spin=0., t0=0., slide=(0, 0, 0), lay=0., scl=1., rnd=None, tilt=0.):
        s.P.append((-math.sin(ang)*r, math.cos(ang)*r, z)); D = s.D; D["rk_ang"].append(ang); D["rk_rad"].append(r); D["mid"].append(int(mid)); D["rk_rnd"].append(RNG.random() if rnd is None else rnd); D["kind"].append(float(kind)); D["spin"].append(spin)
        D["t0"].append(t0); D["slide"].append(slide); D["lay"].append(float(lay)); D["scl"].append(scl); D["tilt"].append(tilt)
RNG = np.random.default_rng(3)
def in_gate(a, r, z, m=0.):
    x, y = -math.sin(a)*r, math.cos(a)*r
    return y > 0 and abs(x) < GATE_W+m and GATE_Z0-m*.4 < z and (z < GATE_ZS or math.hypot(x, z-GATE_ZS) < GATE_W+m)
SLITS = [(a, z) for a, z in SLITS if not in_gate(a, 16, z-4, 2.5)]
def in_slit(a, r, z, m=1.75, h=3.3): return any(abs((a-b+pi) % (2*pi)-pi)*r < m and abs(z-zz) < h for b, zz in SLITS)

def zcam_frame(z, lead):
    """first frame at which the camera is `lead` below height z"""
    for f in range(735, 800):
        if AT(f)[2]+lead >= z: return f
    return 800
def build(cam, col_, hi=True):
    mm, mg, md, mp, mk = m_marble(), m_gold(), m_gold("RK_gold_face", True, .12, .3), None, m_black(); K = Kit("RK_BLOCKS"); C = courses(); mats = [mm, mg, md]; nv = 3 if hi else 1
    res = (20, 10, 4) if hi else (6, 3, 1)
    for ci, (z0, z1) in enumerate(zip(C, C[1:])):
        zc = (z0+z1)/2; R = float(rad(np.linspace(z0+.05, z1-.05, 9)).mean()); rin = RIN+1.7 if zc < ZDECK-.5 else RCROWN_IN; mer = zc > ZGAP
        nl = max(1, int(round((R-rin)/5.2))); th = (R-rin)/nl; spin = 0.
        for l in range(nl):
            y1 = R-l*th; y0 = y1-th; n = int(round(2*pi*y1/3.05/6))*6; da = 2*pi/n; off = .5*(ci % 2)*da if not mer else .5*da
            if l == 0: ms = [K.lib(block_mesh("RK_c%02d_%d_%d" % (ci, l, v), y1, da, z0, z1, y0, y1, 100*ci+v, [mm, mg, md, mk if v % 2 and ci > 1 else mm], res)) for v in range(4)]
            else: ms = [K.lib(plain(ci, l, v, y1, da, z0, z1, y0, y1, [mm, mg, md, mk if v % 2 else mm])) for v in range(2)]
            for i in range(n):
                a = i*da+off
                if mer and abs((a+pi/6) % (pi/3)-pi/6) > pi/6*rook.FILL: continue
                rc = (y0+y1)/2
                if in_gate(a, y1, zc, 1.05) or in_gate(a, y0, zc, .8) or R < 17.5 and in_slit(a, y1, zc): continue
                K.add(ms[(i+ci+l) % 2+(2*int(RNG.integers(2)) if l == 0 else 0)], a, rc, zc, 0, 0., lay=l)
    # deck of the crown, and a checkerboard floor in the well
    for r0, r1, n in ((RIN+1.7, RCROWN_IN+.4, 36),):
        m = K.lib(plain(90, 0, 0, r1, 2*pi/n, ZDECK-1.2, ZDECK, r0, r1, mats)); [K.add(m, i*2*pi/n, (r0+r1)/2, ZDECK-.6) for i in range(n)]
    # lining: a checkerboard of white marble and gold that breathes
    n = 24; h = 2.86; rows = int((ZDECK-24)/h); me = [K.lib(lining(p, h, n, mats if p == 0 else [m_turn(), mg, md])) for p in (0, 1)]
    for j in range(rows):
        for i in range(n):
            a = (i+.5)*2*pi/n; z = 24+h*(j+.5)
            if in_gate(a, RIN+1, z, 1.2) or in_slit(a, RIN+1, z, 1.45, 2.2): continue
            p = (i+j) % 2; K.add(me[p], a, RIN+.85, z, 1, lay=-.6)
    tile = [K.lib(tile_mesh(p, [mm, mk])) for p in (0, 1)]
    for i in range(-4, 5):
        for j in range(-4, 5):
            x, y = i*2.75, j*2.75
            if math.hypot(x, y) < 12.6: K.add(tile[(i+j) % 2], math.atan2(-x, y), math.hypot(x, y), 23.6, 0, lay=-1, tilt=1.)
    # ceilings: eight petals each make one perfect chessboard, they burst open upwards like a flower
    import pawn; po = pawn.build("w", 1, "RK_tmp_pawn"); tone_mesh(po, .56, .8, "guard"); pm = K.lib(po.data); K.c.objects[-1]["army_fine"] = 1.; bpy.data.objects.remove(po); 
    for li, (z, t0, ud) in enumerate(LEVELS):
        pt = K.lib(petal([m_petal(li), mg]))
        for i in range(8): K.add(pt, (i+.5)*pi/4, HINGE, z, 3 if ud > 0 else 4, t0=t0, lay=-.4, spin=.045*(1 if li % 2 else -1))
        rm = K.lib(plain(91, int(z), 0, RIN+.3, 2*pi/16, z-1.6, z-.35, 10.6, RIN+.3, [mg, mg, mg], .15)); [K.add(rm, i*pi/8, (10.6+RIN+.3)/2, z-.97, 0, lay=-.5) for i in range(16)]
    wf = K.lib(window([mm, mg, mg]))
    for a, z in SLITS:
        K.add(wf, a, float(rad(z))-.55, z, 0, lay=.35)
    # portal: pillars and voussoirs right through the wall
    for d, (y0, y1) in enumerate(((11.2, 15.2), (15.2, 19.4), (19.4, 24.0))):
        for sx in (-1, 1):
            for j in range(4):
                z0, z1 = GATE_Z0-1.2+j*(GATE_ZS-GATE_Z0+1.2)/4, GATE_Z0-1.2+(j+1)*(GATE_ZS-GATE_Z0+1.2)/4; me = straight("RK_p%d%d%d" % (d, sx, j), (3.0/2, (y1-y0)/2, (z1-z0)/2), 300+j+10*d, [mm, mg, mg, mk if (j+d) % 2 else mm], (8, 10, 8)); x = sx*(GATE_W+1.5)
                y = (y0+y1)/2; K.add(K.lib(me), math.atan2(-x, y), math.hypot(x, y), (z0+z1)/2, 0, lay=.4-.3*d, tilt=1.)
        nn = 11
        for i in range(nn):
            t = (i+.5)/nn*pi; w = 2*(GATE_W+1.5)*math.tan(pi/nn/2)*.985; key = i == nn//2; me = straight("RK_v%d_%d" % (d, i), (w/2, (y1-y0)/2+(.5 if key and d == 2 else 0), 1.5+(.5 if key else 0)), 340+i+20*d, [mg if key else mm, mg, mg, mg if key else (mk if (i+d) % 2 else mm)], (10, 12, 6), wedge=(GATE_W+1.5), rot=pi/2-t)
            x = math.cos(t)*(GATE_W+1.5); z = GATE_ZS+math.sin(t)*(GATE_W+1.5); y = (y0+y1)/2; K.add(K.lib(me), math.atan2(-x, y), math.hypot(x, y), z, 0, lay=.4-.3*d, tilt=1.)
        for i in range(5):                                                          # causeway
            me = straight("RK_f%d_%d" % (d, i), (1.42, (y1-y0)/2-.03, .6), 390+i+10*d, [mk if (i+d) % 2 else mm]*3, (4, 5, 2)); x = (i-2)*2.9; y = (y0+y1)/2; K.add(K.lib(me), math.atan2(-x, y), math.hypot(x, y), GATE_Z0-.7, 0, lay=-.2, tilt=1.)
    # guards on the crown
    for m in range(6):
        for q in (-1, 0, 1): K.add(pm, m*pi/3+q*.155, 18.3, 100.0, 0, lay=.3, scl=6.2)
    for i in range(18): K.add(pm, i*pi/9+.17, 14.2, ZDECK, 0, lay=0, scl=6.)
    P = np.array(K.P); D = {k: np.array(v) for k, v in K.D.items()}; D["mid"] = D["mid"].astype(int); D["rk_home"] = P.copy(); me = points("RK_fort_points", P, **D)
    o = obj("RK_fort", me, col_); g = tree(cam, K.c); o.modifiers.new("fort", "NODES").node_group = g
    vkey(o, "location", [(f, (0, F(f), 0)) for f in range(FIRST-2, 882)]); riders(col_, o); print("FORT blocks", len(P), "unique meshes", K.n, flush=True); return o

def plain(ci, l, v, rc, da, z0, z1, y0, y1, mats, bev=.14): 
    hx = da*rc/2-.035; hy = (y1-y0)/2-.02; hz = (z1-z0)/2-.03; V, F, T, U = rbox(hx, hy, hz, 9, 9, 6, bev, 7*ci+l, 2); ym = (y0+y1)/2; th = V[:, 0]/rc; y = ym+V[:, 1]; X = np.stack([y*np.sin(th), y*np.cos(th)-ym, V[:, 2]], 1)
    c = V[F].mean(1); mi = np.where((T == 0) | (T == 1) | (np.abs(c[:, 1]) > hy-.2), 0, 1); mi = inlay(mi, U[F].mean(1), mats); return army.mesh("RK_q%02d_%d_%d" % (ci, l, v), X, [F], mats, mi, sharp=48)
def straight(name, h, seed, mats, res, wedge=0, rot=0.):
    V, F, T, U = rbox(*h, *res, .13, seed, 1, (.08, .22)); n = fnoise(V+seed, .9, 3, seed); V = V+U*np.array([.008, .08, .008])*n[:, None]
    if wedge: V[:, 0] *= 1+V[:, 2]/wedge
    if rot: c, s = math.cos(rot), math.sin(rot); V = np.stack([V[:, 0]*c+V[:, 2]*s, V[:, 1], -V[:, 0]*s+V[:, 2]*c], 1)
    mi = np.where(T == 0, 0, np.where(T == 1, 0, 1)); 
    if len(mats) > 3: mi = inlay(np.where(T == 2, 1, mi), U[F].mean(1), mats)
    elif not wedge: mi = np.where((T == 2) & (np.abs(U[F].mean(1)[:, 0]) > .98), 0, mi)
    return army.mesh(name, V, [F], mats, mi, sharp=48)
def window(mats):
    """arrow slit: a tall frame with a pointed head, covers the ragged edge of the masonry"""
    import bmesh; b = bmesh.new(); Z = []
    out_l = [(-3.1, -4.7), (3.1, -4.7), (3.1, 2.8), (2.0, 4.5), (0, 5.7), (-2.0, 4.5), (-3.1, 2.8)]; in_l = [(-.62, -3.2), (.62, -3.2), (.62, 2.3), (.42, 2.9), (0, 3.5), (-.42, 2.9), (-.62, 2.3)]
    cx = lambda L, k: [(x*k, z*k) for x, z in L]; rings = [(out_l, -1.5), (out_l, .55), (cx(out_l, .955), .72), ([(x*1.55+0, z*1.10) for x, z in in_l], .72), ([(x*1.38, z*1.06) for x, z in in_l], .40), (in_l, .30), (in_l, -1.5)]; V = [[b.verts.new((x, y, z)) for x, z in L] for L, y in rings]; n = 7
    for i in range(6):
        for j in range(n): f = b.faces.new((V[i][j], V[i][(j+1) % n], V[i+1][(j+1) % n], V[i+1][j])); f.material_index = 1 if i in (3, 4) else 0
    bmesh.ops.recalc_face_normals(b, faces=b.faces[:]); bmesh.ops.bevel(b, geom=b.edges[:], offset=.05, segments=2, affect="EDGES", profile=.6); me = bpy.data.meshes.new("RK_window"); b.to_mesh(me); b.free(); [me.materials.append(m) for m in mats]; return me
def lining(p, h, n, mats):
    hx = pi*RIN/n-.03; V, F, T, U = rbox(hx, .85, h/2-.03, 10, 2, 10, .13, 50+p, 2); r = np.maximum(np.abs(U[:, 0]), np.abs(U[:, 2])); inn = V[:, 1] < -.6
    d = np.where(inn & (r < .80), .10, 0)+np.where(inn & (r < .62), -.22*(1-(r/.62)**2)-.04, 0); n_ = fnoise(V, 1.3, 3, 9+p)*.04; y = RIN+.85+V[:, 1]+d+n_*inn; th = V[:, 0]/RIN; X = np.stack([y*np.sin(th), y*np.cos(th)-RIN-.85, V[:, 2]], 1)
    c = U[F].mean(1); rf = np.maximum(np.abs(c[:, 0]), np.abs(c[:, 2])); face = T == 1; mi = np.where(face, 0, np.where(T == 2, 1, 0)); mi = np.where(face & (rf > .62) & (rf < .80) & (p == 0), 2, mi); return army.mesh("RK_lin%d" % p, X, [F], mats, mi, sharp=40)
def tile_mesh(p, mats): V, F, T, U = rbox(1.36, 1.36, .5, 5, 5, 1, .08, 60+p, 2); return army.mesh("RK_tile%d" % p, V, [F], [mats[p]], np.zeros(len(F), int), sharp=40)
HINGE = 11.15
def petal(mats):
    """one eighth of a round chessboard, origin on the hinge at the wall, lies towards the axis (-Y)"""
    k = math.tan(pi/8); o = [(-HINGE*k+.05, HINGE), (HINGE*k-.05, HINGE), (.10, .28), (-.10, .28)]; c = np.array([(0, HINGE*.68)]*4); O = np.array(o); I = O+(c-O)*np.array([[.03, .03]]*4); h = .30
    R = [(I, -h), (O, -h+.10), (O, h-.10), (I, h)]; V = np.concatenate([np.column_stack([p[:, 0], p[:, 1]-HINGE, np.full(4, z)]) for p, z in R]); F = []; M = []
    for r in range(3):
        for j in range(4): F.append((r*4+(j+1) % 4, r*4+j, r*4+4+j, r*4+4+(j+1) % 4)); M.append(1)
    F += [(0, 1, 2, 3), (15, 14, 13, 12)]; M += [0, 0]; me = army.mesh("RK_petal", V, [np.array(F)], mats, M, smooth=False)
    import bmesh; b = bmesh.new(); b.from_mesh(me); bmesh.ops.recalc_face_normals(b, faces=b.faces[:]); b.to_mesh(me); b.free(); return me
def tree(cam, lib):
    g, gi, go = gtree("RK_fort_move"); f = frame(g); a0, r0, t0, lay, kind, rn, spn = (att(g, n) for n in ("rk_ang", "rk_rad", "t0", "lay", "kind", "rk_rnd", "spin")); a = a0+spn*(f-t0).min(0.); P0 = out(node(g, "GeometryNodeInputPosition")); x0, y0, z0 = xyz(g, P0)
    # 1 machine: the lining breathes in a travelling wave, the ceilings open
    amp = fkeyed(g, "lining", [(720, 1), (788, 1), (806, 0)]); wv = ((a*3+z0*.21-f*.30).sin()*1.6).max(-1).min(1)*.5+.5; er = vec(g, a.sin()*-1, a.cos(), 0.); P = vm(g, "ADD", vec(g, a.sin()*-1*r0, a.cos()*r0, z0), vm(g, "SCALE", er, kind.gt(.5)*(1-kind.gt(1.5))*wv*-1.1*amp))
    s = ((f-t0)/5.).max(0).min(1); over = (f-t0-5).max(0); s = s**1.7; petal_ = (s-(over*-.40).exp()*(over*1.2).sin()*.13)*(pi/2-.08)*kind.gt(2.5)*(1-kind.gt(3.5)*2)
    # 2 the hit: a wave runs through the castle, every ring and every course moves apart and stays in order; 3 magnets: from the foot to the crown
    C = (0., 24., 40.); d = vm(g, "LENGTH", vm(g, "SUBTRACT", P0, C), o=1); t = f-HIT-d/9.5; eo = (1-((t.max(0))*-1/4.6).exp())*(.90+(t.max(0)/60).min(1)*.12)
    # every ring closes, then slams down: slow at the foot, faster and faster towards the crown
    lock = (z0/100.).max(0).min(1.05)**.66*14.5+SNAP+4.; ts = f-lock-rn*.5+lay*.5; cr = ((ts+6.5)/5.5).max(0).min(1); cz = ((ts+3.6)/3.6).max(0).min(1); kr = 1-cr*cr*(3-cr*2); kz = 1-cz**2.6; hit_ = ts.max(0); kick = (hit_*-.55).exp()*(hit_*1.5).sin()*ts.gt(0)*(f-SNAP).gt(0)
    k = kr; Ex = eo*kr; Ez = eo*kz; j1 = (rn*53.71)._m('FRACT'); j2 = (rn*197.3)._m('FRACT'); irr = ((j1-.89)/.11).max(0)*(1-kind.gt(.5));  P = vm(g, "ADD", P, vm(g, "ADD", vm(g, "SCALE", er, Ex*(r0*(KR-1)-lay*3.4+3.5+(j2-.5)*1.5+irr*(j2*8.+3.))+kick*.55), vec(g, 0., 0., Ez*(z0*(KZ-1)+2.+(j1-.5)*.9+irr*(j2-.6)*7.)-kick*.22)))
    ang = keyed(g, "tilt", [(q, math.radians(tilt(q))) for q in range(HIT-1, 900)], "LINEAR"); lf = keyed(g, "lift", [(q, lift(q)) for q in range(HIT-1, 900)], "LINEAR"); ax = tuple(TILT_AXIS)
    P = out(node(g, "ShaderNodeVectorRotate", {"Vector": P, "Axis": ax, "Angle": ang}, rotation_type="AXIS_ANGLE")); P = vm(g, "ADD", P, vec(g, 0., 0., lf))
    # nothing touches the lens
    cl = cam_local(g, cam); dv = vm(g, "SUBTRACT", P, cl); dl = vm(g, "LENGTH", dv, o=1).max(.01); clear = fkeyed(g, "clear", [(HIT, 0), (HIT+8, 14), (SNAP-6, 14), (SNAP+4, 0)]); push = (clear-dl).max(0); push = push*push/(push+3); P = vm(g, "ADD", P, vm(g, "SCALE", dv, push/dl))
    rv = node(g, "FunctionNodeRandomValue", {}, data_type="FLOAT_VECTOR"); rv.inputs[0].default_value = (-1, -1, -1); rv.inputs[1].default_value = (1, 1, 1); wob = vm(g, "SCALE", rv.outputs[0], Ex*(irr*.55+.035)+(t.max(0)*-.14).exp()*eo*k*.16*(f-HIT).gt(0))
    tl = att(g, "tilt"); az = a*(tl.gt(.5)*-1+1); e1 = node(g, "FunctionNodeEulerToRotation", {0: vec(g, 0., 0., az)}); e2 = node(g, "FunctionNodeEulerToRotation", {0: vm(g, "ADD", wob, vec(g, petal_*-1, 0., 0.))}); r1 = node(g, "FunctionNodeRotateRotation", rotation_space="LOCAL"); g.links.new(e1.outputs[0], r1.inputs[0]); g.links.new(e2.outputs[0], r1.inputs[1])
    e3 = node(g, "FunctionNodeAxisAngleToRotation"); e3.inputs[0].default_value = ax; put(g, ang, e3.inputs[1]); rot = node(g, "FunctionNodeRotateRotation", rotation_space="GLOBAL"); g.links.new(r1.outputs[0], rot.inputs[0]); g.links.new(e3.outputs[0], rot.inputs[1])
    glow = fkeyed(g, "glow", [(700, .06), (740, .10), (786, .10), (HIT-1, .08), (HIT+3, 1.0), (HIT+14, .30), (SNAP-8, .26), (SNAP+22, .08)]); glow = glow+(((ts-.6)/1.5)**2*-1).exp()*5.*(f-SNAP).gt(0); geo = store(g, gi.outputs[0], "rk_glow", glow)
    ci = node(g, "GeometryNodeCollectionInfo", {"Collection": lib, "Separate Children": True, "Reset Children": True}); ip = node(g, "GeometryNodeInstanceOnPoints", {"Pick Instance": True}); g.links.new(ci.outputs[0], ip.inputs["Instance"])
    put(g, att(g, "mid", "INT"), ip.inputs["Instance Index"]); g.links.new(rot.outputs[0], ip.inputs["Rotation"]); put(g, att(g, "scl"), ip.inputs["Scale"])
    sp_ = node(g, "GeometryNodeSetPosition"); put(g, geo, sp_.inputs[0]); put(g, P, sp_.inputs["Position"]); g.links.new(sp_.outputs[0], ip.inputs["Points"]); g.links.new(ip.outputs[0], go.inputs[0]); return g

RIDERS = [("queen", -31, 8.0, .6, 9.4), ("knight", 30, 7.9, .2, 10.2), ("bishop", 118, 8.0, 2.5, 9.4), ("king", -128, 8.0, 3.5, 9.2)]      # piece, angle from the view, radius, height over the lens, scale
def riders(col_, fort):
    """marble pieces on round chessboards that ride up through the well beside the lens and step onto the deck"""
    import importlib; mk, mw, mg = m_plain("RK_disc_k", (.016, .016, .019), .12), m_plain("RK_disc_w", (.86, .84, .80), .16), m_gold("RK_disc_gold", False)
    for name, da, r, dz, sc in RIDERS:
        o = importlib.import_module(name).build("w", 1, "RK_ride_"+name); tone_mesh(o, .62, .8, "guard"); [c.objects.unlink(o) for c in list(o.users_collection)]; col_.objects.link(o); e = obj("RK_lift_"+name, None, col_, fort); o.parent = e; o.scale = (sc,)*3; o.location.z = .5
        D = disc("RK_disc_"+name, 2.55, .5, [mw, mk, mg]); D = obj("RK_disc_"+name, D, col_, e); a_end = math.radians(90+da)
        for f in range(724, SNAP+40):
            x, y, z, yaw = AT(f)[:4] if f <= 773 else AT(773)[:4]; k = ease((f-770)/14); a = math.radians(yaw+da); zz = min(z+dz-2.2+(max(0, f-773)*1.9), ZDECK+.4 if f > 773 else 200); zz = max(zz, 27.); rr = r+(13.9-r)*k
            E_ = spread(f) if f > HIT else 0.; p = Vector((math.cos(a)*(rr*(1+(KR-1)*E_)+3*E_), math.sin(a)*(rr*(1+(KR-1)*E_)+3*E_), zz*(1+(KZ-1)*E_)+2*E_)); q = Matrix.Rotation(math.radians(tilt(f)), 3, TILT_AXIS); p = q@p+Vector((0, 0, lift(f) if f > HIT else 0)); e.location = p; e.keyframe_insert("location", frame=f)
            e.rotation_mode = "QUATERNION"; e.rotation_quaternion = (q@Matrix.Rotation(a+pi/2, 3, "Z")).to_quaternion(); e.keyframe_insert("rotation_quaternion", frame=f)
        for c in fcurves(e):
            for kp in c.keyframe_points: kp.interpolation = "LINEAR"
def m_plain(name, c, ro):
    m, nt = mat(name); P = out(node(nt, "ShaderNodeTexCoord"), "Object"); v = (nz(nt, P, .3, 4., .55, 1.2)-.5).abs().step(.016, .0); finish(nt, bsdf(nt, Base_Color=mixc(nt, v*.6, c, (.45, .38, .28)), Roughness=ro)); return m
def disc(name, r, h, mats, q=.92, n=64):
    """round chessboard with a gold rim"""
    import bmesh; b = bmesh.new(); bmesh.ops.create_circle(b, cap_ends=True, radius=r*.9, segments=n)
    for k in range(-3, 3):
        for nn in ((1, 0, 0), (0, 1, 0)): bmesh.ops.bisect_plane(b, geom=b.verts[:]+b.edges[:]+b.faces[:], plane_co=[(k+.5)*q*c for c in nn], plane_no=nn)
    for f in b.faces: c = f.calc_center_median(); f.material_index = int(math.floor(c.x/q+.5)+math.floor(c.y/q+.5)) % 2
    d = bmesh.ops.duplicate(b, geom=b.verts[:]+b.edges[:]+b.faces[:]); 
    for v in [x for x in d["geom"] if isinstance(x, bmesh.types.BMVert)]: v.co.z = -h
    for f in [x for x in d["geom"] if isinstance(x, bmesh.types.BMFace)]: f.normal_flip()
    pr = [(r*.9, 0), (r*.9, .12), (r*.97, .12), (r, .06), (r, -h*.5), (r*.97, -h-.14), (r*.9, -h-.14), (r*.9, -h)]; V = [[b.verts.new((math.cos(a)*x, math.sin(a)*x, z)) for a in [i*2*pi/n for i in range(n)]] for x, z in pr]
    for i in range(len(pr)-1):
        for j in range(n): f = b.faces.new((V[i][j], V[i][(j+1) % n], V[i+1][(j+1) % n], V[i+1][j])); f.material_index = 2; f.normal_flip()
    me = bpy.data.meshes.new(name); b.to_mesh(me); b.free(); [me.materials.append(m) for m in mats]; me.shade_smooth(); me.set_sharp_from_angle(angle=math.radians(28)); return me

def banners(col_, fort):
    """long white and gold pennants on the merlons, no signs on them; they stream backwards and are gone when the hit comes"""
    m, nt = mat("RK_banner"); u = geoat(nt, "bu"); v = geoat(nt, "bv"); P = out(node(nt, "ShaderNodeTexCoord"), "Object"); st = (v-.5).abs(); c = mixc(nt, st.step(.30, .32), (.80, .77, .70), (.86, .50, .11)); w = nz(nt, vec(nt, u*160, v*22, 0.), 1., 2.)
    d = bsdf(nt, Base_Color=mixc(nt, w*.4, c, vm(nt, "SCALE", c, .6)), Roughness=.75, Sheen_Weight=.4); t = node(nt, "ShaderNodeBsdfTranslucent", {0: c}); x = node(nt, "ShaderNodeMixShader", {0: .45}); nt.links.new(d, x.inputs[1]); nt.links.new(t.outputs[0], x.inputs[2]); finish(nt, x.outputs[0])
    V, F, A = [], [], {k: [] for k in ("bu", "bv", "ph")}; nu, nv = 60, 10; L, W = 24., 4.2
    for i in (3, 4, 5):
        a = i*pi/3; bx, by = -math.sin(a)*19.5, math.cos(a)*19.5; n0 = len(V)
        for p in range(nu+1):
            for q in range(nv+1): uu = p/nu; vv = q/nv; V.append((bx, by, 111.5+(vv-.5)*W*(1-uu*.86))); A["bu"].append(uu); A["bv"].append(vv); A["ph"].append(i*1.7)
        F += [(n0+p*(nv+1)+q, n0+(p+1)*(nv+1)+q, n0+(p+1)*(nv+1)+q+1, n0+p*(nv+1)+q+1) for p in range(nu) for q in range(nv)]
    me = army.mesh("RK_banner", np.array(V), [np.array(F)], [m], sharp=None); [attr(me, k, v) for k, v in A.items()]; o = obj("RK_banners", me, col_, fort); g, gi, go = gtree("RK_banner_wave"); f = frame(g); u, ph = att(g, "bu"), att(g, "ph"); x, y, z = xyz(g, out(node(g, "GeometryNodeInputPosition")))
    k = u*u*.6+u*.5; w1 = (u*11-f*.42+ph).sin()*k*2.1+(u*23-f*.71+ph*2).sin()*k*.55; w2 = (u*8-f*.36+ph*1.3).sin()*k*1.0; sp = node(g, "GeometryNodeSetPosition"); g.links.new(gi.outputs[0], sp.inputs[0]); put(g, vec(g, x+w1, y-u*L*(.97-k*.05), z+w2-u*u*2.2), sp.inputs["Position"]); g.links.new(sp.outputs[0], go.inputs[0]); o.modifiers.new("w", "NODES").node_group = g; visible(o, FIRST, HIT-1)
    mg = bpy.data.materials["RK_disc_gold"]; V, F = [], []
    for i in (3, 4, 5):
        a = i*pi/3; bx, by = -math.sin(a)*19.5, math.cos(a)*19.5; n0 = len(V); prof = [(.34, 99.5), (.24, 101), (.17, 113.5), (.42, 114), (.50, 114.6), (.34, 115.3), (.0, 116.4)]
        for r, z in prof: V += [(bx+math.cos(t)*r, by+math.sin(t)*r, z) for t in np.arange(8)*pi/4]
        F += [(n0+p*8+q, n0+p*8+(q+1) % 8, n0+p*8+8+(q+1) % 8, n0+p*8+8+q) for p in range(6) for q in range(8)]
    o2 = obj("RK_poles", army.mesh("RK_poles", np.array(V), [np.array(F)], [mg]), col_, fort); visible(o2, FIRST, HIT-1); return o
def birds(col_, n=46):
    """white birds around the tower: tiny things that make it huge"""
    m, nt = mat("RK_bird"); finish(nt, bsdf(nt, Base_Color=(.80, .78, .74), Roughness=.7)); g_ = np.random.default_rng(5); V, F, A = [], [], {k: [] for k in ("w", "r", "ph", "zz", "sp", "s", "bx", "by", "bz")}
    shape = [(0, .75, 0), (0, -.65, .03), (.55, .22, .02), (.60, -.22, .02), (1.55, -.10, 0), (-.55, .22, .02), (-.60, -.22, .02), (-1.55, -.10, 0), (.16, -.95, .02), (-.16, -.95, .02), (0, 0, -.14)]; fc = [(0, 2, 3), (0, 3, 1), (2, 4, 3), (0, 6, 5), (0, 1, 6), (5, 6, 7), (1, 8, 9), (0, 10, 1)]
    for i in range(n):
        n0 = len(V); r = g_.uniform(30, 78); ph = g_.uniform(0, 2*pi); zz = g_.uniform(52, 128); sp = g_.uniform(.016, .030)*g_.choice([-1, 1], p=[.2, .8]); s = g_.uniform(.8, 1.25)
        for (x, y, z) in shape: V.append((x, y, z)); [A[k].append(v) for k, v in zip(A, (abs(x), r, ph, zz, sp, s, x, y, z))]
        F += [tuple(n0+j for j in q) for q in fc]
    me = army.mesh("RK_birds", np.array(V), [np.array(F)], [m], smooth=False); me.attributes.clear() if False else None; [attr(me, "b_"+k, v) for k, v in A.items()]; o = obj("RK_birds", me, col_); g, gi, go = gtree("RK_birds_fly"); f = frame(g); r, ph, zz, sp, s, bx, by, bz, w = (att(g, "b_"+k) for k in ("r", "ph", "zz", "sp", "s", "bx", "by", "bz", "w"))
    a = ph+f*sp; sg = sp.gt(0)*2-1; fl = (f*.75+ph*9).sin()*(w-.12).max(0)*.75; ca, sa = a.cos(), a.sin(); F0_ = keyed(g, "drive0", [(k, F_t(k)) for k in range(FIRST-2, HIT+3)], "LINEAR"); s = s*((vm(g, "LENGTH", vm(g, "SUBTRACT", vec(g, ca*r, sa*r+F0_+6, zz), cam_local(g, bpy.context.scene.camera)), o=1)-42)/30.).max(0).min(1); lx, ly, lz = bx*s, by*s*sg, (bz+fl)*s; X_ = ca*r-sa*ly+ca*lx; Y_ = sa*r+ca*ly+sa*lx; bank = lx*.45
    F_ = keyed(g, "drive", [(k, F_t(k)) for k in range(FIRST-2, HIT+3)], "LINEAR"); sp_ = node(g, "GeometryNodeSetPosition"); g.links.new(gi.outputs[0], sp_.inputs[0]); put(g, vec(g, X_, Y_+F_+6, zz+(f*.05+ph*3).sin()*4+lz-bank), sp_.inputs["Position"]); g.links.new(sp_.outputs[0], go.inputs[0]); o.modifiers.new("fly", "NODES").node_group = g; visible(o, FIRST, HIT+8); return o
F_t = F

def lock_frame(z): return min(1.05, max(0, z/100))**.66*14.5+SNAP+4
def puffs(cam, col_, per=2600):
    """a jet of sand and stone dust out of every joint at the moment its ring slams home"""
    C = courses(); g_ = np.random.default_rng(31); B, V, T0 = [], [], []
    for z in C[1:-1:1]:
        n = per; a = g_.uniform(0, 2*pi, n); r = float(rad(z))+.2; sp = g_.gamma(2., .22, n)*(1+.5*np.sin(a*7+z)); B.append(np.stack([np.cos(a)*r, np.sin(a)*r, np.full(n, z)+g_.normal(0, .15, n)], 1)); V.append(np.stack([np.cos(a)*sp, np.sin(a)*sp, g_.normal(.05, .10, n)], 1)); T0.append(np.full(n, lock_frame(z)))
    B, V, T0 = np.concatenate(B), np.concatenate(V), np.concatenate(T0); n = len(B); me = points("RK_puffs", B, vel=V, t0=T0, rr=.03+.05*g_.random(n)+.14*g_.random(n)**20, gc=g_.random(n)); o = obj("RK_puffs", me, col_); g, gi, go = gtree("RK_puffs_move"); f = frame(g); age = f-att(g, "t0"); q = (1-(age.max(0)*-.16).exp())/.16
    p = vm(g, "ADD", out(node(g, "GeometryNodeInputPosition")), vm(g, "ADD", vm(g, "SCALE", att(g, "vel", "FLOAT_VECTOR"), q*1.6), vec(g, 0., 0., age*age*-.012))); mp = node(g, "GeometryNodeMeshToPoints"); sl = node(g, "GeometryNodeSeparateGeometry"); g.links.new(gi.outputs[0], sl.inputs[0]); put(g, age.gt(0)*(14-age).gt(0)*xyz(g, p)[2].gt(0), sl.inputs[1]); g.links.new(sl.outputs[0], mp.inputs["Mesh"]); put(g, p, mp.inputs["Position"]); put(g, att(g, "rr")*(1-age/14), mp.inputs["Radius"])
    sm = node(g, "GeometryNodeSetMaterial", {"Material": bpy.data.materials["RK_grain"]}); g.links.new(mp.outputs[0], sm.inputs[0]); g.links.new(sm.outputs[0], go.inputs[0]); me.materials.append(bpy.data.materials["RK_grain"]); o.modifiers.new("s", "NODES").node_group = g; visible(o, SNAP+2, SNAP+40); return o

def avenue(col_):
    """half buried black chessmen on both sides of the road: they rush past the lens in the first second, then the wave throws them over"""
    import pawn, knight, bishop; lib = hidden("RK_AVENUE"); g_ = np.random.default_rng(77)
    for n, m in enumerate((pawn, bishop, knight)):
        o = m.build("b", 1, "RKV_%d" % n); o["army_fine"] = 1.; [c.objects.unlink(o) for c in list(o.users_collection)]; lib.objects.link(o)
    P, D = [], {k: [] for k in ("mid", "sd", "scl", "yw", "lx", "ly")}
    for i in range(13):
        for sd in (-1, 1):
            for ro in range(3):
                y = 4-i*15.5+(7.7 if ro == 1 else 0)+g_.normal(0, .8); x = sd*((15.5, 33, 58)[ro]+g_.normal(0, 1.)); sc = (30, 52, 78)[ro]*g_.uniform(.92, 1.08); P.append((x, y, -sc*g_.uniform(.02, .12))); D["mid"].append((0, 1 if i % 2 else 2, 0 if i % 3 else 2)[ro]); D["sd"].append(sd); D["scl"].append(sc); D["yw"].append(g_.normal(0, .25)); D["lx"].append(g_.normal(0, .10)); D["ly"].append(g_.normal(0, .10))
    me = points("RK_avenue", np.array(P), **{k: np.array(v) for k, v in D.items()}); o = obj("RK_avenue", me, col_); g, gi, go = gtree("RK_avenue_move"); f = frame(g); F_ = keyed(g, "drive", [(k, F_t(k)) for k in range(FIRST-2, HIT+3)], "LINEAR"); p = out(node(g, "GeometryNodeInputPosition")); x, y, z = xyz(g, p); sd, sc = att(g, "sd"), att(g, "scl")
    dy = y-F_-x.abs()*-.55; k = ((78-dy)/26.).max(0).min(1); k = k*k; sp = node(g, "GeometryNodeSetPosition"); g.links.new(gi.outputs[0], sp.inputs[0]); put(g, vec(g, x+sd*k*16, y+k*9, z+(k*pi).sin()*5-k*k*sc*.62), sp.inputs["Position"])
    e1 = node(g, "FunctionNodeEulerToRotation", {0: vec(g, att(g, "lx"), att(g, "ly"), att(g, "yw")+pi)}); e2 = node(g, "FunctionNodeEulerToRotation", {0: vec(g, k*-.9, sd*k*1.5, 0.)}); r = node(g, "FunctionNodeRotateRotation", rotation_space="GLOBAL"); g.links.new(e1.outputs[0], r.inputs[0]); g.links.new(e2.outputs[0], r.inputs[1])
    ci = node(g, "GeometryNodeCollectionInfo", {"Collection": lib, "Separate Children": True, "Reset Children": True}); ip = node(g, "GeometryNodeInstanceOnPoints", {"Pick Instance": True}); g.links.new(sp.outputs[0], ip.inputs["Points"]); g.links.new(ci.outputs[0], ip.inputs["Instance"]); put(g, att(g, "mid", "INT"), ip.inputs["Instance Index"]); g.links.new(r.outputs[0], ip.inputs["Rotation"]); put(g, sc, ip.inputs["Scale"]); g.links.new(ip.outputs[0], go.inputs[0]); o.modifiers.new("a", "NODES").node_group = g; visible(o, FIRST, HIT-30); return o
