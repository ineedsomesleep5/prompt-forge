"""still of built soldiers: look.py -- out ids level [view]"""
import sys; sys.path[:0] = ['core', 'work/ARMY']; from common import *
a = args(); out, ids, lv = a[0], [int(x) for x in a[1].split(",")], a[2]; view = a[3] if len(a) > 3 else "back"; reset(); s = setup_render(w=int(a[4]) if len(a) > 4 else 1600, h=int(a[5]) if len(a) > 5 else 900, spp=48); n = len(ids)
for j, i in enumerate(ids):
    with bpy.data.libraries.load(P(f"work/ARMY/data/sol_{i:03d}.blend")) as (x, y): y.objects = [f"AS_{i:03d}_{l}" for l in lv]
    for k, o in enumerate(y.objects): s.collection.objects.link(o); o.location = (k * 1.2, -j * .95 if len(lv) == 1 else -j * 1.0, 0)
import amats; M = amats.all_()
for o in s.objects:
    if o.type == "MESH":
        for q, m in enumerate(o.data.materials): o.data.materials[q] = M.get(m.name.split(".")[0][5:], m)
w = bpy.data.worlds.new("W"); s.world = w; w.use_nodes = True; bg = next(x for x in w.node_tree.nodes if x.type == 'BACKGROUND'); bg.inputs[0].default_value = (.30, .37, .48, 1); bg.inputs[1].default_value = .55; mid = Vector(((len(lv) - 1) * .6, -(n - 1) * .475, 1.0))
area("K", mid + Vector((9, 2, 3.0)), mid, 6, 900, (1, .74, .52)); area("F", mid + Vector((-4, -3, 6)), mid, 6, 160, (.6, .75, 1))
bpy.ops.mesh.primitive_plane_add(size=60); m = bpy.data.materials.new("g"); m.use_nodes = True; next(x for x in m.node_tree.nodes if x.type == 'BSDF_PRINCIPLED').inputs[0].default_value = (.35, .37, .40, 1); bpy.context.object.data.materials.append(m)
CL = (mid.x, mid.y, 0)
V = dict(top=((-1.9, .3, 2.75), 28), b1=((-2.3, .1, 1.9), 50), f1=((2.6, .2, 1.7), 50), back=((-4.6 - n * .35, 0, 2.6), 35), front=((4.6 + n * .35, 0, 1.6), 35), close=((-1.35, .55, 2.15), 30), side=((0, -6, 1.6), 35))[view]; camera(mid + Vector(V[0]) - Vector((0, 0, 1)), mid + Vector((0, 0, .15 if view != "close" else .45)), V[1], fstop=None); render(out)
for extra in a[6:]:       # more views in the same run: view:lens:out
    v, o2 = extra.split(":", 1); q = dict(top=((-1.9, .3, 2.75), 28), b1=((-2.3, .1, 1.9), 50), f1=((2.4, .2, 1.72), 60), hatb=((-1.1, .3, 2.25), 50))[v]; tz = dict(top=.15, b1=.15, f1=.45, hatb=.62)[v]; camera(mid + Vector(q[0]) - Vector((0, 0, 1)), mid + Vector((0, 0, tz)), q[1]); render(o2)
