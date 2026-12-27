"""builds shared/pieces/knight_data.npz from the Poly Haven horse head: re-posed, cut, lofted onto the common foot"""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kn_boot import *
import bmesh, numpy as np, army
OUT = os.path.join(ROOT, "shared", "pieces")
def ss(a, b, x): t = np.clip((x-a)/(b-a), 0, 1); return t*t*(3-2*t)
wipe(); s = bpy.context.scene
o = [o for o in imp(os.path.join(ROOT, "downloads/knight/ph/horse_head/horse_head.gltf")) if o.type == "MESH"][0]; bpy.context.view_layer.update()
me = o.data; me.transform(o.matrix_world); bm = bmesh.new(); bm.from_mesh(me); uvl = bm.loops.layers.uv.active
bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-6)
# islands: drop the block
seen = set(); isl = []
for v in bm.verts:
    if v in seen: continue
    st = [v]; seen.add(v); g = []
    while st:
        x = st.pop(); g.append(x)
        for e in x.link_edges:
            y = e.other_vert(x)
            if y not in seen: seen.add(y); st.append(y)
    isl.append(g)
for g in isl: z = [v.co.z for v in g]; y = [v.co.y for v in g]; print("INFO island", len(g), "z %.3f %.3f y %.3f %.3f x %.3f %.3f" % (min(z), max(z), min(y), max(y), min(v.co.x for v in g), max(v.co.x for v in g)))
big = max(isl, key=len); bmesh.ops.delete(bm, geom=[v for g in isl if max(v.co.z for v in g) < .075 for v in g], context="VERTS")
ZC = .182
bmesh.ops.bisect_plane(bm, geom=bm.verts[:]+bm.edges[:]+bm.faces[:], plane_co=(0, 0, ZC), plane_no=(0, 0, 1), clear_inner=True, dist=1e-7)
bmesh.ops.triangulate(bm, faces=bm.faces[:]); bm.verts.ensure_lookup_table(); bm.verts.index_update()
V = np.array([v.co[:] for v in bm.verts]); F = np.array([[v.index for v in f.verts] for f in bm.faces]); UV = np.array([[l[uvl].uv[:] for l in f.loops] for f in bm.faces])
# boundary loops
bd = {}
for e in bm.edges:
    if e.is_boundary: a, b = e.verts[0].index, e.verts[1].index; bd.setdefault(a, []).append(b); bd.setdefault(b, []).append(a)
loops = []; left = set(bd)
while left:
    a = left.pop(); L = [a]
    while True:
        nx = [b for b in bd[L[-1]] if b in left]
        if not nx: break
        L.append(nx[0]); left.discard(nx[0])
    loops.append(L)
loops.sort(key=len, reverse=True); print("INFO boundary loops", [(len(l), V[l].mean(0).round(3).tolist()) for l in loops])
loop = loops[0]
# ---- pose: forward = +Y
V0 = V.copy(); _r = np.hypot(-V[:, 1]-.1357, V[:, 2]-.344); _k = (1-ss(.0062, .0105, _r))*(np.abs(V[:, 0]) > .02); V[:, 0] -= np.sign(V[:, 0])*_k*.0060
P = V.copy(); P[:, 1] *= -1; P[:, 0] *= -1; f, z = P[:, 1].copy(), P[:, 2].copy()
poll = np.array([.086, .352]); thr = np.array([.079, .274]); n = np.array([(poll-thr)[1], -(poll-thr)[0]]); n /= np.linalg.norm(n)
d = (f-thr[0])*n[0]+(z-thr[1])*n[1]; w = ss(-.050, .040, d)*ss(.215, .268, z)
a = -math.radians(TUCK := 17)*w; rf, rz = f-poll[0], z-poll[1]; P[:, 1] = poll[0]+rf*np.cos(a)-rz*np.sin(a); P[:, 2] = poll[1]+rf*np.sin(a)+rz*np.cos(a)
# arch: push the crest up and forward a little
K = 1.30; ZT = .72; top = P[:, 2].max(); zz = P[:, 2]
yc = V[loop][:, 1].mean()*-1; NZ0 = ZT-(top-ZC)*K*1.10
P[:, 0] *= K*1.04; P[:, 1] = (P[:, 1]-yc)*K-.004; P[:, 2] = NZ0+(zz-ZC)*K*1.10
# ---- foot and collar
R = .19; pr = army.base(R, .118, .150); army.collar(pr, .108, .132); ztop = pr.end[1]; print("INFO collar top %.3f  neck cut %.3f  head depth %.3f..%.3f" % (ztop, NZ0, P[:, 1].min(), P[:, 1].max()))
# ---- loft from the cut to the collar
L = np.array(loop); C = P[L]; cc = C.mean(0); ang = np.arctan2(C[:, 1]-cc[1], C[:, 0]-cc[0])
if np.sum(np.diff(np.unwrap(ang))) < 0: L = L[::-1]; C = P[L]; ang = np.arctan2(C[:, 1]-cc[1], C[:, 0]-cc[0])
print("INFO cut contour x %.3f y %.3f..%.3f n %d" % (np.abs(C[:, 0]).max(), C[:, 1].min(), C[:, 1].max(), len(L)))
rows = 30; rc = .112; new = []; prev = L; FL = []; nv = len(P); N = len(L)
FN = np.cross(P[F[:, 1]]-P[F[:, 0]], P[F[:, 2]]-P[F[:, 0]]); VN = np.zeros_like(P)
for k in range(3): np.add.at(VN, F[:, k], FN)
VN = VN[L]; VN /= np.linalg.norm(VN, axis=1)[:, None]; VN *= np.sign((VN[:, 0]*np.cos(ang)+VN[:, 1]*np.sin(ang)).mean())
def per(x, k):          # periodic low pass
    for _ in range(k): x = (np.roll(x, 1)+2*x+np.roll(x, -1))/4
    return x
au = np.unwrap(ang); uni = au[0]+np.arange(N)/N*2*np.pi; uni += (au-uni).mean(); r0 = np.hypot(C[:, 0]-cc[0], C[:, 1]-cc[1])
dz = NZ0-(ztop-.004); slope = per(np.clip(VN[:, 2]/np.maximum(.3, np.hypot(VN[:, 0], VN[:, 1])), -.35, .9), 6)*dz; print("INFO slope", slope.min()/dz, slope.max()/dz, "dz", dz)
for r in range(1, rows+1):
    t = r/rows; a = au+(uni-au)*ss(0, .6, t); c = cc[:2]*(1-ss(0, 1, t)); fr = np.maximum(0, np.sin(a))**1.4; bk = np.maximum(0, -np.sin(a))**1.6; sd = np.cos(a)**2
    R0 = per(r0, int(40*ss(0, .5, t))); h00 = 2*t**3-3*t*t+1; h10 = t**3-2*t*t+t; h01 = 1-h00; h11 = t**3-t*t
    rr = h00*R0+h10*slope*.8+h01*rc+h11*(.030)
    rr = rr+np.sin(np.pi*min(1, t*1.05)**.8)*(.020*fr+.004*sd-.010*bk)-.010*np.exp(-((t-.88)/.085)**2)+.004*np.exp(-((t-1)/.03)**2)
    q = np.stack([c[0]+rr*np.cos(a), c[1]+rr*np.sin(a), C[:, 2]*(1-t)+(ztop-.004)*t], 1)
    new.append(q); idx = np.arange(N)+nv; nv += N; nxt = np.roll(np.arange(N), -1); FL.append(np.stack([prev, idx, idx[nxt], prev[nxt]], 1)); prev = idx
P = np.concatenate([P]+new); FL = np.concatenate(FL)
# orientation check of loft
q = FL[len(FL)//2]; nn = np.cross(P[q[1]]-P[q[0]], P[q[2]]-P[q[0]]); cen = P[q].mean(0)
if nn[:2]@cen[:2] < 0: FL = FL[:, ::-1]
# eyes: eyeball faces (found by position, both sides)
cen = P[F].mean(1); EYE = np.zeros(len(F), bool)
import kn_eye
SRC = V0*np.array([-1, -1, 1.])                          # x, f, z of the source
fitd = kn_eye.fit(SRC, F); print("INFO eyes", {k: (v[0].round(4).tolist(), round(v[1], 4), v[2].round(4).tolist()) for k, v in fitd.items()})
def warp(q):                                            # the same pose as the head: at the eye the bend is complete
    f, z = q[:, 1], q[:, 2]; a = -math.radians(TUCK); rf, rz = f-poll[0], z-poll[1]; y = poll[0]+rf*np.cos(a)-rz*np.sin(a); zz = poll[1]+rf*np.sin(a)+rz*np.cos(a); return np.stack([q[:, 0]*K*1.04, (y-yc)*K-.004, NZ0+(zz-ZC)*K*1.10], 1)
EV, EF, EM = [], [], []; n0 = 0
for sd in (1, -1):
    c_, R_, m_ = fitd[sd]; R_ = .0112; c_ = m_-np.array([sd*.92, .30, 0])/np.linalg.norm([.92, .30])*R_*.86; v, q, mt = kn_eye.eye(sd, c_, R_); EV.append(warp(v)); EF.append(q+n0); EM.append(mt); n0 += len(v)
EV, EF, EM = np.concatenate(EV), np.concatenate(EF), np.concatenate(EM)
np.savez_compressed(os.path.join(HERE, "work", "piece_raw.npz"), V=P, F=F, UV=UV, FL=FL, cen=cen)
# ---- meshes per lod
def tri_mesh(name, V, F, UV, FL):
    m = bpy.data.meshes.new(name); m.from_pydata(V.tolist(), [], F.tolist()+FL.tolist()); u = m.uv_layers.new(name="UVMap"); arr = np.zeros((len(m.loops), 2), np.float32); arr[:len(F)*3] = UV.reshape(-1, 2); u.data.foreach_set("uv", arr.ravel())
    mi = np.zeros(len(m.polygons), np.int32); mi[:len(F)] = np.where(EYE, 2, 1); m.polygons.foreach_set("material_index", mi); [m.materials.append(None) for _ in range(3)]; m.shade_smooth(); m.update(); return m
base = tri_mesh("h", P, F, UV, FL); D = {}
def ev(me, mods):
    ob = bpy.data.objects.new("t", me); s.collection.objects.link(ob)
    for ty, kw in mods:
        md = ob.modifiers.new(ty, ty)
        for k, v in kw.items(): setattr(md, k, v)
    bpy.context.view_layer.update(); r = bpy.data.meshes.new_from_object(ob.evaluated_get(bpy.context.evaluated_depsgraph_get())); bpy.data.objects.remove(ob); return r
for lod, mods in ((0, [("SUBSURF", dict(levels=2, render_levels=2))]), (1, []), (2, [("DECIMATE", dict(ratio=.062))])):
    m = ev(base, mods) if mods else base; bm = bmesh.new(); bm.from_mesh(m); bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 4]); bm.to_mesh(m); bm.free()
    v = np.empty(len(m.vertices)*3, np.float32); m.vertices.foreach_get("co", v); tot = np.empty(len(m.polygons), np.int32); m.polygons.foreach_get("loop_total", tot); mi = np.empty(len(m.polygons), np.int32); m.polygons.foreach_get("material_index", mi)
    lv = np.empty(len(m.loops), np.int32); m.loops.foreach_get("vertex_index", lv); uv = np.empty(len(m.loops)*2, np.float32); m.uv_layers.active.data.foreach_get("uv", uv)
    if lod < 2: D.update({"ev": EV.astype(np.float32), "ef": EF.astype(np.int32), "em": EM.astype(np.int32)})
    D.update({"v%d" % lod: v.reshape(-1, 3), "t%d" % lod: tot, "l%d" % lod: lv, "u%d" % lod: uv.reshape(-1, 2).astype(np.float32), "m%d" % lod: mi}); print("INFO lod", lod, len(m.vertices), "verts", len(tot), "faces")
np.savez_compressed(os.path.join(OUT, "knight_data.npz"), ztop=ztop, **D); print("INFO saved")
