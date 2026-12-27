r"""THE BISHOP. Owner: bishop. For everybody.
    import sys; sys.path[:0] = [r"{{FOLDER}}\shared", r"{{FOLDER}}\shared\pieces"]
    import bishop; ob = bishop.build("w", 0, "XX_bishop_w")     # side "w"/"b", lod 0 (~290k faces) / 1 (~20k) / 2 (~1k)
One joined mesh, foot centre on the origin, stands on z = 0, height 0.78, base diameter 0.36 (king = 1.0), +Y forward. Scale the object yourself.
Slots (army.py): 0 stone, 1 inlay, 2 inside (the walls of the slit, so army.set_glow(ob, 1) lights the slit).
The slit is a plane through (0, y, SLIT_Z) that contains the Y direction and rises towards +X at SLIT_DEG: seen from the front it is a diagonal cut.
Test: blender -b --python shared/pieces/bishop.py -- test"""
import bpy, bmesh, math, os, sys
import numpy as np
from math import pi
HERE = os.path.dirname(os.path.abspath(__file__)) if "__file__" in globals() else r"{{FOLDER}}\shared\pieces"
if os.path.dirname(HERE) not in sys.path: sys.path.insert(0, os.path.dirname(HERE))
import army
H, RB = .78, .18
SLIT_Z, SLIT_DEG, SLIT_W, SLIT_IN = .600, 38.0, .0150, -.018       # SLIT_IN: how far past the axis the slot reaches
Z_STEM0, Z_STEM1, Z_COL, R_COL = .205, .375, .430, .1130

def profile():
    p = army.base(RB, .066, .245)
    p.curve(.0600, .300, .0560, .345, .0560, .392, n=30); p.curve(.0560, .412, .0585, .424, .0660, Z_COL, n=14)
    army.collar(p, .058, R_COL)                                                     # great collar, ends near z = .473
    z = p.end[1]; p.line(.0600, z+.001); p.curve(.0535, z+.006, .0530, z+.018, .0590, z+.029, n=18); z += .029      # throat with the pearls
    p.line(.0680, z+.0012, bev=.0006); p.bulge(z+.0125, .0060, .0680, m=1); p.line(.0630, z+.0137, bev=.0006); z += .0137             # inlaid ring under the mitre
    p.line(.0630, z+.002); a = z+.002
    p.curve(.0790, a+.010, .0905, a+.036, .0905, .592, n=44); p.curve(.0905, .640, .0640, .682, .0335, .7180, n=60)                    # the mitre
    p.curve(.0255, .7275, .0170, .7300, .0140, .7340, n=12)
    c, r = .7570, .0230; b = math.degrees(math.asin((.7340-c)/r+1e-9)) if abs(.7340-c) < r else -60; b = -52.
    p.arc(0, c, r, r, b, 90, n=26); p.p[-1] = (0., c+r); return p

def _tube(C, r, k):
    C = np.asarray(C, float); n = len(C); T = np.gradient(C, axis=0); T /= np.linalg.norm(T, axis=1)[:, None]+1e-12
    A = np.cross(T, [0, 0, 1.]); bad = np.linalg.norm(A, axis=1) < .2; A[bad] = np.cross(T[bad], [1., 0, 0]); A /= np.linalg.norm(A, axis=1)[:, None]; B = np.cross(T, A)
    a = np.arange(k)/k*2*pi; V = (C[:, None]+r*(A[:, None]*np.cos(a)[None, :, None]+B[:, None]*np.sin(a)[None, :, None])).reshape(-1, 3)
    i, j = np.meshgrid(np.arange(n-1), np.arange(k), indexing="ij"); i, j = i.ravel(), j.ravel(); l = (j+1) % k
    return V, np.stack([i*k+j, i*k+l, (i+1)*k+l, (i+1)*k+j], 1)

def slit_plane(scale=1.):
    """(point, normal, direction up the slope) of the blade that comes out of the slit, for a piece of this scale at the origin, facing +Y"""
    a = math.radians(SLIT_DEG); return (0, 0, SLIT_Z*scale), (-math.sin(a), 0, math.cos(a)), (math.cos(a), 0, math.sin(a))

def _carve(V, lod):
    """turned stone is not enough: 20 flutes on the stem, 36 gadroons on the big round of the foot, leaves at the foot of the mitre"""
    r = np.hypot(V[:, 0], V[:, 1]); a = np.arctan2(V[:, 1], V[:, 0]); z = V[:, 2]; ss = lambda x, e0, e1: (lambda t: t*t*(3-2*t))(np.clip((x-e0)/(e1-e0), 0, 1)); d = np.zeros(len(V))
    d += ss(z, Z_STEM0-.022, Z_STEM0+.012)*(1-ss(z, Z_STEM1-.010, Z_STEM1+.014))*.0062*(1-np.abs(np.sin(a*10))**1.5)
    k = RB; u = np.clip((z-.285*k)/(.235*k), 0, 1); d += np.where((z > .283*k) & (z < .522*k) & (r > .85*k), np.sin(pi*u)**.6*.0050*(1-np.abs(np.sin(a*18))**.6), 0)
    q = np.clip((z-.533)/.052, 0, 1); leaf = np.abs(np.sin(a*8)); d += np.where((z > .5325) & (z < .60), ss(z, .533, .537)*.0030*np.clip((leaf-q**1.6)*7, 0, 1)*(-1), 0)
    f = np.where(r > 1e-6, (r-d)/np.maximum(r, 1e-6), 1); V[:, 0] *= f; V[:, 1] *= f
    if lod == 0: V += (army._vnoise(V*30., 3)*.00045)[:, None]*np.stack([np.cos(a), np.sin(a), 0*a], 1)*(r > .02)[:, None]*(z > .002)[:, None]
    return V

def _slit(me, lod):
    """real cut through the mitre with a round inner end; the walls get slot 2"""
    s, c = math.sin(math.radians(SLIT_DEG)), math.cos(math.radians(SLIT_DEG)); u = np.array([c, 0, s]); w = np.array([-s, 0, c]); o = np.array([0, 0, SLIT_Z]); h = SLIT_W/2; u0 = SLIT_IN/c
    k = {0: 14, 1: 6, 2: 3}[lod]; t = np.radians(np.linspace(270, 90, k)); S = np.concatenate([[[.2, h], [.2, -h]], np.stack([u0+h*np.cos(t), h*np.sin(t)], 1)]); A = o+S[:, :1]*u+S[:, 1:]*w; m = len(S)
    i = np.arange(m); j = (i+1) % m; cm = bpy.data.meshes.new("cut"); cm.from_pydata(np.concatenate([A-[0, .2, 0], A+[0, .2, 0]]).tolist(), [], np.stack([i, j, j+m, i+m], 1).tolist()+[list(range(m))[::-1], list(range(m, 2*m))])
    bm = bmesh.new(); bm.from_mesh(cm); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(cm); bm.free()
    L = bpy.context.scene.collection.objects; ob = bpy.data.objects.new("cut_t", me); cu = bpy.data.objects.new("cut_c", cm); L.link(ob); L.link(cu)
    md = ob.modifiers.new("slit", "BOOLEAN"); md.operation = "DIFFERENCE"; md.solver = "EXACT"; md.object = cu
    new = bpy.data.meshes.new_from_object(ob.evaluated_get(bpy.context.evaluated_depsgraph_get())); bpy.data.objects.remove(ob); bpy.data.objects.remove(cu); bpy.data.meshes.remove(cm)
    n = len(new.polygons); C = np.empty(n*3); new.polygons.foreach_get("center", C); C = C.reshape(-1, 3); mi = np.empty(n, np.int32); new.polygons.foreach_get("material_index", mi)
    d, x = (C-o)@w, (C-o)@u; N = np.empty(n*3); new.polygons.foreach_get("normal", N); N = N.reshape(-1, 3); flat = np.abs(np.abs(N@w)-1) < 2e-3
    hit = (np.abs(d) < h*1.03) & (x > u0-h*1.05) & (C[:, 2] > .55) & (C[:, 2] < .70) & ((flat & (np.abs(np.abs(d)-h) < h*.06)) | ((x < u0+h*.1) & (np.hypot(C[:, 0], C[:, 1]) < .0895))); mi[hit] = 2
    new.polygons.foreach_set("material_index", mi); print("bishop slit faces", int(hit.sum())); return new

def _chip(V, edges, n, seed, size):
    """army.chip with the same chips, but the cut fades out towards the rim of its reach: no stair steps where a chip meets the carved rounds"""
    g = np.random.default_rng(seed)
    for _ in range(n):
        r, z = edges[g.integers(len(edges))]; a = g.uniform(0, 2*pi); s = size[0]+(size[1]-size[0])*g.random()**2.2; e = np.array([math.cos(a), math.sin(a), 0.])
        nv = e*g.uniform(.5, 1.)+np.array([0, 0, g.uniform(-.2, 1.)])+g.normal(0, .25, 3); nv /= np.linalg.norm(nv); c = np.array([r*math.cos(a), r*math.sin(a), z]); D = V-c; near = (D*D).sum(1) < (s*2.4)**2; q = D[near]
        t2 = ((q-np.outer(q@nv, nv))**2).sum(1)/s**2; h = q@nv+s*.20+army._vnoise(q/s*1.6, seed)*s*.07-t2*s*.34; k = np.clip((2.4-np.sqrt((q*q).sum(1))/s)/1.1, 0, 1); V[near] -= np.outer(np.maximum(h, 0)*.97*k*k*(3-2*k), nv)
    return V

def mesh(side="w", lod=0, name="PIECE_bishop"):
    p = profile(); V, F, T, mi = army.lathe_data(p, lod, seg={0: 440, 1: 100, 2: 20}[lod], step={0: .0034, 1: .02, 2: 9.}[lod])
    if lod < 2: V = _carve(V.astype(float), lod)
    if lod < 2: R = RB; _chip(V, [(R, .175*R), (R, .175*R), (R, .035*R), (.952*R, .26*R), (.80*R, .60*R), (R_COL, Z_COL+.018), (R_COL, Z_COL+.018)], 40 if lod == 0 else 10, 4, (.005, .020) if lod == 0 else (.012, .02))
    me = _slit(army.mesh(name+"_t", V, [F, T], army.slots(side, lod), mi, sharp=None), lod); parts = [me]
    if lod < 2:
        P, _ = p.flat(4); s, c = math.sin(math.radians(SLIT_DEG)), math.cos(math.radians(SLIT_DEG)); on = (P[:, 1] > .545) & (P[:, 1] < .7185); zz, rr = P[on, 1], P[on, 0]
        for sg in (-1, 1):                               # an inlaid wire along both lips of the slit: exactly where the plane meets the mitre
            x = np.concatenate([np.linspace(SLIT_IN+.001, .07, 300), np.linspace(.07, .0905, 500)[1:]]); zp = SLIT_Z+sg*SLIT_W/2/c+x*s/c; rp = np.interp(zp, zz, rr); ok = rp > np.abs(x); x, zp, rp = x[ok], zp[ok], rp[ok]; y = np.sqrt(rp**2-x**2)
            K = np.concatenate([np.stack([x, y, zp], 1), np.stack([x, -y, zp], 1)[::-1]]); d = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(K, axis=0), axis=1))]); g = np.linspace(0, d[-1], 200 if lod == 0 else 48)
            TV, TQ = _tube(np.stack([np.interp(g, d, K[:, e]) for e in range(3)], 1), .0019, 10 if lod == 0 else 5); parts.append(army.mesh(name+"_w", TV, [TQ], army.slots(side, lod), np.ones(len(TQ), int)))
    if lod == 0:                                         # a string of pearls in the throat
        k, m = 14, 9; th = np.linspace(0, pi, m); ph = np.arange(k)/k*2*pi; SV = np.stack([np.outer(np.sin(th), np.cos(ph)), np.outer(np.sin(th), np.sin(ph)), np.outer(np.cos(th), np.ones(k))], -1).reshape(-1, 3)
        i, j = np.meshgrid(np.arange(m-1), np.arange(k), indexing="ij"); i, j = i.ravel(), j.ravel(); l = (j+1) % k; SQ = np.stack([i*k+j, (i+1)*k+j, (i+1)*k+l, i*k+l], 1); n = 42; b = np.arange(n)/n*2*pi; z = Z_COL+.38*R_COL+.0150
        BV = (SV[None]*.0040+np.stack([np.cos(b)*.0550, np.sin(b)*.0550, np.full(n, z)], 1)[:, None]).reshape(-1, 3); parts.append(army.mesh(name+"_p", BV, [(SQ[None]+(np.arange(n)*len(SV))[:, None, None]).reshape(-1, 4)], army.slots(side, lod), np.ones(n*len(SQ), int)))
    out = army.join(parts, name, side, lod, sharp=36. if lod < 2 else 50.)
    for q in parts: bpy.data.meshes.remove(q)
    return out

def build(side="w", lod=0, name="PIECE_bishop"): return army.obj(name, mesh(side, lod, name))

if __name__ == "__main__" and "test" in sys.argv:
    sys.path.append(os.path.dirname(HERE)); import ramgate, look; ramgate.enter(); sc = bpy.context.scene
    for o in list(bpy.data.objects): bpy.data.objects.remove(o)
    import importlib; sys.path.insert(0, HERE); rook = importlib.import_module("rook"); W = r"{{FOLDER}}\worlds\bishop\tests"
    for i, (s, l, x, y) in enumerate((("w", 0, -.24, 0), ("b", 0, .24, 0), ("w", 1, -.62, .9), ("b", 2, .62, .9))):
        o = build(s, l, "T%d" % i); o.location = (x, y, 0); print(s, l, len(o.data.polygons), "faces", tuple(round(v, 3) for v in o.dimensions)); o.rotation_euler.z = pi
        if i == 1: army.set_glow(o, .5)
    r = rook.build("w", 1, "TR"); r.location = (0, .95, 0)
    fl = army.obj("floor", army.mesh("floor", [(-4, -4, 0), (4, -4, 0), (4, 4, 0), (-4, 4, 0)], [[(0, 1, 2, 3)]])); m = bpy.data.materials.new("f"); m.use_nodes = True; b = m.node_tree.nodes["Principled BSDF"]; b.inputs["Base Color"].default_value = (.12, .11, .10, 1); b.inputs["Roughness"].default_value = .25; fl.data.materials.append(m)
    def area(n, loc, size, power, col): l = bpy.data.lights.new(n, "AREA"); l.size = size; l.energy = power; l.color = col; o = bpy.data.objects.new(n, l); o.location = loc; from mathutils import Vector; o.rotation_euler = (Vector((0, 0, .4))-Vector(loc)).to_track_quat("-Z", "Y").to_euler(); sc.collection.objects.link(o)
    area("k", (-2, -2.2, 2.6), 1.6, 90, (1, .93, .84)); area("r", (2.4, 1.2, 1.4), 1.5, 70, (.75, .85, 1)); area("s", (1.6, -2.6, .7), 1., 16, (1, 1, 1))
    w = bpy.data.worlds.new("w"); w.use_nodes = True; w.node_tree.nodes["Background"].inputs[0].default_value = (.05, .055, .07, 1); sc.world = w
    cd = bpy.data.cameras.new("c"); cam = bpy.data.objects.new("c", cd); sc.collection.objects.link(cam); sc.camera = cam; cd.sensor_width = 36; from mathutils import Vector
    look.gpu(sc); look.apply(sc, "bishop", 48)
    for n, loc, at, lens, res in (("piece_a", (0, -2.0, .62), (0, 0, .39), 50, 70), ("piece_b", (-.10, -.62, .70), (-.225, 0, .62), 50, 70)):
        cam.location = loc; cam.rotation_euler = (Vector(at)-Vector(loc)).to_track_quat("-Z", "Y").to_euler(); cd.lens = lens; sc.render.resolution_percentage = res; sc.render.filepath = os.path.join(W, n+".png"); bpy.ops.render.render(write_still=True); print("SAVED", sc.render.filepath)
