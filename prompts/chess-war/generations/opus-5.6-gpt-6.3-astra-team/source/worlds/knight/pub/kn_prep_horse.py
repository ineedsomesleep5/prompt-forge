"""the living horse = body of the Arabian + head, neck and carved mane of the knight piece, one watertight skin -> work/horse.npz"""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kn_boot import *
import bmesh, numpy as np, kn_eye
def ss(a, b, x): t = np.clip((x-a)/(b-a), 0, 1); return t*t*(3-2*t)
for f in ("horse.npz",):
    if os.path.exists(os.path.join(HERE, "work", f)): os.remove(os.path.join(HERE, "work", f))
import kn_rig as K                                      # still the plain Arabian here
def loops_of(bm):
    bd = {}
    for e in bm.edges:
        if e.is_boundary: a, b = e.verts[0].index, e.verts[1].index; bd.setdefault(a, []).append(b); bd.setdefault(b, []).append(a)
    L = []; left = set(bd)
    while left:
        a = left.pop(); l = [a]
        while True:
            nx = [b for b in bd[l[-1]] if b in left]
            if not nx: break
            l.append(nx[0]); left.discard(nx[0])
        L.append(l)
    return sorted(L, key=len, reverse=True)
# ---- head, neck and mane of the piece
wipe(); o = [o for o in imp(os.path.join(ROOT, "downloads/knight/ph/horse_head/horse_head.gltf")) if o.type == "MESH"][0]; bpy.context.view_layer.update(); me = o.data; me.transform(Matrix.Rotation(math.pi, 4, "Z") @ o.matrix_world); bm = bmesh.new(); bm.from_mesh(me); uvl = bm.loops.layers.uv.active; bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-6)
st = [max(bm.verts, key=lambda v: v.co.z)]; seen = set(st)
while st:
    x = st.pop()
    for e in x.link_edges:
        y = e.other_vert(x)
        if y not in seen: seen.add(y); st.append(y)
bmesh.ops.delete(bm, geom=[v for v in bm.verts if v not in seen], context="VERTS")
raw = np.array([v.co[:] for v in bm.verts]); eyes = kn_eye.fit(raw, None)
nh = Vector((0, math.sin(math.radians(10)), math.cos(math.radians(10)))); co = Vector((0, .005, .176)); bmesh.ops.bisect_plane(bm, geom=bm.verts[:]+bm.edges[:]+bm.faces[:], plane_co=co, plane_no=nh, clear_inner=True, dist=1e-7); bmesh.ops.triangulate(bm, faces=bm.faces[:]); bm.verts.index_update()
HV = np.array([v.co[:] for v in bm.verts]); HF = np.array([[v.index for v in f.verts] for f in bm.faces]); HU = np.array([[l[uvl].uv[:] for l in f.loops] for f in bm.faces]); hl = loops_of(bm)[0]
r = np.hypot(HV[:, 1]-.1357, HV[:, 2]-.344); k = (1-ss(.0062, .0105, r))*(np.abs(HV[:, 0]) > .02); HV[:, 0] -= np.sign(HV[:, 0])*k*.0060
SC, ROT = 2.78, math.radians(-7.); PH0 = np.array([0, .092, .380]); A0 = np.array([0, .612, 1.790])
def mp(q): p = (q-PH0)*SC; c, s = math.cos(ROT), math.sin(ROT); return np.stack([p[:, 0], p[:, 1]*c-p[:, 2]*s, p[:, 1]*s+p[:, 2]*c], 1)+A0
HV = mp(HV); C1 = HV[hl]; print("INFO head cut: f %.3f..%.3f z %.3f..%.3f x %.3f" % (C1[:, 1].min(), C1[:, 1].max(), C1[:, 2].min(), C1[:, 2].max(), np.abs(C1[:, 0]).max()), "muzzle", HV[:, 1].max().round(3), "top", HV[:, 2].max().round(3))
# ---- body: sculpted Arabian, neck and tail off
BV = K.V.copy(); bm = bmesh.new(); vs = [bm.verts.new(v) for v in BV]; bm.verts.ensure_lookup_table(); [bm.faces.new([vs[i] for i in t]) for t in K.F]; bm.verts.index_update()
wl = bm.verts.layers.int.new("src"); 
for i, v in enumerate(bm.verts): v[wl] = i
tw = K.W[:, [K.IX["tail_%d" % i] for i in range(1, 6)]].sum(1); bmesh.ops.delete(bm, geom=[f for f in bm.faces if all(tw[v[wl]] > .55 for v in f.verts)], context="FACES"); bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context="VERTS")
wi, fr = np.array([0, .035, 1.318]), np.array([0, .492, 1.125]); d = fr-wi; nb = np.array([0, -d[2], d[1]]); nb /= np.linalg.norm(nb); bmesh.ops.bisect_plane(bm, geom=bm.verts[:]+bm.edges[:]+bm.faces[:], plane_co=tuple(wi), plane_no=tuple(nb), clear_outer=False, clear_inner=False, dist=1e-7)
dead = [v for v in bm.verts if (np.array(v.co)-wi)@nb > 1e-5 and v.co.y > -.12]; bmesh.ops.delete(bm, geom=dead, context="VERTS"); bmesh.ops.triangulate(bm, faces=bm.faces[:]); bm.verts.index_update()
bm.verts.ensure_lookup_table(); L = loops_of(bm); print("INFO body loops", [len(l) for l in L])
BV = np.array([v.co[:] for v in bm.verts]); BF = np.array([[v.index for v in f.verts] for f in bm.faces]); lc = [(l, BV[l].mean(0)) for l in L]; bl = max((q for q in lc if q[1][1] > 0), key=lambda q: len(q[0]))[0]; tl = [l for l, c in lc if c[1] < -.4]
C2 = BV[bl]; print("INFO body cut: n %d f %.3f..%.3f z %.3f..%.3f x %.3f" % (len(bl), C2[:, 1].min(), C2[:, 1].max(), C2[:, 2].min(), C2[:, 2].max(), np.abs(C2[:, 0]).max()), "tail holes", [len(t) for t in tl])
# cap the tail hole
CAP = []; capv = []
for t in tl: c = BV[t].mean(0)+[0, -.02, 0]; capv.append(c); m = len(BV)+len(capv)-1; CAP += [(t[i], t[(i+1) % len(t)], m) for i in range(len(t))]
BV = np.concatenate([BV]+[np.array(capv)]) if capv else BV; CAP = np.array(CAP, int).reshape(-1, 3)
# ---- loft: from the head contour (keeps its vertices) to the body contour, zipped at the end
def frame(C): c = C.mean(0); _, _, vt = np.linalg.svd(C-c); n = vt[2]; n = n*np.sign(n[2]); f = np.array([0, n[2], -n[1]]); f /= np.linalg.norm(f); return c, n, f
c1, n1, f1 = frame(C1); c2, n2, f2 = frame(C2); X = np.array([1., 0, 0])
def pol(C, c, f): return np.arctan2((C-c)@f, C[:, 0]), np.hypot((C-c)@f, C[:, 0])
a1, r1 = pol(C1, c1, f1); 
if np.diff(np.unwrap(a1)).sum() < 0: hl = hl[::-1]; C1 = HV[hl]; a1, r1 = pol(C1, c1, f1)
a2, r2 = pol(C2, c2, f2)
if np.diff(np.unwrap(a2)).sum() < 0: bl = bl[::-1]; C2 = BV[bl]; a2, r2 = pol(C2, c2, f2)
o_ = np.argsort(a2); R2 = lambda a: np.interp((a+np.pi) % (2*np.pi)-np.pi, np.r_[a2[o_]-2*np.pi, a2[o_], a2[o_]+2*np.pi], np.r_[r2[o_], r2[o_], r2[o_]])
def vnorm(V, F): fn = np.cross(V[F[:, 1]]-V[F[:, 0]], V[F[:, 2]]-V[F[:, 0]]); n = np.zeros_like(V); [np.add.at(n, F[:, k], fn) for k in range(3)]; return n/np.maximum(1e-9, np.linalg.norm(n, axis=1))[:, None]
def tang(V, F, l, n, sgn):                              # direction along the surface, away from the kept part
    N = vnorm(V, F)[l]; t = n*sgn-(N@(n*sgn))[:, None]*N; return t/np.linalg.norm(t, axis=1)[:, None]
def per(x, k):
    for _ in range(k): x = (np.roll(x, 1, 0)+2*x+np.roll(x, -1, 0))/4
    return x
t1 = per(tang(HV, HF, hl, n1, -1), 5); q2 = c2+R2(a1)[:, None]*(np.cos(a1)[:, None]*X+np.sin(a1)[:, None]*f2); tb = tang(BV, np.concatenate([BF]), bl, n2, 1); oi = [int(np.argmin(np.abs((a2-a+np.pi) % (2*np.pi)-np.pi))) for a in a1]; t2 = -per(tb[oi], 5)
rows = 9; gap = np.linalg.norm(q2-C1, axis=1)[:, None]; print("INFO gap", gap.min().round(3), gap.max().round(3)); LV, LF = [], []; n0 = len(HV); prev = np.array(hl); N1 = len(hl); base = n0; nx = np.roll(np.arange(N1), -1)
for i in range(1, rows):
    t = i/rows; h = 2*t**3-3*t*t+1, t**3-2*t*t+t, 3*t*t-2*t**3, t**3-t*t; LV.append(h[0]*C1+h[1]*t1*gap*1.0+h[2]*q2+h[3]*t2*gap*1.0); idx = base+np.arange(N1); base += N1; LF += [np.stack([prev, idx, idx[nx]], 1), np.stack([prev, idx[nx], prev[nx]], 1)]; prev = idx
V = np.concatenate([HV]+LV+[BV]); bo = base; bidx = np.array(bl)+bo                                                     # zipper prev (angles a1) - body loop (angles a2)
i0 = int(np.argmin(a1 % (2*np.pi))); j0 = int(np.argmin(np.abs((a2-a1[i0]+np.pi) % (2*np.pi)-np.pi))); A = np.unwrap(np.roll(a1, -i0)); BB = np.unwrap(np.roll(a2, -j0)); BB += np.round((A[0]-BB[0])/(2*np.pi))*2*np.pi; pi_, bi_ = np.roll(prev, -i0), np.roll(bidx, -j0); A = np.r_[A, A[0]+2*np.pi]; BB = np.r_[BB, BB[0]+2*np.pi]; pi_ = np.r_[pi_, pi_[0]]; bi_ = np.r_[bi_, bi_[0]]; i = j = 0; ZF = []
while i < len(A)-1 or j < len(BB)-1:
    if j == len(BB)-1 or (i < len(A)-1 and A[i+1] <= BB[j+1]): ZF.append((pi_[i], bi_[j], pi_[i+1])); i += 1
    else: ZF.append((pi_[i], bi_[j], bi_[j+1])); j += 1
LF = np.concatenate(LF+[np.array(ZF)]); cen = V[LF].mean(1); fn = np.cross(V[LF[:, 1]]-V[LF[:, 0]], V[LF[:, 2]]-V[LF[:, 0]]); cc = (c1+c2)/2
if ((cen-cc)*fn).sum() < 0: LF = LF[:, ::-1]
if len(CAP):
    q = CAP+bo; fn = np.cross(V[q[:, 1]]-V[q[:, 0]], V[q[:, 2]]-V[q[:, 0]]); q = q[:, ::-1] if fn[:, 1].sum() > 0 else q; CAPF = q
else: CAPF = np.zeros((0, 3), int)
EV, EF, EM = [], [], []; n0 = len(V)
for sd in (1, -1):
    m_ = eyes[sd][2]; c_ = m_-np.array([sd*.92, .30*-1*-1, 0])/np.linalg.norm([.92, .30])*.0112*.86; v, q, mt = kn_eye.eye(sd, c_, .0112); q = np.concatenate([q[:, [0, 1, 2]], q[:, [0, 2, 3]]]); EV.append(mp(v)); EF.append(q+n0); EM.append(np.r_[mt, mt]); n0 += len(v)
F = np.concatenate([HF, LF, BF+bo, CAPF]+EF); M = np.concatenate([np.full(len(HF), 3), np.zeros(len(LF)+len(BF)+len(CAPF), int)]+[np.array([0, 1, 4])[e] for e in EM]).astype(np.int32); V = np.concatenate([V]+EV); U = np.zeros((len(F), 3, 2), np.float32); U[:len(HF)] = HU
# ---- melt the seam: smooth a band around the loft (the skin is welded, so this closes every ledge)
lofti = np.arange(len(HV), len(HV)+sum(map(len, LV))); kd0 = __import__("mathutils").kdtree.KDTree(len(lofti)); [kd0.insert(V[i], k) for k, i in enumerate(lofti)]; kd0.balance(); ne = len(V)-sum(map(len, EV)); dist = np.array([kd0.find(v)[2] for v in V[:ne]]+[9.]*(len(V)-ne)); band = 1-ss(.012, .085, dist); band[V[:, 1] < -.05] *= .6
hair = np.zeros(len(V), bool); hair[:len(HV)] = V[:len(HV), 1] < np.interp(V[:len(HV), 2], [1.25, 1.45, 1.8], [.13, .22, .40]); band[hair] *= .35
E_ = np.unique(np.sort(np.concatenate([F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 0]]]), 1), axis=0); cn = np.maximum(1, np.bincount(E_.ravel(), minlength=len(V)))[:, None]
for it in range(90):
    S = np.zeros_like(V); np.add.at(S, E_[:, 0], V[E_[:, 1]]); np.add.at(S, E_[:, 1], V[E_[:, 0]]); V = V+(S/cn-V)*(band*.6)[:, None]
# ---- weights: nearest point of the Arabian, then blurred; the head is rigid, the ears turn
from mathutils import kdtree
kd = kdtree.KDTree(len(K.V)); [kd.insert(v, i) for i, v in enumerate(K.V)]; kd.balance(); W = np.array([K.W[kd.find(v)[1]] for v in V])
nh_, nb_ = len(HV)+sum(map(len, LV)), len(BV); IX = K.IX; isn = np.zeros(len(V), bool); isn[:nh_] = True
def along(n0, n1): a, b = K.HEAD[IX[n0]], K.HEAD[IX[n1]]; return (V-a)@(b-a)/((b-a)@(b-a))
# neck weights by height along the neck: spine_4 -> 5 -> 6 -> head
ch = ["spine_4", "spine_5", "spine_6", "head"]; P = np.array([K.HEAD[IX[n]] for n in ch]); axis = P[-1]-P[0]; t = (V-P[0])@axis/(axis@axis); tk = (P-P[0])@axis/(axis@axis); NW = np.zeros_like(W); cent = np.r_[(tk[:-1]+tk[1:])/2, tk[-1]+.02]; s_ = np.interp(t, cent, np.arange(4)); lo = np.floor(s_).astype(int); hi = np.minimum(lo+1, 3); u = s_-lo; u = u*u*(3-2*u); II = np.array([IX[n] for n in ch]); NW[np.arange(len(V)), II[lo]] += 1-u; NW[np.arange(len(V)), II[hi]] += u
poll = np.array([0, .575, 1.79]); thr = np.array([0, .545, 1.47]); e = thr-poll; nn = np.array([0, -e[2], e[1]]); nn /= np.linalg.norm(nn); hd = ss(-.05, .06, (V-poll)@nn)*ss(1.36, 1.47, V[:, 2]); H1 = np.zeros_like(W); H1[:, IX["head"]] = 1; NW = NW*(1-hd[:, None])+H1*hd[:, None]
kk = ss(1.06, 1.30, V[:, 2])*isn; W = W*(1-kk[:, None])+NW*kk[:, None]; tb_ = [IX["tail_%d" % i] for i in range(1, 6)]; W[:, IX["hips"]] += W[:, tb_].sum(1); W[:, tb_] = 0; W[:, IX["mouth"]] *= 0; W /= W.sum(1)[:, None]
ed = np.concatenate([F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 0]]]); fix = hd > .999
for _ in range(6):
    S = W.copy(); c = np.ones(len(V)); np.add.at(S, ed[:, 0], W[ed[:, 1]]); np.add.at(S, ed[:, 1], W[ed[:, 0]]); np.add.at(c, ed.ravel(), 1); S /= c[:, None]; S[fix] = W[fix]; W = S
for sd in "lr":                                         # ears
    b = K.HEAD[IX["ear_"+sd]]; tip = K.TAIL[IX["ear_"+sd]]; sg = -1 if sd == "r" else 1
    q = ss(1.80, 1.86, V[:, 2])*(V[:, 0]*b[0] > 0)*(np.abs(V[:, 0]) > .02)*(np.arange(len(V)) < len(HV))*(V[:, 1] > .52); W *= (1-q)[:, None]; W[:, IX["ear_"+sd]] += q
W[len(V)-sum(map(len, EV)):] = 0; W[len(V)-sum(map(len, EV)):, IX["head"]] = 1; W /= W.sum(1)[:, None]
print("INFO horse", len(V), "verts", len(F), "faces"); np.savez_compressed(os.path.join(HERE, "work", "horse.npz"), V=V.astype(np.float32), F=F.astype(np.int32), W=W.astype(np.float32), M=M, U=U, nh=len(HV), loft=nh_)
