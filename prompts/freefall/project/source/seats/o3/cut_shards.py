"""O3: 4 to 9 (finial 24) pieces of each main crystal, original facets outside, curved rippled breaks inside. Same table format as seats/o2/shards.json."""
import bpy, sys, os, json, math, time
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from geo import *
import solid as SO
T0 = time.time(); only = sys.argv[sys.argv.index("--") + 1].split(","); tag = sys.argv[sys.argv.index("--") + 2]
N = dict(oct26=4, drop_k=7, spear200=8, ball50=7, spear60=4, dish=14, oct14=4, oct20=4, ball20=5, ball34=6, drop_s=5, drop_m=6, drop_l=8, spear90=5, spear115=6, spear140=7, rosette=5, rosette_s=4, bobeche=9, spire=9, spire_s=6, boss=6, finial=24)
bpy.ops.wm.read_factory_settings(use_empty=True)
with bpy.data.libraries.load(os.path.join(HERE, "parts.blend")) as (a, b): b.objects = ["O3_" + n for n in only]
C = bpy.data.collections.new("O3_SHARDS"); bpy.context.scene.collection.children.link(C); out = []
for nm in only:
    src = bpy.data.objects["O3_" + nm]; v, _, _ = SO.arrays(src); f = [list(p.vertices) for p in src.data.polygons if p.material_index == 0]; use = sorted({i for q in f for i in q}); ix = {i: k for k, i in enumerate(use)}
    v = v[use]; f = [[ix[i] for i in q] for q in f]; rng = np.random.default_rng(sum(map(ord, nm))); P = [SO.mesh_ob("p", v, f)]; vols = [volume(v, f)]; whole = vols[0]; tries = 0
    size = float((v.max(0) - v.min(0)).max())
    while len(P) < N[nm] and tries < N[nm] * 5:
        tries += 1; i = int(np.argmax(vols)); pv, pf, _ = SO.arrays(P[i]); lo, hi = pv.min(0), pv.max(0); e = hi - lo; s = float(e.max()); n = rng.normal(size=3) * .55; n[int(np.argmax(e))] += rng.choice((-1, 1)) * 1.3; n /= np.linalg.norm(n)
        mid = (lo + hi) / 2 + (rng.random(3) - .5) * e * .34; rad = s * rng.uniform(.8, 2.4); cen = mid - n * rad; edge = pv[int(np.argmin(np.linalg.norm(pv - mid, axis=1) + rng.random(len(pv)) * s * .5))]
        cu = SO.wave_sphere(cen, rad, edge, s * .011, max(s * .10, .0016), rng, 5 if nm != "finial" else 6); a, b = SO.boolean(P[i], cu, "INTERSECT"), SO.boolean(P[i], cu, "DIFFERENCE"); r = []
        for o in (a, b):
            q = SO.arrays(o); r.append((volume(q[0], q[1]) if q[1] else 0.0, open_edges(q[1]) if q[1] else 9))
        ok = all(x[0] > whole * .02 and x[1] == 0 for x in r) and abs(r[0][0] + r[1][0] - vols[i]) < vols[i] * .01
        SO.wipe(cu)
        if ok: SO.wipe(P[i]); P[i] = a; vols[i] = r[0][0]; P.append(b); vols.append(r[1][0])
        else: SO.wipe(a, b)
    slot = src.data.materials[0]
    for j, o in enumerate(P):
        pv, pf, ps = SO.arrays(o); t = np.array([(q[0], q[k], q[k + 1]) for q in pf for k in range(1, len(q) - 1)]); A, B, D = pv[t[:, 0]], pv[t[:, 1]], pv[t[:, 2]]; w = np.einsum("ij,ij->i", A, np.cross(B, D)); c = ((A + B + D) / 4 * w[:, None]).sum(0) / w.sum()
        o.data.vertices.foreach_set("co", (pv - c).astype(np.float32).ravel()); o.data.materials.clear(); o.data.materials.append(slot); o.data.polygons.foreach_set("material_index", [0] * len(pf)); o.data.set_sharp_from_angle(angle=math.radians(40)); o.data.update()
        o.name = o.data.name = f"O3S_{nm}_{j:02d}"; bpy.context.scene.collection.objects.unlink(o); C.objects.link(o)
        out.append(dict(name=o.name, src=nm, j=j, off=c.tolist(), half=((pv.max(0) - pv.min(0)) / 2).tolist(), vol=float(vols[j])))
    print("SHARDS", nm, len(P), "of", N[nm], "faces", sum(len(o.data.polygons) for o in P), "volume kept", round(sum(vols) / whole, 4), round(time.time() - T0, 1), "s", flush=True)
for o in list(bpy.data.objects):
    if not o.name.startswith("O3S_"): bpy.data.objects.remove(o)
os.makedirs(os.path.join(HERE, "stage"), exist_ok=True); json.dump(out, open(os.path.join(HERE, "stage", f"shards_{tag}.json"), "w")); bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE, "stage", f"shards_{tag}.blend"))
