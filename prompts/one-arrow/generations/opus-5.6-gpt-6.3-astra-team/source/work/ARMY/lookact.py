"""actors: all key poses side by side. lookact.py -- NAME out [view]"""
import sys, json; sys.path[:0] = ['core', 'work/ARMY']; from common import *; import numpy as np, amats, props
a = args(); nm, out = a[0], a[1]; reset(); s = setup_render(w=1800, h=700, spp=32); M = props.mats()
with bpy.data.libraries.load(P(f"work/ARMY/data/act_{nm}.blend")) as (x, y): y.objects = list(x.objects)
o = y.objects[0]; me = o.data; n = len(me.vertices); inf = json.load(open(P(f"work/ARMY/data/act_{nm}.json"))); PK = [np.zeros(n * 3, 'f')]; me.vertices.foreach_get('co', PK[0])
for j in range(1, len(inf["keys"])): v = np.zeros(n * 3, 'f'); me.attributes[f"p{j}"].data.foreach_get('vector', v); PK.append(v)
PK = [p.reshape(-1, 3) for p in PK]; print("max step between keys", [round(float(np.linalg.norm(b - a_, axis=1).max()), 3) for a_, b in zip(PK, PK[1:])], "p99", [round(float(np.quantile(np.linalg.norm(b - a_, axis=1), .99)), 3) for a_, b in zip(PK, PK[1:])])
for i, m in enumerate(me.materials): me.materials[i] = M[m.name.split(".")[0][5:]]
with bpy.data.libraries.load(P("work/ARMY/data/spears.blend")) as (x, y): y.objects = ["AP_000_0"]
sp = y.objects[0]
for i, m in enumerate(sp.data.materials): sp.data.materials[i] = M[m.name.split(".")[0][5:]]
step_ = max(1, len(PK) // 7) if (len(a) < 3 or a[2] == 'back') else 1
for j, p in enumerate(PK):
    if j % step_: continue
    q = me.copy(); q.vertices.foreach_set('co', p.ravel()); q.update(); b = bpy.data.objects.new("k", q); s.collection.objects.link(b); b.location = (0, -j * 1.25, 0); K = inf["keys"][j]; t = sp.copy(); s.collection.objects.link(t); d = Vector(K["dir"]).normalized(); t.rotation_mode = 'QUATERNION'; t.rotation_quaternion = d.to_track_quat('Z', 'Y'); t.location = Vector(K["grip"]) - d * K["b"] + b.location
w = bpy.data.worlds.new("W"); s.world = w; w.use_nodes = True; bg = next(x for x in w.node_tree.nodes if x.type == 'BACKGROUND'); bg.inputs[0].default_value = (.30, .37, .48, 1); bg.inputs[1].default_value = .5
c = Vector((0, -3.1, 1.3)); area("K", c + Vector((8, 3, 3.0)), c, 6, 900, (1, .74, .52)); area("F", c + Vector((-4, -3, 6)), c, 6, 200, (.6, .75, 1))
v = a[2] if len(a) > 2 else "back"
if v == "back": camera((-6.6, -3.1, 1.9), (0, -3.1, 1.35), 34)
if v == "face": k = int(a[3]); m = Vector(inf["keys"][k]["mouth"]) + Vector((0, -k * 1.25, .04)); f = Vector(inf["keys"][k]["fwd"]); s.render.resolution_x = 1000; camera(m + f * .62 + Vector((-.10, .02, -.02)), m, 50)
if os.environ.get("ARMY_CPU"):
    s.cycles.device = "CPU"; s.cycles.denoiser = "OPENIMAGEDENOISE"; s.cycles.samples = 12; s.render.resolution_percentage = 55; s.render.threads_mode = "FIXED"; s.render.threads = 8
render(out)
