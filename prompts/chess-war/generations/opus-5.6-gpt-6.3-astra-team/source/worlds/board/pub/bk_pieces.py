"""all pieces (both sides, lod 0 + 1) + the shards of every piece -> cache/pieces.blend.  names: PC_w_king_0, SH_w_king_0000 (recentred, home centre in me["home"])"""
import os, sys, math, time, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); SH = r"{{FOLDER}}\shared"; sys.path[:0] = [SH, SH+r"\pieces", HERE]
import bpy, bmesh, army, importlib
from mathutils import Vector
TYPES = ["king", "queen", "rook", "bishop", "knight", "pawn"]; CELLS = dict(king=90, queen=80, rook=64, bishop=60, knight=60, pawn=40)
def placeholder(t, side, lod, name):
    R, H = army.RADIUS[t], army.HEIGHT[t]; p = army.base(R, R*.36, H*.45); army.collar(p, R*.34, R*.62, H*.60); p.curve(R*.7, H*.72, R*.75, H*.95, 0., H, n=20); return army.obj(name, army.lathe(p, side, lod, name))
def piece(t, side, lod, name):
    try:
        m = importlib.import_module(t); o = m.build(side, lod, name); o = o or bpy.data.objects[name]; print("piece", name, len(o.data.polygons), "faces, h %.3f" % o.dimensions.z, [x.name for x in o.data.materials]); return o
    except Exception as e: print("PLACEHOLDER for", name, repr(e)[:200]); return placeholder(t, side, lod, name)
def shatter(o, cells, seed, inside, rest, bias=1.):
    """voronoi cells cut out of the mesh; caps get the inside material"""
    me = o.data; g = np.random.default_rng(seed); co = np.empty(len(me.vertices)*3, np.float32); me.vertices.foreach_get("co", co); co = co.reshape(-1, 3); lo, hi = co.min(0), co.max(0); h = hi[2]; ctr = []
    zz = co[g.integers(0, len(co), cells)]; r = np.hypot(zz[:, 0], zz[:, 1])[:, None]; ctr = np.concatenate([zz[:, :2]*g.uniform(.25, .95, (cells, 1)), zz[:, 2:]+g.normal(0, .01, (cells, 1))], 1)
    src = bmesh.new(); src.from_mesh(me); bmesh.ops.remove_doubles(src, verts=src.verts, dist=1e-6); tmp = bpy.data.meshes.new("tmp"); src.to_mesh(tmp); src.free(); out = []; mi = len(me.materials)
    for i, c in enumerate(ctr):
        b = bmesh.new(); b.from_mesh(tmp); d = np.linalg.norm(ctr-c, axis=1); order = np.argsort(d)[1:]; rad = 9.
        for j in order:
            if d[j]*.5 > rad: break
            n = Vector(ctr[j]-c).normalized(); mid = Vector((ctr[j]+c)/2); r = bmesh.ops.bisect_plane(b, geom=b.verts[:]+b.edges[:]+b.faces[:], plane_co=mid, plane_no=n, clear_outer=True, dist=1e-6)
            ed = [e for e in r["geom_cut"] if isinstance(e, bmesh.types.BMEdge) and e.is_boundary]
            if ed:
                f = bmesh.ops.holes_fill(b, edges=ed, sides=0)["faces"]
                for q in f: q.material_index = mi; q.smooth = False
            if not b.verts: break
            rad = max((v.co-Vector(c)).length for v in b.verts)
        if len(b.faces) < 4: b.free(); continue
        bmesh.ops.triangulate(b, faces=[f for f in b.faces if len(f.verts) > 4]); V = np.array([v.co for v in b.verts]); q = (V.min(0)+V.max(0))/2; m = bpy.data.meshes.new("tmpc"); b.to_mesh(m); b.free(); m.vertices.foreach_set("co", (V-q).astype(np.float32).ravel()); a = m.attributes.new("army_rest", "FLOAT_VECTOR", "POINT"); a.data.foreach_set("vector", V.astype(np.float32).ravel())
        for x in rest: m.materials.append(x)
        m.materials.append(inside); m["home"] = [float(x) for x in q]; m["size"] = float(np.linalg.norm(V.max(0)-V.min(0))); m.update(); out.append(m)
    bpy.data.meshes.remove(tmp); return out
def main():
    import ctypes; k = ctypes.windll.kernel32; k.SetPriorityClass(k.GetCurrentProcess(), 0x4000); import ramgate; ramgate.enter(heavy=False); t0 = time.time(); keep = []; done = {}
    for o in list(bpy.data.objects): bpy.data.objects.remove(o)
    for side in "wb":
        for t in TYPES:
            for lod in (0, 1):
                o = piece(t, side, lod, "PC_%s_%s_%d" % (side, t, lod)); me = o.data; me.name = "PC_%s_%s_%d" % (side, t, lod); keep.append(me)
                if lod == 1:
                    slots = [x for x in me.materials]; rest = []
                    for x in slots:
                        q = x
                        if x.name.startswith("ARMY_marble_") and "inside" not in x.name: q = army.marble(1, "rest")
                        elif x.name.startswith("ARMY_obsidian_") and "inside" not in x.name: q = army.obsidian(1, "rest")
                        rest.append(q)
                    co = np.empty(len(me.vertices)*3, np.float32); me.vertices.foreach_get("co", co); ins = army.inside(side, 1, "rest")
                    if t in done and len(done[t][0]) == len(co) and np.abs(done[t][0]-co).max() < 1e-5:            # same shape as white: same breaks, other stone
                        s = []
                        for m0 in done[t][1]:
                            m = m0.copy()
                            for i, x in enumerate(rest+[ins]): m.materials[i] = x
                            m["home"] = list(m0["home"]); m["size"] = m0["size"]; s.append(m)
                    else: s = shatter(o, CELLS[t], 5+TYPES.index(t), ins, rest); done[t] = (co, s)
                    for i, m in enumerate(s): m.name = "SH_%s_%s_%04d" % (side, t, i); keep.append(m)
                    print("  shards", side, t, len(s), "%.0fs" % (time.time()-t0), flush=True)
    bpy.data.libraries.write(os.path.join(HERE, "cache", "pieces.blend"), set(keep), fake_user=True); print("PIECES", len(keep), "%.0fs" % (time.time()-t0))
if __name__ == "__main__": main()
