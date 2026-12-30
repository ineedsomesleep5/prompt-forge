"""banners against the burning sky: lookf.py -- out"""
import sys, glob; sys.path[:0] = ['core', 'work/ARMY']; from common import *; import props
reset(); s = setup_render(w=1500, h=800, spp=32); M = props.mats(); a = args()
def load(f):
    with bpy.data.libraries.load(P(f"work/ARMY/data/{f}.blend")) as (x, y): y.objects = [n for n in x.objects if not n.startswith("AP") or n.endswith("_0")]
    for o in y.objects:
        s.collection.objects.link(o)
        for i, m in enumerate(o.data.materials): o.data.materials[i] = M[m.name.split(".")[0][5:]]
    return y.objects
w = bpy.data.worlds.new("W"); s.world = w; w.use_nodes = True; bg = next(x for x in w.node_tree.nodes if x.type == 'BACKGROUND'); bg.inputs[0].default_value = (.30, .37, .48, 1); bg.inputs[1].default_value = .16
fl = []; [fl.extend(load(os.path.basename(f)[:-6])) for f in sorted(glob.glob(P("work/ARMY/data/flag_*.blend")))]
for i, o in enumerate(fl): o.location = (0 if i < 8 else 1.4, -(i % 8) * 1.1 - (i // 8) * .55, 0 if i < 8 else 2.4)
sa = []; [sa.extend(load(os.path.basename(f)[:-6])) for f in sorted(glob.glob(P("work/ARMY/data/sashi_*.blend")))]
for i, o in enumerate(sa): o.location = (-2.5, .2 - i * .62, .8)
bpy.ops.mesh.primitive_plane_add(size=60, location=(30, -4, 5), rotation=(0, math.pi / 2, 0)); m = bpy.data.materials.new("sky"); m.use_nodes = True; nt = m.node_tree; e = nt.nodes.new('ShaderNodeEmission'); e.inputs[0].default_value = (1, .55, .25, 1); e.inputs[1].default_value = .55; nt.links.new(e.outputs[0], next(n for n in nt.nodes if n.type == 'OUTPUT_MATERIAL').inputs[0]); bpy.context.object.data.materials.append(m)
if os.environ.get("ARMY_CPU"): s.cycles.device = "CPU"; s.cycles.denoiser = "OPENIMAGEDENOISE"; s.cycles.samples = 12; s.render.threads_mode = "FIXED"; s.render.threads = 8
camera((-13, -4, 2.2), (0, -4, 4.1), 46); render(a[0])
