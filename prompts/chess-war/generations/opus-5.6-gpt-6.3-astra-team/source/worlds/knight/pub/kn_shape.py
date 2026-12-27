"""small meshes: ice blocks, splinters, puffs, lake tiles, gate frame (numpy + bmesh)"""
import bpy, bmesh, numpy as np, math
import kn_bl as B, kn_mats as M
from kn_noise import *
from kn_const import *
def st(*a): return np.stack(np.broadcast_arrays(*a), -1)
def hull(name, P, mats, coll, sub=3, amp=.05, seed=0, bev=.05, mi=0):
    """broken block: convex hull, chamfered, then finely broken surface"""
    bm = bmesh.new(); [bm.verts.new(p) for p in P]; bmesh.ops.convex_hull(bm, input=bm.verts[:]); bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context="VERTS"); bmesh.ops.dissolve_limit(bm, angle_limit=.12, verts=bm.verts[:], edges=bm.edges[:]); bmesh.ops.bevel(bm, geom=bm.edges[:], offset=bev, segments=1, affect="EDGES", clamp_overlap=True); bmesh.ops.triangulate(bm, faces=bm.faces[:])
    for _ in range(sub): bmesh.ops.subdivide_edges(bm, edges=[e for e in bm.edges if e.calc_length() > .10], cuts=1, use_grid_fill=False); bmesh.ops.triangulate(bm, faces=bm.faces[:])
    me = bpy.data.meshes.new(name); bm.normal_update(); bm.to_mesh(me); bm.free(); n = len(me.vertices); v = np.empty(n*3); me.vertices.foreach_get("co", v); v = v.reshape(-1, 3); nn = np.empty(n*3); me.vertices.foreach_get("normal", nn); nn = nn.reshape(-1, 3)
    v = v+nn*(amp*fbm(v*2.3+seed*7, 4)-amp*.7*np.maximum(0, .45-worley(v*2.6+seed*3)))[:, None]; me.vertices.foreach_set("co", v.ravel()); [me.materials.append(m) for m in mats]; me.shade_smooth(); me.set_sharp_from_angle(angle=math.radians(38)); B.obj(name, me, coll); return me
def blocks(coll, mats, n=8, seed=1, stretch=(1.15, .9, .75), name="KN_block"):
    g = np.random.default_rng(seed)
    for k in range(n): p = g.normal(size=(15, 3)); p /= np.linalg.norm(p, axis=1)[:, None]; p = p*g.uniform(.72, 1.05, (15, 1))*stretch; hull("%s%02d" % (name, k), p, [mats[k % len(mats)]], coll, seed=k+seed*20)
def splinters(coll, mats, n=8, seed=3):
    g = np.random.default_rng(seed)
    for k in range(n):
        m = g.integers(4, 6); a = np.sort(g.uniform(0, 6.28, m)); w = g.uniform(.16, .34); L = 1.; lo = st(np.cos(a)*w, np.sin(a)*w*.7, -L*.55+g.uniform(-.12, .12, m)); hi = st(np.cos(a)*w*.8+.05, np.sin(a)*w*.5, L*.35+g.uniform(-.2, .3, m)); tip = np.array([[g.uniform(-.1, .1), g.uniform(-.1, .1), L*1.05]]); hull("KN_splinter%02d" % k, np.concatenate([lo, hi, tip]), [mats[k % len(mats)]], coll, sub=3, amp=.018, seed=k+50, bev=.018)
def puffs(coll, mat, n=6, sub=7):
    """cauliflower: billows on billows on billows"""
    for k in range(n):
        bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=sub, radius=1); me = bpy.data.meshes.new("KN_puff%d" % k); bm.to_mesh(me); bm.free(); v = np.empty(len(me.vertices)*3); me.vertices.foreach_get("co", v); v = v.reshape(-1, 3)
        q = v+.22*st(*[noise(v*1.6+k*3, s) for s in (1, 2, 3)]); r = np.ones(len(v))*.74; a = .40; f = 1.55
        for o in range(5): w = np.clip(1-worley(q*f+k*5.3, o), 0, 1); r += a*(np.sqrt(np.clip(1-(1-w)**2*1.05, 0, 1))-.55); a *= .47; f *= 2.25; q = q+.10/f*st(*[noise(v*f*.8, 9+o+s) for s in (0, 1, 2)])
        me.vertices.foreach_set("co", (v*r[:, None]*[1.05, 1.05, .92]).ravel()); me.materials.append(mat); me.shade_smooth(); B.obj("KN_puff%d" % k, me, coll)
def tile_data(seed, h=TILE/2, N=192, thick=1.25, chip=1.):
    """one square of thick lake ice: crisp chessboard edge above, broken glassy sides below. top at z 0"""
    a = (np.arange(N)+.5)/N*2*np.pi; c, s = np.cos(a), np.sin(a); sq = 1/np.maximum(np.abs(c), np.abs(s)); rows = [st(c*sq*h*t, s*sq*h*t, 0*a) for t in np.linspace(0, .985, 15)[1:]]; k = [0.]*14
    for d in (.004, .02, .05): rows.append(st(c*sq*h*(.985+.3*d), s*sq*h*(.985+.3*d), 0*a-d*.8)); k.append(.10)
    for z in np.linspace(.09, thick, 26): rows.append(st(c*sq*h*(.992-.05*(z/thick)**2), s*sq*h*(.992-.05*(z/thick)**2), 0*a-z)); k.append(1.)
    for t in (.9, .7, .4): rows.append(st(c*sq*h*t*.93, s*sq*h*t*.93, 0*a-thick*1.03)); k.append(.6)
    V = np.array(rows); K = np.array(k)[:, None]*np.ones((1, N)); q = V+seed*17.3; crack = np.abs(noise(q*np.array([1.2, 1.2, 2.4]), 3)); d = -.10*crack-.10*np.maximum(0, .5-worley(q*1.5, 4))-.035*np.abs(noise(q*4.6, 5)); side = st(c, s, 0*a)[None]*np.ones((len(rows), 1, 1)); V = V+side*(d*K*np.clip(-V[..., 2]/.35, 0, 1)**.6)[..., None]; ch = np.maximum(0, noise(st(c*sq*3+seed*5, s*sq*3, 0*a), 6)-.32)*.35*chip; e = (np.arange(len(rows)) >= 13) & (np.arange(len(rows)) < 20); V[e] -= side[e]*ch[None, :, None]; V[..., 2] += (K == .6)*.10*noise(q*2., 8)
    V[:14, :, 2] += .010*fbm(V[:14]*1.4+seed, 3); V = V.reshape(-1, 3); n = len(V); V = np.concatenate([V, [[0, 0, 0], [0, 0, -thick*1.03]]]); F = grid_faces(len(rows), N, True)[:, ::-1]; j = np.arange(N); l = (len(rows)-1)*N; return V, F, np.concatenate([np.stack([np.full(N, n), j, (j+1) % N], 1), np.stack([np.full(N, n+1), l+(j+1) % N, l+j], 1)])
def frame_data(inner, w, depth, seed=4, N=640):
    """broken ice frame around the gate, front face at z 0"""
    a = (np.arange(N)+.5)/N*2*np.pi; c, s = np.cos(a), np.sin(a); sq = 1/np.maximum(np.abs(c), np.abs(s)); h = inner/2; prof = [(h*.995, -.02), (h+.004, 0.), (h+w*.3, .012), (h+w*.7, .008), (h+w*.96, -.004), (h+w, -.04), (h+w*1.02, -depth*.3), (h+w*.98, -depth*.7), (h+w*.9, -depth), (h+w*.4, -depth), (h*.998, -depth*.95), (h*.996, -depth*.5), (h*.995, -.02)]
    P = [prof[0]]; [P.extend([(A_[0]+(B_[0]-A_[0])*t, A_[1]+(B_[1]-A_[1])*t) for t in np.linspace(0, 1, 6)[1:]]) for A_, B_ in zip(prof[:-1], prof[1:])]; rows = np.array([st(c*sq*r, s*sq*r, 0*a+z) for r, z in P]); q = rows+seed*9.1; out_ = np.array([np.clip((r-h-w*.55)/(w*.4), 0, 1) for r, z in P])[:, None]; d = out_*(.55*w*np.abs(noise(q*2.2, 1))+.35*w*np.abs(noise(q*6., 2))+.7*w*np.maximum(0, noise(st(c*sq*2.2, s*sq*2.2, 0*a), 6)-.25)); rows = rows-st(c, s, 0*a)[None]*d[..., None]; rows[..., 2] += out_*.05*noise(q*5, 7)
    return rows.reshape(-1, 3), grid_faces(len(P), N, True)
def calm_breaks(V, F, cell, it=10):
    """the line between two pieces runs along the triangles in saw teeth: pull its points onto a smooth line before the pieces part (both sides share them, the crack stays closed)"""
    F = np.asarray(F); E = np.sort(np.concatenate([F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 0]]]), 1); c = np.tile(cell, 3); k = E[:, 0].astype(np.int64)*(len(V)+1)+E[:, 1]; o = np.argsort(k, kind="stable"); k, E, c = k[o], E[o], c[o]; m = (k[1:] == k[:-1]) & (c[1:] != c[:-1]); B_ = E[1:][m]; V = np.array(V, float)
    if not len(B_): return V
    deg = np.zeros(len(V)); np.add.at(deg, B_.ravel(), 1); on = deg > 0
    for _ in range(it): s = np.zeros_like(V); np.add.at(s, B_[:, 0], V[B_[:, 1]]); np.add.at(s, B_[:, 1], V[B_[:, 0]]); V[on] += .55*(s[on]/deg[on][:, None]-V[on])
    return V
def shatter(name, V, F, mats, tag, cells, thick, origin, keys, fall, spin, seed=3, power=1., rng=(.4, 1.5), bias=(0, 0, .5), near=2.6, coll=None):
    """a solid surface cut into thick pieces that fly away from origin. F triangles, tag material per triangle"""
    g = np.random.default_rng(seed); N = np.zeros_like(V); fn = np.cross(V[F[:, 1]]-V[F[:, 0]], V[F[:, 2]]-V[F[:, 0]]); [np.add.at(N, F[:, c], fn) for c in range(3)]; N /= np.maximum(1e-9, np.linalg.norm(N, axis=1))[:, None]; c = V[F].mean(1); sc = np.ptp(c, axis=0).max(); ar = np.linalg.norm(fn, axis=1); sd = c[g.choice(len(c), cells, replace=False, p=ar/ar.sum())]; w = c+sc*.035*st(*[noise(c/sc*9, q) for q in (1, 2, 3)])
    from mathutils.kdtree import KDTree
    kd = KDTree(cells); [kd.insert(p, i) for i, p in enumerate(sd)]; kd.balance(); cell = np.array([kd.find(p)[1] for p in w]); V = calm_breaks(V, F, cell); VV, FF, mi, cid = B.shell(V, F, N, cell, thick); mi = np.where(mi == 0, np.concatenate([tag, np.zeros(len(mi)-len(tag), int)]), mi); ctr = np.array([VV[cid == k].mean(0) if (cid == k).any() else (0, 0, 0) for k in range(cells)])
    d = ctr-np.array(origin); L = np.linalg.norm(d, axis=1); d = d/np.maximum(L, 1e-6)[:, None]+np.array(bias); sp = g.uniform(*rng, cells)*power*np.clip(near/np.maximum(L, .3), .25, 1.6); ax = g.normal(size=(cells, 3)); ax /= np.linalg.norm(ax, axis=1)[:, None]
    me = B.mesh(name, VV, FF, mats, mi=mi, attrs=dict(army_rest=VV, ctr=ctr[cid], vel=(d*sp[:, None])[cid], ax=ax[cid], om=(g.uniform(.3, 1.6, cells)*g.choice([-1, 1], cells))[cid]), smooth=False); o = B.obj(name, me, coll); B.fly(o, keys, fall, spin); return o

def plates(name, h, n, th, mats, seed, keys, fall, spin, power=1., bias=(0, 0, .8), rng=(.6, 1.4), coll=None):
    """a square sheet of ice broken into clean straight plates (Voronoi cells with a chamfer). face at z 0. mats: top, side"""
    g = np.random.default_rng(seed); sd = g.uniform(-h, h, (n, 2)); V, F3, F4, mi3, mi4, C, cid = [], [], [], [], [], [], []; k0 = 0
    for i in range(n):
        P = np.array([(-h, -h), (h, -h), (h, h), (-h, h)], float)
        for j in range(n):
            if j == i or len(P) < 3: continue
            m = (sd[i]+sd[j])/2; d = sd[j]-sd[i]; s = (P-m)@d; Q_ = []
            for a in range(len(P)):
                b = (a+1) % len(P)
                if s[a] <= 0: Q_.append(P[a])
                if s[a]*s[b] < 0: Q_.append(P[a]+(P[b]-P[a])*s[a]/(s[a]-s[b]))
            P = np.array(Q_)
        if len(P) < 3: continue
        P = P[np.concatenate([[True], np.linalg.norm(np.diff(P, axis=0), axis=1) > 1e-4])]; c = P.mean(0); L = np.linalg.norm(P-c, axis=1)[:, None]; u = (P-c)/L; ch = np.minimum(.03, L*.2); m = len(P); R_ = [np.c_[P-u*ch, 0*L], np.c_[P-u*.002, 0*L-.03], np.c_[P-u*(.002+.04*g.random((m, 1))), 0*L-th*g.uniform(.8, 1.1, (m, 1))]]; V += [np.concatenate(R_+[[[*c, 0]], [[*c, -th]]])]; j = np.arange(m); j2 = (j+1) % m
        F3 += [np.stack([np.full(m, k0+3*m), k0+j, k0+j2], 1), np.stack([np.full(m, k0+3*m+1), k0+2*m+j2, k0+2*m+j], 1)]; mi3 += [0]*m+[1]*m
        for a in (0, 1): F4.append(np.stack([k0+a*m+j, k0+(a+1)*m+j, k0+(a+1)*m+j2, k0+a*m+j2], 1)); mi4 += [a]*m
        C += [[*c, -th/2]]*(3*m+2); cid += [i]*(3*m+2); k0 += 3*m+2
    V = np.concatenate(V); C = np.array(C); cid = np.array(cid); d = C/np.maximum(.3, np.linalg.norm(C, axis=1))[:, None]+np.array(bias); sp = g.uniform(*rng, n)*power; ax = g.normal(size=(n, 3)); ax /= np.linalg.norm(ax, axis=1)[:, None]; om = g.uniform(.4, 1.8, n)*g.choice([-1, 1], n)
    o = B.obj(name, B.mesh(name, V, [np.concatenate(F3), np.concatenate(F4)], mats, mi=np.array(mi3+mi4), attrs=dict(ctr=C, vel=d*sp[cid][:, None], ax=ax[cid], om=om[cid]), smooth=False), coll); B.fly(o, keys, fall, spin); return o
