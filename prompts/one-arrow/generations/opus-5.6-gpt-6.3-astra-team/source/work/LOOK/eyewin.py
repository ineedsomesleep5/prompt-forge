"""q.py cpu -- --python work/LOOK/eyewin.py -- frames : where must a lamp stand so that the wet film of A's eye mirrors it at a wanted spot of the iris, and what is in the way"""
import sys, time; sys.path.insert(0, "core"); from common import *
import film, bpy, numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
fr = [int(x) for x in args()[0].split(",")]; S = film.build(fr, None, None, ["B7", "B8"], ()); s = S.scene; S.camera()
for f in fr:
    s.frame_set(f); dg = bpy.context.evaluated_depsgraph_get(); c = S.cam_at(f); C = Vector(c.loc)
    obs = [o for o in s.objects if o.type == 'MESH' and not o.hide_render]; fl = [o for o in obs if "_eye." in o.name and o.name.endswith("_film")]
    best = None
    for o in fl:
        q = (o.matrix_world.translation - C); x, y = q.dot(Vector(c.right)) / q.dot(Vector(c.fwd)), q.dot(Vector(c.up)) / q.dot(Vector(c.fwd)); k = c.lens / 36
        if best is None or abs(x * k) < abs(best[1]): best = (o, x * k, y * k)
    o = best[0]; e = o.evaluated_get(dg); me = e.to_mesh(); M = o.matrix_world; bv = BVHTree.FromPolygons([M @ v.co for v in me.vertices], [p.vertices for p in me.polygons]); print("RESULT", f, o.name, "screen", round(best[1] + .5, 3), round(best[2], 3), "at", [round(v, 4) for v in M.translation], "verts", len(me.vertices), "names", [q.name for q in obs if "_eye." in q.name][:12])
    ir = next((q for q in obs if q.name == o.name.replace("_film", "_iris")), None); P0 = [ir.matrix_world @ v.co for v in ir.evaluated_get(dg).to_mesh().vertices] if ir else None
    if P0: ic = sum(P0, Vector()) / len(P0); R = max((p - ic).length for p in P0)
    else: ic, R = M.translation, .006
    up, rt = Vector(c.up), Vector(c.right); hide = [q for q in obs if "_eye." in q.name]
    [q.hide_set(True) for q in hide]; dg = bpy.context.evaluated_depsgraph_get()
    for a, b in ((-.35, .5), (0, .5), (.35, .5), (0, .3), (-.5, .2), (.5, .2)):
        t = ic + rt * a * R + up * b * R; d = (t - C).normalized(); h, n, i, w = bv.ray_cast(C, d)
        if h is None: print("RESULT   ", (a, b), "misses the film"); continue
        if n.dot(d) > 0: n = -n
        r = d - 2 * d.dot(n) * n; ok, hp, hn, hi, ho, hm = s.ray_cast(dg, h + r * .0005, r, distance=4.); lamp = h + r * 1.2; print("RESULT   ", (a, b), "iris R", round(R, 4), "lamp at 1.2 m", [round(v, 3) for v in lamp], "blocked by " + ho.name + f" {(hp - h).length:.3f}" if ok else "free")
    [q.hide_set(False) for q in hide]
