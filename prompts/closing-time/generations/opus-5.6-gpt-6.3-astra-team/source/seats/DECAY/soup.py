"""Merged-mesh builder: many small things -> one mesh. Every part keeps a random value (rnd), a part id (sid), a sway weight and a UV."""
import sys; sys.path.insert(0, r"{{FOLDER}}/common")
import bpy, numpy as np, ct, math
def rotz(a): c, s = np.cos(a), np.sin(a); z = np.zeros_like(a); o = np.ones_like(a); return np.stack([np.stack([c, -s, z], -1), np.stack([s, c, z], -1), np.stack([z, z, o], -1)], -2)
def rotx(a): c, s = np.cos(a), np.sin(a); z = np.zeros_like(a); o = np.ones_like(a); return np.stack([np.stack([o, z, z], -1), np.stack([z, c, -s], -1), np.stack([z, s, c], -1)], -2)
def roty(a): c, s = np.cos(a), np.sin(a); z = np.zeros_like(a); o = np.ones_like(a); return np.stack([np.stack([c, z, s], -1), np.stack([z, o, z], -1), np.stack([-s, z, c], -1)], -2)
class Soup:
    def __init__(s): s.v = []; s.f = []; s.m = []; s.r = []; s.sw = []; s.id = []; s.uv = []; s.sm = []; s.mats = []; s.n = 0; s.k = 0
    def mi(s, m):
        if m not in s.mats: s.mats.append(m)
        return s.mats.index(m)
    def add(s, tv, tf, mat, M=None, pos=None, rnd=None, sway=None, uv=None, smooth=True):
        """tv (n,3), tf list of tuples (3 or 4 long) or (faces, material list). M (k,3,3), pos (k,3): k copies."""
        tv = np.asarray(tv, float); k = 1 if pos is None else len(pos); pos = np.zeros((1, 3)) if pos is None else np.asarray(pos, float)
        V = np.repeat(tv[None], k, 0) if M is None else np.einsum("kij,nj->kni", M, tv)
        V = V + pos[:, None]; n = len(tv); r = np.random.default_rng(s.k + 77).random(k) if rnd is None else np.broadcast_to(np.asarray(rnd, float), (k,))
        fm = mat if isinstance(mat, (list, tuple)) else [mat] * len(tf); fm = [s.mi(m) for m in fm]
        for L in (3, 4):
            ix = [i for i, q in enumerate(tf) if len(q) == L]
            if not ix: continue
            T = np.array([tf[i] for i in ix]); F = (T[None] + (np.arange(k) * n)[:, None, None] + s.n).reshape(-1, L); s.f.append(F); s.m.append(np.tile(np.array([fm[i] for i in ix]), k)); s.sm.append(np.full(len(F), smooth))
        for i, q in enumerate(tf):
            assert len(q) in (3, 4)
        s.v.append(V.reshape(-1, 3)); s.r.append(np.repeat(r, n)); s.id.append(np.repeat(np.arange(k) + s.k, n)); s.sw.append(np.tile(np.zeros(n) if sway is None else np.asarray(sway, float), k)); s.uv.append(np.tile(np.zeros((n, 2)) if uv is None else np.asarray(uv, float), (k, 1)))
        s.n += n * k; s.k += k
    def tris(s): return sum(len(f) * (f.shape[1] - 2) for f in s.f)
    def obj(s, name, col, sway=False):
        if not s.v: return None
        me = bpy.data.meshes.new(name); V = np.concatenate(s.v); me.vertices.add(len(V)); me.vertices.foreach_set("co", V.ravel().astype(np.float32))
        lens = np.concatenate([np.full(len(f), f.shape[1]) for f in s.f]); idx = np.concatenate([f.ravel() for f in s.f]); me.loops.add(len(idx)); me.loops.foreach_set("vertex_index", idx.astype(np.int32))
        me.polygons.add(len(lens)); st = np.concatenate([[0], np.cumsum(lens)[:-1]]); me.polygons.foreach_set("loop_start", st.astype(np.int32))
        me.polygons.foreach_set("material_index", np.concatenate(s.m).astype(np.int32)); me.polygons.foreach_set("use_smooth", np.concatenate(s.sm))
        for m in s.mats: me.materials.append(m)
        for n, a in (("rnd", s.r), ("sway", s.sw), ("sid", s.id)):
            if n == "rnd" or sway: me.attributes.new(n, "FLOAT", "POINT").data.foreach_set("value", np.concatenate(a).astype(np.float32))
        u = np.concatenate(s.uv)
        if np.abs(u).sum() > 0: me.uv_layers.new(name="uv").data.foreach_set("uv", u[idx].ravel().astype(np.float32))
        me.update(calc_edges=True); me.validate(); o = bpy.data.objects.new(name, me); col.objects.link(o); return o
def grid_faces(nu, nv): return [(i * (nv + 1) + j, (i + 1) * (nv + 1) + j, (i + 1) * (nv + 1) + j + 1, i * (nv + 1) + j + 1) for i in range(nu) for j in range(nv)]
def tube(path, rad, sides=5, cap=True):
    """verts, faces of a tube along path (n,3) with radii"""
    P = np.asarray(path, float); n = len(P); rad = np.broadcast_to(rad, (n,)); T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1)[:, None] + 1e-12
    a = np.array([0, 0, 1.0]) if abs(T[0][2]) < .9 else np.array([1.0, 0, 0]); vs = []; u = np.cross(T[0], a); u /= np.linalg.norm(u)
    for i in range(n):
        u = u - T[i] * u.dot(T[i]); u /= np.linalg.norm(u) + 1e-12; w = np.cross(T[i], u); t = np.arange(sides) / sides * 2 * np.pi; vs.append(P[i] + rad[i] * (np.cos(t)[:, None] * u + np.sin(t)[:, None] * w))
    f = [(i * sides + j, i * sides + (j + 1) % sides, (i + 1) * sides + (j + 1) % sides, (i + 1) * sides + j) for i in range(n - 1) for j in range(sides)]
    v = np.concatenate(vs)
    if cap: v = np.concatenate([v, P[-1:]]); f += [((n - 1) * sides + j, (n - 1) * sides + (j + 1) % sides, n * sides) for j in range(sides)]
    return v, f
