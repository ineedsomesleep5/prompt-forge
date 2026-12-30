"""what is that thing: t_ray.py -- FRAME u,v;u,v MODULES : object under a picture point (u, v from the top left, 0..1)"""
import sys; sys.path[:0] = ["core"]; import bpy, film; from mathutils import Vector
a = sys.argv[sys.argv.index("--") + 1:]; f = int(a[0]); S = film.build([f], None, {}, a[2].split(","), []); s = S.scene; s.frame_set(f); dg = bpy.context.evaluated_depsgraph_get(); c = S.cam_at(f); k = c.lens / 36
for q in a[1].split(";"):
    u, v = map(float, q.split(",")); d = (c.fwd + c.right * ((u - .5) / k) + c.up * ((.5 - v) / k * 9 / 16)).normalized(); o = Vector(c.loc)
    for n in range(8):
        h, p, nm, fi, ob, mx = s.ray_cast(dg, o, d)
        if not h: break
        mt = None
        try: e = ob.evaluated_get(dg); me = e.data; mt = me.materials[me.polygons[fi].material_index].name
        except Exception as x: mt = repr(x)[:60]
        print("T_RAY", q, n, ob.name, "| mesh", getattr(ob.data, "name", None), "| mat", mt, "| at", [round(x, 2) for x in p], flush=True); o = p + d * .01
