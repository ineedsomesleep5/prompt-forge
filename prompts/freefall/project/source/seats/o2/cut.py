"""O2 (inside Blender): cuts O3's crystals into shards once (Voronoi cells, the outer facets stay), makes splinters, glass grains and wood splinters.
Writes seats/o2/shards.blend and shards.json (kind, offset and size of every shard in the frame of its whole piece)."""
import bpy, bmesh, json, sys, math
from pathlib import Path
import numpy as np
from mathutils import Vector
H = Path(__file__).resolve().parent; ROOT = H.parents[1]; rng = np.random.default_rng(5)
N = dict(oct14=2, oct20=3, ball20=4, ball34=5, drop_s=4, drop_m=7, drop_l=11, spear90=6, spear115=7, spear140=9, finial=70, bobeche=10, spire=14, spire_s=8, rosette=5, rosette_s=4, bulb=9)
bpy.ops.wm.read_factory_settings(use_empty=True); K = json.loads((ROOT / "layout/kinds.json").read_text()); 
for d in K:                          # anything of glass that is new in the table
    if (d["material"].startswith("crystal") or d["material"] == "lamp_glass") and d["name"] not in N and d["name"] != "hero_drop": N[d["name"]] = int(np.clip(3 + max(d["half"]) * 70, 3, 11))
O3S = {d["src"] for d in json.loads((ROOT / "seats/o3/shards.json").read_text())}      # O3 breaks the crystals (curved, rippled faces); here only what O3 has not got, bulbs, the touch, splinters, grains, wood
want = {d["name"]: d for d in K if d["name"] in N}
with bpy.data.libraries.load(str(ROOT / "seats/o3/parts.blend"), link=False) as (a, b): b.objects = [d["object"] for d in want.values() if d["object"] in a.objects]
mb = bpy.data.materials.new("crystal_break"); C = bpy.data.collections.new("O2_SHARDS"); bpy.context.scene.collection.children.link(C); out = []


def put(name, bm, mats, src, j, wood=False):
    bm.verts.ensure_lookup_table(); v = np.array([x.co for x in bm.verts])
    if len(v) < 4: return False
    vol = abs(bm.calc_volume()); c = v.mean(0) if vol < 1e-12 else None
    if c is None:                    # centre of mass
        t = bm.copy(); bmesh.ops.triangulate(t, faces=t.faces[:]); P = np.array([[l.vert.co for l in f.loops] for f in t.faces]); o = v.mean(0); P = P - o; w = np.einsum("ij,ij->i", P[:, 0], np.cross(P[:, 1], P[:, 2])) / 6; c = o + (P.sum(1) / 4 * w[:, None]).sum(0) / w.sum() if abs(w.sum()) > 1e-13 else o; t.free()
        if not (np.all(c > v.min(0)) and np.all(c < v.max(0))): c = o
    bmesh.ops.translate(bm, vec=Vector(-c), verts=bm.verts[:]); me = bpy.data.meshes.new(name); bm.to_mesh(me)
    for m in mats: me.materials.append(m)
    ob = bpy.data.objects.new(name, me); C.objects.link(ob); out.append(dict(name=name, src=src, j=j, off=[float(x) for x in c], half=[float(x) for x in (v.max(0) - v.min(0)) / 2], vol=vol)); return True


for nm, d in want.items():
    if nm in O3S and nm != "bulb": continue
    ob = bpy.data.objects.get(d["object"])
    if ob is None: print("missing", nm); continue
    bm0 = bmesh.new(); bm0.from_mesh(ob.data); slots = d.get("slots", ["crystal"]); keep = [i for i, s in enumerate(slots) if s != "brass"]
    bmesh.ops.delete(bm0, geom=[f for f in bm0.faces if f.material_index not in keep], context="FACES"); V = np.array([v.co for v in bm0.verts]); lo, hi = V.min(0), V.max(0)
    if nm == "bulb":                 # thin glass: a second, inner skin
        F = [f for f in bm0.faces]; bmesh.ops.solidify(bm0, geom=F, thickness=.0007)
    n = N[nm]; S = []
    while len(S) < n:
        p = lo + (hi - lo) * rng.random(3); q = V[rng.integers(len(V))]; p = q + (p - q) * rng.uniform(.1, .8)
        if nm in ("finial",): p = V[rng.integers(len(V))] * rng.random() ** .55
        if nm.startswith("spear") or nm.startswith("drop"): p[2] = lo[2] + (hi[2] - lo[2]) * rng.random() ** 1.5
        S.append(p)
    S = np.array(S); j = 0
    for i in range(n):
        bm = bm0.copy()
        for k in np.argsort(((S - S[i]) ** 2).sum(1))[1:26]:
            no = S[k] - S[i]; g = bm.verts[:] + bm.edges[:] + bm.faces[:]
            if not bm.verts: break
            r = bmesh.ops.bisect_plane(bm, geom=g, plane_co=Vector((S[k] + S[i]) / 2), plane_no=Vector(no), clear_outer=True); e = [x for x in r["geom_cut"] if isinstance(x, bmesh.types.BMEdge)]
            if e and nm != "bulb":
                for f_ in bmesh.ops.holes_fill(bm, edges=e, sides=0)["faces"]: f_.material_index = len(ob.data.materials)
        if bm.verts and put("O2_%s_%02d" % (nm, j), bm, list(ob.data.materials) + [mb], nm, j): j += 1
        bm.free()
    bm0.free(); print(nm, j)


for nm in ("drop_m", "drop_l"):
    ob = bpy.data.objects[want[nm]["object"]]; h = np.array(want[nm]["half"]); co = Vector((h[0] * .50, 0, -h[2] * .30)); no = Vector((.72, .22, -.62)).normalized()
    for j, sgn in enumerate((1, -1)):
        bm = bmesh.new(); bm.from_mesh(ob.data); g = bm.verts[:] + bm.edges[:] + bm.faces[:]; r = bmesh.ops.bisect_plane(bm, geom=g, plane_co=co, plane_no=no * sgn, clear_outer=True); e = [x for x in r["geom_cut"] if isinstance(x, bmesh.types.BMEdge)]
        for f_ in bmesh.ops.holes_fill(bm, edges=e, sides=0)["faces"]: f_.material_index = len(ob.data.materials)
        put("O2_touch_%s_%02d" % (nm, j), bm, list(ob.data.materials) + [mb], "touch_" + nm, j); bm.free()


def sliver(name, src, j, L, W, T, k, mat):
    bm = bmesh.new(); a = rng.uniform(0, 6.28, k); a.sort(); r = np.stack([np.cos(a) * W, np.sin(a) * W * .5 + rng.normal(0, T, k)], 1)
    P = [(x, y, z + rng.normal(0, .1 * L)) for z, s in ((-L * .5, 1), (L * .5, rng.uniform(.15, .6))) for x, y in r * s]
    for p in P: bm.verts.new(p)
    bmesh.ops.convex_hull(bm, input=bm.verts[:]); put(name, bm, [mat], src, j); bm.free()


mg = mb or next((m for m in bpy.data.materials if "crystal" in m.name.lower()), None) or bpy.data.materials.new("crystal"); mw = bpy.data.materials.new("O2_wood")
for j in range(6): sliver("O2_splinter_%02d" % j, "splinter", j, .010, rng.uniform(.0014, .004), .0006, 4, mg)
for j in range(4): sliver("O2_grain_%02d" % j, "grain", j, .0022, .0012, .0004, 4, mg)
for j in range(5): sliver("O2_wood_%02d" % j, "wood", j, .05, rng.uniform(.002, .006), .001, 5, mw)
O3L = json.loads((ROOT / "seats/o3/shards.json").read_text()); own = {d["src"] for d in out}
(H / "shards.json").write_text(json.dumps([dict(d, lib="o2") for d in out] + [dict(d, lib="o3") for d in O3L if d["src"] not in own])); bpy.ops.wm.save_as_mainfile(filepath=str(H / "shards.blend")); print(len(out), "own +", len(O3L), "of O3")
