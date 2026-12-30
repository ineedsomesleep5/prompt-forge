"""B5 THE BANNER (f433-552). Owner: FIRE. Stand-in: dark cloth across the path at x = 52, glowing lower edge."""
import bpy, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "core"))
import path, fire
RANGE = (230, 640)
def build(S):
    b = fire.BANNER; c = fire._coll(); n, m = 14, 60; vs = []; fs = []
    for j in range(m + 1):
        for i in range(n + 1): u = i / n - .5; vs.append((b["x"] + .05 * __import__("math").sin(j * .35 + i * .3), u * b["w"], b["top"] - j / m * b["h"]))
    for j in range(m):
        for i in range(n):
            u, z = (i + .5) / n - .5, b["top"] - (j + .5) / m * b["h"]
            if (u * b["w"]) ** 2 + (z - 1.7) ** 2 > .16 ** 2 or True: a = j * (n + 1) + i; fs.append((a, a + 1, a + n + 2, a + n + 1))
    me = bpy.data.meshes.new("FIRE_BANNER"); me.from_pydata(vs, [], fs); o = bpy.data.objects.new("FIRE_BANNER", me); c.objects.link(o)
    ma = bpy.data.materials.new("FIRE_BANNER"); ma.use_nodes = True; bs = next(x for x in ma.node_tree.nodes if x.type == 'BSDF_PRINCIPLED'); bs.inputs["Base Color"].default_value = (.02, .025, .05, 1); bs.inputs["Roughness"].default_value = .9; me.materials.append(ma)
    for f, h in ((1, False), (477, False), (478, True)): o.hide_render = h; o.keyframe_insert("hide_render", frame=f)
    pole = bpy.data.meshes.new("FIRE_POLE"); pole.from_pydata([(52 + .03 * dx, .4 + .03 * dy + .0 * z, z) for z in (0, 3.6) for dx, dy in ((-1, -1), (1, -1), (1, 1), (-1, 1))], [], [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7), (4, 5, 6, 7)]); p = bpy.data.objects.new("FIRE_POLE", pole); c.objects.link(p)
    s = fire._standin("BANNER", dict(kind="wood", at=(52.05, 0, .35), h=1.1, w=.7)); fire.lamp("BANNER", (52.2, 0, 1.0), 260, (300, 640), .15)
