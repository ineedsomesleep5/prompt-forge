r"""THE ROOK. Owner: rook. For everybody.
    import sys; sys.path[:0] = [r"{{FOLDER}}\shared", r"{{FOLDER}}\shared\pieces"]
    import rook; ob = rook.build("b", 0, "XX_rook_b")      # side "w"/"b", lod 0 (~390k faces) / 1 (~25k) / 2 (~1.4k)
One joined mesh, ONE closed watertight skin (safe for bisect, boolean, cutting), foot centre on the origin, stands on z = 0, height 0.62,
base diameter 0.38 (king = 1.0), six merlons, one of them faces +Y. Slots: 0 stone, 1 inlay, 2 inside (army.py). Scale the object yourself.
Useful numbers (piece units): rook.H .62, rook.RB .19, rook.Z_GAP floor of the gaps, rook.Z_WELL floor inside the crown, rook.R_CROWN outside, rook.R_IN inside of the crown.
Test: blender -b --python shared/pieces/rook.py -- test"""
import bpy, os, sys, math
import numpy as np
from math import pi
HERE = os.path.dirname(os.path.abspath(__file__)) if "__file__" in globals() else r"{{FOLDER}}\shared\pieces"
if os.path.dirname(HERE) not in sys.path: sys.path.insert(0, os.path.dirname(HERE))
import army
H, RB = .62, .19
R_NECK, Z_COL = .0965, .405
Z_FLARE, Z_DRUM = .4470, .5000
R_CROWN, R_IN = .1330, .0960
Z_GAP, Z_WELL = .5740, .5560
MERLONS, FILL = 6, .64           # six merlons, each takes 64 % of its 60 degrees

def profile():
    """everything up to the crown wall at Z_GAP (outside)"""
    p = army.base(RB, R_NECK+.004, .255); p.curve(R_NECK+.001, .30, R_NECK, .36, R_NECK, Z_COL, n=24)
    army.collar(p, .092, .1240)                                                     # ends near z = .452
    z = p.end[1]; p.line(.0935, z+.002); p.curve(.097, z+.020, .112, z+.034, .1255, Z_DRUM-.006, n=30)
    p.line(.1255, Z_DRUM-.003).line(.1350, Z_DRUM-.003, bev=.002).line(.1350, Z_DRUM+.006, bev=.002).line(.1315, Z_DRUM+.0075)
    p.line(.1315, Z_DRUM+.0135, 1).line(R_CROWN, Z_DRUM+.0145, bev=.0008).line(R_CROWN, Z_GAP); return p
def crown():
    """outline of a merlon from the outside gap level over the top to the inside gap level"""
    q = army.Prof(R_CROWN, Z_GAP); q.line(R_CROWN, H-.0135).line(R_CROWN+.0035, H-.0115, bev=.0012).line(R_CROWN+.0035, H-.0020, bev=.0016).line(R_CROWN+.0010, H, bev=.0014)
    q.line(R_IN, H, bev=.0024).line(R_IN, Z_GAP); return q
def well():
    q = army.Prof(R_IN, Z_GAP); q.line(R_IN, Z_WELL+.0035).line(R_IN-.0035, Z_WELL, bev=.0015).line(.050, Z_WELL).line(.050, Z_WELL+.0012).line(.046, Z_WELL+.0012, 1).line(.046, Z_WELL).line(0., Z_WELL); return q

def _cut(p, lod, step):
    """flatten + simplify + cut long steps -> points, slot per segment"""
    P, M = p.flat(4 if lod == 0 else 2); out, mo, i = [P[0]], [], 0
    while i < len(M):
        j = i
        while j < len(M) and M[j] == M[i]: j += 1
        Q = army._rdp(P[i:j+1], army.TOL[lod])
        for a, b in zip(Q, Q[1:]):
            k = max(1, int(math.ceil(np.linalg.norm(b-a)/step)))
            for t in range(1, k+1): out.append(a+(b-a)*t/k); mo.append(int(M[i]))
        i = j
    return np.array(out), np.array(mo)
def _ss(x, a, b): t = np.clip((x-a)/(b-a), 0, 1); return t*t*(3-2*t)

def build(side="w", lod=0, name="rook", collection=None):
    step = {0: .00172, 1: .0076, 2: .2}[lod]; nm = {0: 57, 1: 12, 2: 3}[lod]; ng = {0: 32, 1: 6, 2: 1}[lod]; nb = {0: 3, 1: 1, 2: 0}[lod]
    A, ma = _cut(profile(), lod, step*(1. if lod else 1.15)); B, mb = _cut(crown(), lod, step); C, mc = _cut(well(), lod, step*(2.2 if lod == 0 else 1.6 if lod == 1 else 1))
    B[:, 1] = np.maximum(B[:, 1], Z_GAP); nA, nB = len(A), len(B); P = np.concatenate([A, B[1:], C[1:]]); M = np.concatenate([ma, mb, mc]); L = len(P)
    sB = np.r_[0, np.cumsum(np.linalg.norm(np.diff(B, axis=0), axis=1))]; sB /= sB[-1]; gap = np.stack([R_CROWN+(R_IN-R_CROWN)*sB, np.full(nB, Z_GAP)], 1)
    half = pi/MERLONS*FILL; cols = []; kinds = []                                    # angle, 0 = merlon, 1 = gap, else inset step of the round corner
    bv = {0: .0021, 1: .0030, 2: 0}[lod]
    for m in range(MERLONS):
        c = pi/2+m*2*pi/MERLONS; e = half-bv/R_CROWN; cols += list(c+np.linspace(-e, e, nm+1)); kinds += [("m", 0.)]*(nm+1)
        for j in range(1, nb+1): t = j/nb*pi/2; cols.append(c+e+bv/R_CROWN*math.sin(t)); kinds.append(("m", bv*(1-math.cos(t))))
        g0, g1 = c+half, c+2*pi/MERLONS-half; cols += list(np.linspace(g0, g1, ng+1)); kinds += [("g", 0.)]*(ng+1)
        for j in range(nb, 0, -1): t = j/nb*pi/2; cols.append(c+2*pi/MERLONS-e-bv/R_CROWN*math.sin(t)); kinds.append(("m", bv*(1-math.cos(t))))
    a = np.array(cols); n = len(a); R = np.repeat(P[:, 0:1], n, 1); Z = np.repeat(P[:, 1:2], n, 1); ib = slice(nA-1, nA-1+nB)
    mid = (R_CROWN+R_IN)/2
    for j, (k, d) in enumerate(kinds):
        if k == "g": R[ib, j], Z[ib, j] = gap[:, 0], gap[:, 1]
        elif d > 0:
            r, z = B[:, 0], B[:, 1]; w = _ss(z, Z_GAP, Z_GAP+.004); R[ib, j] = r+np.where(r > mid, -d, d)*w; Z[ib, j] = np.minimum(z, H-d)
    if lod < 2:                                                                     # carving
        th = np.repeat(a[None], L, 0); r0, z0 = P[:, 0][:, None], P[:, 1][:, None]; outer = (np.arange(L) < nA-1+nB//2)[:, None]; D = np.zeros_like(R)
        zc0, zc1 = Z_FLARE+.012, Z_DRUM-.006; k = 24; w = _ss(z0, zc0, zc0+.010)*(1-_ss(z0, zc1-.0035, zc1-.0005))*outer    # corbel table under the crown
        lob = np.abs(np.sin(th*k/2)); D -= w*(1-_ss(lob, .34, .62))*.0085
        zz0, zz1 = .205, .392; fl = 16; w = _ss(z0, zz0, zz0+.012)*(1-_ss(z0, zz1-.012, zz1))*outer                       # shallow flutes on the shaft
        lob = np.abs(np.sin(th*fl/2)); D -= w*_ss(lob, .30, .95)*.0036
        V_j = 0
        if lod == 0:                                                                # masonry joints on the drum, arrow slits in the merlons
            for zj in (Z_DRUM+.0375, Z_DRUM+.0605): D -= np.exp(-((z0-zj)/.00095)**2)*.0014*outer
            row = np.where(z0 < Z_DRUM+.0375, 0, np.where(z0 < Z_DRUM+.0605, 1, 2)); nk = 30; ph = (th*nk/(2*pi)+.5*(row % 2)); dd = np.abs(ph-np.round(ph))*2*pi/nk*R_CROWN
            D -= np.exp(-(dd/.00095)**2)*.0014*outer*(z0 > Z_DRUM+.0155)*(z0 < H-.0135)
        rel = (th-pi/2+pi/MERLONS) % (2*pi/MERLONS)-pi/MERLONS; dx = np.abs(rel)*R_CROWN; isM = np.array([k == "m" for k, _ in kinds])[None]
        slit = ((dx < .0034) & (z0 > Z_GAP-.034) & (z0 < H-.0165) & outer & (r0 > .128)); slit = slit & isM & (r0 < R_CROWN+.002)
        if lod == 0: D = np.where(slit, -.0052, D)
        R = R+D
    X = np.stack([R*np.cos(a)[None], R*np.sin(a)[None], Z], -1); lo, hi = P[0, 0] < 1e-6, P[-1, 0] < 1e-6; ring = np.arange(1 if lo else 0, L-1 if hi else L); V = X[ring].reshape(-1, 3)
    i, j = np.meshgrid(np.arange(len(ring)-1), np.arange(n), indexing="ij"); q = i*n; jn = (j+1) % n; F = np.stack([q+j, q+jn, q+n+jn, q+n+j], -1).reshape(-1, 4); s = ring[0]
    mi = np.repeat(M[s:s+len(ring)-1], n)
    if lod == 0:
        sl = slit[ring]; f = (sl[:-1] & sl[1:]); f = f & f[:, jn[0]]; mi = np.where(f.reshape(-1), 1, mi)
    jj = np.arange(n); T = []; tm = []
    if lo: V = np.concatenate([V, [[0, 0, P[0, 1]]]]); T.append(np.stack([np.full(n, len(V)-1), (jj+1) % n, jj], -1)); tm.append(np.zeros(n, int))
    if hi: V = np.concatenate([V, [[0, 0, P[-1, 1]]]]); b = (len(ring)-1)*n; T.append(np.stack([np.full(n, len(V)-1), b+jj, b+(jj+1) % n], -1)); tm.append(np.full(n, M[-1]))
    if lod < 2:
        ed = [(RB, .175*RB), (RB, .175*RB), (RB, .035*RB), (.952*RB, .26*RB), (.80*RB, .60*RB), (R_CROWN+.0035, H-.002), (R_CROWN+.0035, H-.002), (R_CROWN+.0035, H-.002), (.1350, Z_DRUM+.005)]
        army.chip(V, ed, 60 if lod == 0 else 12, 11, (.004, .020) if lod == 0 else (.010, .020))
    me = army.mesh(name, V, [F]+([np.concatenate(T)] if T else []), army.slots(side, lod), np.concatenate([mi]+tm), sharp=32)
    return army.obj(name, me, collection)

if __name__ == "__main__" and "test" in sys.argv:
    if sys.platform == "win32":
        import ctypes; k = ctypes.windll.kernel32; k.SetPriorityClass(k.GetCurrentProcess(), 0x4000)
    import ramgate, look, time; ramgate.enter(); t0 = time.time()
    s = bpy.context.scene
    for o in list(bpy.data.objects): bpy.data.objects.remove(o)
    import bmesh
    for i, (sd, l, x, y) in enumerate((("w", 0, -.19, 0), ("b", 0, .24, .16), ("w", 1, -.50, .75), ("b", 1, -.05, .85), ("w", 2, .35, .95), ("b", 2, .68, .95))):
        t = time.time(); o = build(sd, l, "RKT_%s%d" % (sd, l)); o.location = (x, y, 0); o.rotation_euler.z = math.pi+.35*(i == 0)-.2*(i == 1)
        b = bmesh.new(); b.from_mesh(o.data); print("ROOK", sd, l, len(o.data.polygons), "faces, open edges", sum(not e.is_manifold for e in b.edges), "volume %.5f" % b.calc_volume(signed=True), "dims", [round(v, 3) for v in o.dimensions], "%.1fs" % (time.time()-t), flush=True); b.free()
    bpy.ops.mesh.primitive_plane_add(size=20); g = bpy.context.object; m = bpy.data.materials.new("g"); m.use_nodes = True; m.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (.35, .30, .24, 1); m.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = .4; g.data.materials.append(m)
    w = bpy.data.worlds.new("w"); s.world = w; w.use_nodes = True; w.node_tree.nodes["Background"].inputs[0].default_value = (.45, .6, .85, 1); w.node_tree.nodes["Background"].inputs[1].default_value = .7
    l = bpy.data.lights.new("s", "SUN"); l.energy = 4; l.angle = .02; l.color = (1, .9, .75); lo = bpy.data.objects.new("s", l); lo.rotation_euler = (math.radians(52), 0, math.radians(-50)); s.collection.objects.link(lo)
    c = bpy.data.cameras.new("c"); c.lens = 50; co = bpy.data.objects.new("c", c); s.collection.objects.link(co); s.camera = co
    from mathutils import Vector
    co.location = (.12, -1.75, .62); co.rotation_euler = (Vector((.03, .1, .30))-co.location).to_track_quat("-Z", "Y").to_euler(); c.clip_start = .01
    look.gpu(s); look.apply(s, "rook", 48, False); s.render.resolution_percentage = 100
    out = os.path.join(os.path.dirname(os.path.dirname(HERE)), "worlds", "rook", "tests", "piece.png"); s.render.filepath = out; t = time.time(); bpy.ops.render.render(write_still=True); print("RENDER %.1fs -> %s, total %.0fs" % (time.time()-t, out, time.time()-t0), flush=True)
