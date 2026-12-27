"""cuts an obsidian pawn into real shards: Voronoi cells with curved, rippled break faces, intersected with the turned body. -> list of (mesh, centroid)"""
import bpy, bmesh, numpy as np, math
from mathutils import Vector, noise
from mathutils.bvhtree import BVHTree
import pn_core as C
IMPACT = np.array([-1.25, -1.25, 6.55])                             # on the shoulder, on the side of the taker (metres, victim axis = 0)

def _warp(P, amp):
    """the same bend for every cell, so neighbours fit: big soft shells + ripples that run out from the point of impact"""
    out = np.empty_like(P)
    for i, p in enumerate(P): v = Vector(p); out[i] = noise.noise_vector(v*.42)*amp+noise.noise_vector(v*1.1+Vector((7, 3, 1)))*amp*.42+noise.noise_vector(v*2.9+Vector((1, 9, 4)))*amp*.10
    d = P-IMPACT; r = np.linalg.norm(d, axis=1)+1e-6; n = d/r[:, None]; k = np.sin(r*11.+out[:, 0]*3.)*.030*np.clip(r/2, .3, 1.)*min(1, amp/.3); return P+out+n*k[:, None]
def seeds(n, rng, bvh, near):
    S = []; 
    while len(S) < n:
        z = rng.uniform(0, C.PH); a = rng.uniform(0, 2*np.pi); r = C.PR*math.sqrt(rng.random()); p = Vector((r*math.cos(a), r*math.sin(a), z)); l, nn, _, _ = bvh.find_nearest(p)
        if (p-l).dot(nn) > 0: continue
        d = np.linalg.norm(np.array(p)-IMPACT)
        if rng.random() < (1/(1+(d/near)**2)+.10 if near else 1.): S.append(np.array(p))
    return np.array(S)
def shell(outer, thick=.46):
    """the pawn as a thick hollow glass body: outer skin + true inner offset (slot 2 = molten side)"""
    import army, pawn
    z = np.linspace(0, C.PH, 500); q, _ = pawn.profile(1).flat(2); q = q*C.K; r = np.array([max([a[0]+(b[0]-a[0])*(v-a[1])/(b[1]-a[1]) for a, b in zip(q, q[1:]) if min(a[1], b[1])-1e-6 <= v <= max(a[1], b[1])+1e-6 and abs(b[1]-a[1]) > 1e-6] or [0]) for v in z]); zi = np.linspace(thick*.9, C.PH-thick, 90); ri = np.empty_like(zi)
    for i, v in enumerate(zi): w = np.abs(z-v) <= thick; ri[i] = (r[w]-np.sqrt(np.maximum(thick**2-(z[w]-v)**2, 0))).min()
    ri = np.maximum(ri, .16); ri[-1] = .02; n = 56; a = np.arange(n)/n*2*np.pi; V = np.stack([np.outer(ri, np.cos(a)), np.outer(ri, np.sin(a)), np.repeat(zi[:, None], n, 1)], -1).reshape(-1, 3); m = len(zi); k = np.arange(n)
    b = bmesh.new(); b.from_mesh(outer); vs = [b.verts.new(v) for v in V]; lo, hi = b.verts.new((0, 0, zi[0])), b.verts.new((0, 0, zi[-1]+.05))
    for i in range(m-1):
        for j in range(n): f = b.faces.new((vs[i*n+j], vs[(i+1)*n+j], vs[(i+1)*n+(j+1) % n], vs[i*n+(j+1) % n])); f.material_index = 2; f.smooth = True
    for j in range(n): f = b.faces.new((vs[j], vs[(j+1) % n], lo)); f.material_index = 2; f = b.faces.new((vs[(m-1)*n+(j+1) % n], vs[(m-1)*n+j], hi)); f.material_index = 2
    me = bpy.data.meshes.new("PN_shell"); b.to_mesh(me); b.free(); me.update(); return me
def mixed_seeds(rng, bvh):
    """few far-apart seeds make big pieces; tight nests of seeds between them make the medium and small ones"""
    big = []; tries = 0
    while len(big) < 17 and tries < 40000:
        tries += 1; q = seeds(1, rng, bvh, 0)[0]; zf = q[2]/C.PH
        if all(np.linalg.norm((q-w)*np.array([1, 1, .8])) > (2.35 if tries < 8000 else 1.9 if tries < 20000 else 1.5) for w in big) and np.linalg.norm(q-IMPACT) > 1.6: big.append(q)
    big = np.array(big); out = [big]; near = seeds(70, rng, bvh, .9); out.append(near[np.linalg.norm(near-IMPACT, axis=1) < 2.1])
    for _ in range(17):
        i, j = rng.choice(len(big), 2, replace=False)
        d = np.linalg.norm(big-big[i], axis=1); j = np.argsort(d)[1+int(rng.integers(0, 3))]; c = (big[i]+big[j])/2+rng.normal(0, .25, 3); k = int(rng.integers(3, 11)); out.append(c+rng.normal(0, 1, (k, 3))*rng.uniform(.16, .42))
    q = np.concatenate(out); return np.array([v for v in q if (Vector(v)-bvh.find_nearest(Vector(v))[0]).dot(bvh.find_nearest(Vector(v))[1]) < 0])
def cut(name, n, seed, body, mats, near=2.2, amp=.34, edge=.42, rest_scale=1/C.K, solid=None, mixed=False):
    """body = mesh of the pawn in metres (slots 0, 1); new faces get slot 2. Results are kept in cache/ (key = all settings)"""
    import hashlib, os, inspect; key = hashlib.md5(repr((name, n, seed, len(body.vertices), near, amp, edge, rest_scale, mixed, inspect.getsource(_warp), inspect.getsource(mixed_seeds), inspect.getsource(shell), IMPACT.tolist())).encode()).hexdigest()[:10]; cf = os.path.join(r"{{FOLDER}}\worlds\pawn", "cache", "%s_%s.blend" % (name, key))
    if os.path.exists(cf):
        with bpy.data.libraries.load(cf, link=False) as (src, dst): dst.meshes = sorted(src.meshes)
        out = []
        for q in dst.meshes:
            q.materials.clear()
            for m in mats: q.materials.append(m)
            out.append((q, np.array(q["ce"]), q["size"]))
        print("SHARDS %s: %d from cache" % (name, len(out))); return out
    rng = np.random.default_rng(seed); bvh = BVHTree.FromPolygons([v.co for v in body.vertices], [p.vertices for p in body.polygons]); P = mixed_seeds(rng, bvh) if mixed else seeds(n, rng, bvh, near); n = len(P); sc = bpy.context.scene
    bo = bpy.data.objects.new("tmp_body", solid or body); sc.collection.objects.link(bo); out = []; lost = 0
    for i, c in enumerate(P):
        d = np.linalg.norm(P-c, axis=1); order = np.argsort(d)[1:46]; b = bmesh.new(); bmesh.ops.create_cube(b, size=1.); bmesh.ops.scale(b, vec=(C.PR*2.6, C.PR*2.6, C.PH*1.3), verts=b.verts); bmesh.ops.translate(b, vec=(0, 0, C.PH/2), verts=b.verts); far = 99.
        for j in order:
            if d[j]*.5 > far: break
            m = (P[j]+c)/2; nn = P[j]-c; g = b.verts[:]+b.edges[:]+b.faces[:]; r = bmesh.ops.bisect_plane(b, geom=g, dist=1e-6, plane_co=m, plane_no=nn, clear_outer=True); e = [x for x in r["geom_cut"] if isinstance(x, bmesh.types.BMEdge)]
            if e: bmesh.ops.edgeloop_fill(b, edges=e) if hasattr(bmesh.ops, "edgeloop_fill") else bmesh.ops.contextual_create(b, geom=e)
            far = max((np.linalg.norm(np.array(v.co)-c) for v in b.verts), default=0)
        if len(b.verts) < 4: b.free(); lost += 1; continue
        bmesh.ops.triangulate(b, faces=b.faces[:])
        for _ in range(7):
            L = [x for x in b.edges if x.calc_length() > edge]
            if not L: break
            bmesh.ops.subdivide_edges(b, edges=L, cuts=1, use_grid_fill=False); bmesh.ops.triangulate(b, faces=[f for f in b.faces if len(f.verts) > 3])
        bmesh.ops.recalc_face_normals(b, faces=b.faces[:]); me = bpy.data.meshes.new("tmp_cell"); b.to_mesh(me); b.free()
        co = np.empty(len(me.vertices)*3); me.vertices.foreach_get("co", co); co = _warp(co.reshape(-1, 3), amp); me.vertices.foreach_set("co", co.ravel())
        for m in mats: me.materials.append(m)
        me.polygons.foreach_set("material_index", np.full(len(me.polygons), 2, np.int32)); me.update()
        o = bpy.data.objects.new("tmp_cell", me); sc.collection.objects.link(o); md = o.modifiers.new("b", "BOOLEAN"); md.operation = "INTERSECT"; md.object = bo
        for sv in ("MANIFOLD", "EXACT"):
            md.solver = sv; md.material_mode = "INDEX" if hasattr(md, "material_mode") else md.material_mode; dg = bpy.context.evaluated_depsgraph_get(); dg.update(); q = bpy.data.meshes.new_from_object(o.evaluated_get(dg), depsgraph=dg)
            if len(q.polygons) > 3: break
        bpy.data.objects.remove(o); bpy.data.meshes.remove(me)
        if len(q.polygons) < 4: lost += 1; continue
        co = np.empty(len(q.vertices)*3); q.vertices.foreach_get("co", co); co = co.reshape(-1, 3); ce = (co.min(0)+co.max(0))/2; ar = np.empty(len(q.polygons)); q.polygons.foreach_get("area", ar); size = np.linalg.norm(co.max(0)-co.min(0))
        dep = np.array([bvh.find_nearest(Vector(v))[3] or 0. for v in co]); q.attributes.new("army_rest", "FLOAT_VECTOR", "POINT").data.foreach_set("vector", (co*rest_scale).ravel().astype(np.float32)); q.attributes.new("depth", "FLOAT", "POINT").data.foreach_set("value", dep.astype(np.float32))
        q.vertices.foreach_set("co", (co-ce).ravel()); q.update(); q.shade_smooth(); q.set_sharp_from_angle(angle=math.radians(32)); q.name = "%s_%03d" % (name, len(out)); q.materials.clear()
        for m in mats: q.materials.append(m)
        q["ce"] = [float(x) for x in ce]; q["size"] = float(size); out.append((q, ce, size))
    bpy.data.objects.remove(bo); print("SHARDS %s: %d of %d, %d lost, %d faces" % (name, len(out), n, lost, sum(len(q.polygons) for q, _, _ in out)), flush=True)
    sl = [[m for m in q.materials] for q, _, _ in out]
    for q, _, _ in out: q.materials.clear()
    bpy.data.libraries.write(cf, {q for q, _, _ in out}, fake_user=True)
    for (q, _, _), l in zip(out, sl):
        for m in l: q.materials.append(m)
    return out
def splinter(rng, name, mats, flat=.12):
    """small sharp flake"""
    b = bmesh.new(); k = int(rng.integers(5, 9)); L = rng.uniform(1.2, 2.6)
    for _ in range(k): b.verts.new((rng.uniform(-.5, .5)*L, rng.uniform(-.5, .5), rng.uniform(-.5, .5)*flat*2))
    bmesh.ops.convex_hull(b, input=b.verts[:]); bmesh.ops.delete(b, geom=[v for v in b.verts if not v.link_faces], context="VERTS"); me = bpy.data.meshes.new(name); b.to_mesh(me); b.free()
    for m in mats: me.materials.append(m)
    return me
