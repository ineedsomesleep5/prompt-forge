"""the corridor through the real lens on the CPU, plain light: lens.py -- out frames.."""
import sys, json, math; sys.path[:0] = ['core', 'work/ARMY']; from common import *; import numpy as np
from mathutils import Quaternion
a = args(); out = a[0]; FR = [int(x) for x in a[1:]]; reset(); s = setup_render(w=800, h=450, spp=10); D = "work/ARMY/stage/"
s.cycles.device = "CPU"; s.cycles.denoiser = "OPENIMAGEDENOISE"; s.render.threads_mode = "FIXED"; s.render.threads = 10
F = {e['n']: e for e in json.load(open(P('core/cams/FILM.json')))['f']}; A = json.load(open(P(D + "army_actors.json"))); L = np.load(P(D + "army_layout.npz")); men = L['men']; import importlib.util
sp = importlib.util.spec_from_file_location("an", P("work/ARMY/army_next.py")); an = importlib.util.module_from_spec(sp); sp.loader.exec_module(an)
k = np.where((men[:, 0] > 5.5) & (men[:, 0] < 22) & (np.abs(men[:, 1]) < 3.2))[0]; V = sorted({int(v) for v in men[k, 4]})
import amats, props; M = props.mats()
def load(f, n):
    with bpy.data.libraries.load(P(f)) as (x, y): y.objects = n or list(x.objects)
    for o in y.objects:
        for i, m in enumerate(o.data.materials): o.data.materials[i] = M[m.name.split(".")[0][5:]]
    return y.objects
from ground import ground_z as GZ
SO = {v: load(f"work/ARMY/data/sol_{v:03d}.blend", [f"AS_{v:03d}_1"])[0] for v in V}
for i in k: m = men[i]; o = bpy.data.objects.new("m", SO[int(m[4])].data); s.collection.objects.link(o); o.location = (m[0], m[1], float(GZ(m[0], m[1]))); o.rotation_euler[2] = m[2]; o.scale = (m[3],) * 3; o["rnd"] = float(m[8])
SPO = {o.name[:6]: o for o in load("work/ARMY/data/spears.blend", None) if o.name.endswith("_1")}; act = []
for q, c in enumerate(A):
    o = load(f"work/ARMY/data/act_{c['name']}.blend", None)[0]; s.collection.objects.link(o); o.location = (*c["at"], c["z"]); o.rotation_euler[2] = c["yaw"]; o["rnd"] = .37 + .21 * q; n = len(o.data.vertices); X = [np.zeros(n * 3, 'f') for _ in c["keys"]]; o.data.vertices.foreach_get('co', X[0]); [o.data.attributes[f"p{j}"].data.foreach_get('vector', X[j]) for j in range(1, len(X))]; t = bpy.data.objects.new("sp", SPO[f"AP_{c['spear']:03d}"].data); s.collection.objects.link(t); t.parent = o; t.rotation_mode = 'QUATERNION'; act.append((c, o, np.array(X), t))
for r_ in L['spears'][(L['spears'][:, 0] > 5.5) & (L['spears'][:, 0] < 22) & (np.abs(L['spears'][:, 1]) < 3.2)]:      # the shafts of these men
    n_ = f"AP_{int(r_[9]):03d}"
    if n_ in SPO: t = bpy.data.objects.new("s", SPO[n_].data); s.collection.objects.link(t); d_ = Vector([float(q) for q in r_[5:8]]); t.location = Vector((float(r_[0] + r_[2]), float(r_[1] + r_[3]), float(GZ(r_[0], r_[1]) + r_[4]))) - d_ * float(r_[8]); t.rotation_euler = d_.to_track_quat('Z', 'Y').to_euler()
bpy.ops.mesh.primitive_plane_add(size=200); g = bpy.data.materials.new("g"); g.use_nodes = True; next(x for x in g.node_tree.nodes if x.type == 'BSDF_PRINCIPLED').inputs[0].default_value = (.3, .32, .35, 1); bpy.context.object.data.materials.append(g)
w = bpy.data.worlds.new("W"); s.world = w; w.use_nodes = True; bg = next(x for x in w.node_tree.nodes if x.type == 'BACKGROUND'); bg.inputs[0].default_value = (.45, .52, .65, 1); bg.inputs[1].default_value = .8; area("K", (60, 5, 14), (14, 0, 1.6), 14, 60000, (1, .6, .3))
cd = bpy.data.cameras.new("c"); co = bpy.data.objects.new("c", cd); s.collection.objects.link(co); s.camera = co; co.rotation_mode = 'QUATERNION'; cd.sensor_width = 36; cd.clip_start = .01
for f in FR:
    e = F[f]; co.location = e['loc']; co.rotation_quaternion = Quaternion(e['quat']); cd.lens = e['lens']
    for c, o, X, t in act:
        W = an.weights(f, c["f"]); o.data.vertices.foreach_set('co', (W[:, None] * X).sum(0).astype('f')); o.data.update(); K = c["keys"]; d = Vector(W @ np.array([q["dir"] for q in K])).normalized(); t.location = Vector(W @ np.array([q["grip"] for q in K])) - d * float(W @ np.array([q["b"] for q in K])); t.rotation_quaternion = d.to_track_quat('Z', 'Y')
    render(f"{out}_{f}.png")
