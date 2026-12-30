"""rough shape picture from ONE search tree over nearby objects (CPU, no renderer): rayview.py -- step radius  frame:out.png ..."""
import bpy, sys, numpy as np, time, struct, zlib; sys.path[:0] = [r"{{FOLDER}}/common"]
import ct; from mathutils import Vector, Quaternion; from mathutils.bvhtree import BVHTree
a = sys.argv[sys.argv.index("--") + 1:]; st, rad = float(a[0]), float(a[1]); sc = bpy.context.scene; F = {q["f"]: q for q in ct.load("camera.json")["frames"]}; L = Vector((-.35, -.55, .76)).normalized()
for job in a[2:]:
    f, out = job.split(":", 1); f = int(f); t = time.time(); sc.frame_set(f); dg = bpy.context.evaluated_depsgraph_get(); c = F[f]; O = Vector(c["pos"]); R = Quaternion(c["quat"]).to_matrix(); V, T, K, C, n0 = [], [], [], [], 0
    for o in sc.objects:
        if o.type != "MESH" or o.hide_render or any(k in o.name.lower() for k in ("motes", "haze", "_air", "steam", "volume", "glass", "web")): continue
        bb = np.array([o.matrix_world @ Vector(q) for q in o.bound_box]); lo, hi = bb.min(0), bb.max(0)
        if np.linalg.norm(np.maximum(0, np.maximum(lo - np.array(O), np.array(O) - hi))) > rad: continue
        e = o.evaluated_get(dg); me = e.to_mesh(); me.calc_loop_triangles(); nv, nt = len(me.vertices), len(me.loop_triangles)
        if nt == 0: e.to_mesh_clear(); continue
        v = np.empty(nv * 3, np.float32); me.vertices.foreach_get("co", v); v = v.reshape(-1, 3); M = np.array(e.matrix_world); v = v @ M[:3, :3].T + M[:3, 3]; tr = np.empty(nt * 3, np.int32); me.loop_triangles.foreach_get("vertices", tr); tr = tr.reshape(-1, 3); mi = np.empty(nt, np.int32); me.loop_triangles.foreach_get("material_index", mi)
        q = v[tr].mean(1); k = np.linalg.norm(q - np.array(O), axis=1) < rad + 2; names = [(s.material.name if s.material else o.name) for s in o.material_slots] or [o.name]; base = len(C)
        for n in names: h = np.random.default_rng(sum(ord(z) * (i + 7) for i, z in enumerate(n))).random(3); C.append((.42, .42, .42) if n.startswith("SHELL") or n.startswith("T_") else tuple(.12 + .85 * h) if n.startswith("DECAY") else tuple(.30 + .25 * h))
        V.append(v); T.append(tr[k] + n0); K.append(np.minimum(mi[k], len(names) - 1) + base); n0 += nv; e.to_mesh_clear()
    V, T, K = np.concatenate(V), np.concatenate(T), np.concatenate(K); u, inv = np.unique(T, return_inverse=True); tree = BVHTree.FromPolygons(V[u].tolist(), inv.reshape(-1, 3).tolist(), all_triangles=True); k = 36 / c["lens"] / 960; xs, ys = np.arange(0, 960, st), np.arange(0, 540, st); im = np.zeros((len(ys), len(xs), 3), np.float32); print("TREE", f, len(T), "triangles", round(time.time() - t, 1), flush=True)
    for j, y in enumerate(ys):
        for i, x in enumerate(xs):
            d = R @ Vector(((x - 480) * k, -(y - 270) * k, -1.0)); d.normalize(); loc, n, ix, ds = tree.ray_cast(O + d * .15, d)
            if loc is None: continue
            if n.dot(d) > 0: n = -n
            s = tree.ray_cast(loc + n * .004, L, 3.0)[0] is not None; im[j, i] = np.array(C[K[ix]]) * (.30 + .70 * max(0, n.dot(L)) * (.35 if s else 1)) / (1 + .02 * ds)
    b = (np.clip(im, 0, 1) ** .4545 * 255).astype(np.uint8); raw = b"".join(b"\0" + r.tobytes() for r in b); ch = lambda t_, d_: struct.pack(">I", len(d_)) + t_ + d_ + struct.pack(">I", zlib.crc32(t_ + d_)); open(ct.ROOT + "/" + out, "wb").write(b"\x89PNG\r\n\x1a\n" + ch(b"IHDR", struct.pack(">IIBBBBB", b.shape[1], b.shape[0], 8, 2, 0, 0, 0)) + ch(b"IDAT", zlib.compress(raw)) + ch(b"IEND", b"")); print("RAYVIEW", f, b.shape, round(time.time() - t, 1), "s", flush=True)
