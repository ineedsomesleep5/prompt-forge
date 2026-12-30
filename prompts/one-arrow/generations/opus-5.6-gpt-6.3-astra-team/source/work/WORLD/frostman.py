"""one published man in fire light, frost as published / as it is now: q.py gpu --gb 5 -- --python work/WORLD/frostman.py -- name out.png [new]"""
import sys; sys.path.insert(0, "core"); from common import *
import frost
a = args(); reset(); setup_render(w=700, h=800, spp=32); s = bpy.context.scene; w = bpy.data.worlds.new("w"); s.world = w; w.use_nodes = True; bg = next(x for x in w.node_tree.nodes if x.type == 'BACKGROUND'); bg.inputs[0].default_value = (.05, .06, .08, 1)
with bpy.data.libraries.load(P("publish", a[0] + ".blend")) as (A, B): B.collections = A.collections[:1]
c = B.collections[0]; s.collection.children.link(c); s.frame_set(330); bpy.context.view_layer.update(); print("MAN", c.name, [g.name for g in bpy.data.node_groups if "FROST" in g.name])
if "new" in a: frost.refresh()
dg = bpy.context.evaluated_depsgraph_get(); P3 = [o.matrix_world @ Vector(v) for o in c.all_objects if o.type == 'MESH' and not o.hide_render for v in o.evaluated_get(dg).bound_box]; lo = Vector([min(p[i] for p in P3) for i in range(3)]); hi = Vector([max(p[i] for p in P3) for i in range(3)]); m = (lo + hi) / 2; h = hi.z - lo.z; print("MAN box", lo, hi); t = Vector((m.x, m.y, hi.z - h * .30))
area("K", t + Vector((2, 2.5, .8)), t, 1., 260, (1, .47, .17)); area("F", t + Vector((-1, -2, 4)), t, 4, 260, (.6, .76, 1)); camera(t + Vector((-1.6, 1.7, .55)), t, 52, 8); render(a[1])
