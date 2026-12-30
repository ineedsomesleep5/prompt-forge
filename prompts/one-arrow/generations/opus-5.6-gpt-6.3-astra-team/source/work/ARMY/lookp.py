"""props under dusk light: macro of shafts, heads, flags"""
import sys, glob; sys.path[:0] = ['core', 'work/ARMY']; from common import *; import props
reset(); s = setup_render(w=1500, h=860, spp=64); M = props.mats(); a = args(); tag = a[0] if a else "p"
def load(f, names=None):
    with bpy.data.libraries.load(P(f"work/ARMY/data/{f}.blend")) as (x, y): y.objects = names or [n for n in x.objects if not n.startswith("AP") or n.endswith("_0")]
    for o in y.objects:
        s.collection.objects.link(o)
        for i, m in enumerate(o.data.materials): o.data.materials[i] = M[m.name.split(".")[0][5:]]
    return y.objects
w = bpy.data.worlds.new("W"); s.world = w; w.use_nodes = True; bg = next(x for x in w.node_tree.nodes if x.type == 'BACKGROUND'); bg.inputs[0].default_value = (.30, .37, .48, 1); bg.inputs[1].default_value = .6
sp = sorted(load("spears"), key=lambda o: o.name)
for i, o in enumerate(sp): o.location = (.0, (i - 5) * .13, 0); o.rotation_euler[2] = i * 1.3
area("K", (4, 2.0, 3.4), (0, 0, 2.4), 3, 420, (1, .66, .40)); area("F", (-3, -3, 4), (0, 0, 2.4), 4, 60, (.6, .75, 1))
camera((-.62, 0, 2.35), (0, 0, 2.42), 30, fstop=5.6, focus=.62); render(f"stills/ARMY/{tag}_shaft.png")
camera((-1.4, 0, 3.75), (0, 0, 3.75), 35); render(f"stills/ARMY/{tag}_heads.png")
for o in sp: o.hide_render = True
fl = []; [fl.extend(load(os.path.basename(f)[:-6])) for f in sorted(glob.glob(P("work/ARMY/data/flag_*.blend")))]
for i, o in enumerate(fl): o.location = (0, 20 + i * 1.25, 0)
sa = []; [sa.extend(load(os.path.basename(f)[:-6])) for f in sorted(glob.glob(P("work/ARMY/data/sashi_*.blend")))]
for i, o in enumerate(sa): o.location = (-1, 20.3 + i * 1.6, .6)
area("K2", (8, 25, 4), (0, 23, 3), 5, 1500, (1, .66, .40)); camera((-9, 23.4, 1.8), (0, 23.4, 2.9), 34); render(f"stills/ARMY/{tag}_flags.png")
