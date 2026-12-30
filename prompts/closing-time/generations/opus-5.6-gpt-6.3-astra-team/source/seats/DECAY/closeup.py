"""CPU close-up without rendering: args after -- : frame x y z fov_deg out.png ... looks from the film camera of that frame at a point, on decay.blend only"""
import bpy, sys, json, numpy as np, math
from mathutils import Vector
from mathutils.bvhtree import BVHTree
A = sys.argv[sys.argv.index("--") + 1:]; R = "{{FOLDER}}/"
with bpy.data.libraries.load(R + "seats/DECAY/out/decay.blend") as (a, b): b.objects = [n for n in a.objects if any(k in n for k in ("F_only_ESC", "F_only_CONC", "litter_FOOD", "props_FOOD", "finds_FOOD", "litter_ESC", "props_ESC", "palms_ESC"))]
V, F, C, M = [], [], [], []; n = 0
for o in b.objects:
    if o is None or o.type != "MESH" or "old" in o.name: continue
    me = o.data; v = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get("co", v); v = v.reshape(-1, 3); W = np.array(o.matrix_world); v = v @ W[:3, :3].T + W[:3, 3]; V.append(v)
    cols = []
    for m in me.materials:
        c = (.3, .3, .3); mt = 0
        if m and m.node_tree:
            for nd in m.node_tree.nodes:
                if nd.type == "BSDF_PRINCIPLED": c = tuple(nd.inputs["Base Color"].default_value)[:3]; mt = nd.inputs["Metallic"].default_value
        if "strip_pic" in m.name: c = (.07, .02, .02)
        if "strip_rim" in m.name: c = (.3, .27, .23)
        cols.append((c, mt, m.name))
    for p in me.polygons: F.append(tuple(i + n for i in p.vertices)); C.append(cols[p.material_index] if cols else ((.3,) * 3, 0, "")); M.append(p.use_smooth)
    n += len(v)
V = np.concatenate(V); T = BVHTree.FromPolygons(V.tolist(), F); vn = np.zeros_like(V)
for f in F:
    a, b_, c = V[f[0]], V[f[1]], V[f[2]]; k = np.cross(b_ - a, c - a); vn[list(f)] += k
vn /= np.linalg.norm(vn, axis=1)[:, None] + 1e-12
CAM = {c["f"]: c for c in json.load(open(R + "common/camera.json"))["frames"]}
def env(d):
    """dark hall with two tube bars, booth light, pink and cool walls"""
    e = np.array([.03, .032, .04]) + max(0, d[2]) * .05
    if d[2] > .55 and abs(d[1] - .1) < .05: e = e + 6.
    if d[1] > .55 and abs(d[0]) < .35 and .05 < d[2] < .5: e = e + np.array([2.2, 2.1, 1.9])
    if d[0] < -.6 and d[2] < .5: e = e + np.array([.5, .16, .3])
    return e
Ls = [(Vector((33.2, 3.6, 2.2)), (1.0, .95, .9), 2.5), (Vector((30.0, 0, 4.4)), (.8, .85, 1.0), 6.0), (Vector((50, 0, 8.5)), (.9, .95, 1), 14.0)]
for q in range(0, len(A), 6):
    f, x, y, z, fov, out = int(A[q]), *map(float, A[q + 1:q + 5]), A[q + 5]; o = Vector(CAM[f]["pos"]); d = (Vector((x, y, z)) - o).normalized(); rt = d.cross(Vector((0, 0, 1))).normalized(); up = rt.cross(d); N = 260; t = math.tan(math.radians(fov / 2)); im = np.zeros((N, N, 3)); names = {}
    z0 = 4.8 if x > 41.5 else 0.
    for j in range(N):
        for i in range(N):
            r = (d + rt * ((i + .5) / N * 2 - 1) * t - up * ((j + .5) / N * 2 - 1) * t).normalized(); P, nn, ix, ds = T.ray_cast(o, r)
            tf = (z0 - o.z) / r.z if r.z < 0 else 1e9
            if P is None or ds > tf: P = o + r * tf; nn = Vector((0, 0, 1)); c, mt = (.16, .15, .14), 0; sh = 1; ix = None; ds = tf
            else:
                c, mt, nm = C[ix]; names[nm] = names.get(nm, 0) + 1
                if M[ix]:
                    w = np.array([1 / (np.linalg.norm(V[k] - np.array(P)) + 1e-5) for k in F[ix]]); nn = Vector((vn[list(F[ix])] * w[:, None]).sum(0)).normalized()
            if nn.dot(r) > 0: nn = -nn
            if ds > 1e8: continue
            L = np.zeros(3)
            for lp, lc, le in Ls:
                l = lp - P; D = l.length; l.normalize(); k = max(0, nn.dot(l))
                if k > 0 and T.ray_cast(P + nn * .002, l, D)[0] is None: L += np.array(lc) * k * le / (1 + D * D) * 2.4
            s = env(r - nn * 2 * r.dot(nn)); col = np.array(c); im[j, i] = mt * col * s + (1 - mt) * (col * (L + .05) + (.04 if ix is not None else .02) * s)
    im = np.clip(im / (im + .35) * 1.35, 0, 1) ** (1 / 2.2); np.save(R + out[:-4] + ".npy", im); print("CLOSE", f, out, sorted(names.items(), key=lambda t: -t[1])[:8])
