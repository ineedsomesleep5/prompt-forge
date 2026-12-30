"""how large and how visible is the place where the broom meets the fallen E, per frame"""
import sys; sys.path[:0] = [r"{{FOLDER}}/common"]
import bpy, ct, numpy as np
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view as W
s = ct.reset(); R = ct.ROOT + "/seats/"; ct.append(R + "SHELL/out/shell.blend", "SHELL"); ct.append(R + "SHOPS/out/shops.blend", "SHOPS"); ct.append(R + "DECAY/out/decay.blend", "DECAY"); cam = ct.film_camera(s); s.render.resolution_x, s.render.resolution_y = 1920, 1080
bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); E, B = bpy.data.objects["SHOPS_TV_fallen_E"], bpy.data.objects["DECAY_plastic_broom"]
def pts(o, n=60):
    d = o.data; return [o.matrix_world @ d.vertices[i].co for i in range(0, len(d.vertices), max(1, len(d.vertices) // n))]
pe, pb = pts(E), [p for p in pts(B, 400) if p.z < .45]
for f in range(200, 470, 6):
    s.frame_set(f); o = cam.matrix_world.translation.copy(); out = []
    for P, own in ((pe, E), (pb, B)):
        q = [W(s, cam, p) for p in P]; k = [i for i, c in enumerate(q) if 0 < c.x < 1 and 0 < c.y < 1 and c.z > 0]
        if not k: out.append("-"); continue
        see = 0
        for i in k[::3]:
            d = P[i] - o; L = d.length; hit, loc, *_x, ob, _m = s.ray_cast(dg, o, d.normalized()); see += (not hit) or (loc - o).length > L - .03
        X = [q[i].x * 1920 for i in k]; Y = [(1 - q[i].y) * 1080 for i in k]; out.append("%d-%d,%d-%d seen %d%%" % (min(X), max(X), min(Y), max(Y), 100 * see / len(k[::3])))
    if out != ["-", "-"]: print("F", f, "E", out[0], "| broom foot", out[1])
