"""One example per decay function, 3 m apart. Frame n = example n."""
import sys, math, random
sys.path.insert(0, r"{{FOLDER}}/common")
import bpy, bmesh, ct, decay as dk
from mathutils import Vector
s = ct.reset(); C = ct.coll("T"); N = 0; cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam")); C.objects.link(cam); s.camera = cam
key = bpy.data.objects.new("key", bpy.data.lights.new("key", "AREA")); C.objects.link(key); key.data.size = .5; key.data.color = (1, .86, .68)
rim = bpy.data.objects.new("rim", bpy.data.lights.new("rim", "AREA")); C.objects.link(rim); rim.data.size = .8; rim.data.color = (.55, .72, 1)
def shot(p, t, lens=45, k=(-1.0, -.6, 1.3), kp=28, r=(1.1, 1.3, 1.0), rp=14):
    global N; N += 1; o = Vector((N * 6, 0, 0))
    cam.location = o + Vector(p); cam.rotation_euler = (Vector(t) - Vector(p)).to_track_quat("-Z", "Y").to_euler(); cam.data.lens = lens
    for q, l, e in ((key, k, kp), (rim, r, rp)):
        q.location = o + Vector(l); q.rotation_euler = (Vector(t) - Vector(l)).to_track_quat("-Z", "Y").to_euler(); q.data.energy = e; q.keyframe_insert("location", frame=N); q.keyframe_insert("rotation_euler", frame=N); q.data.keyframe_insert("energy", frame=N)
    for q, a in ((cam, "location"), (cam, "rotation_euler"), (cam.data, "lens")): q.keyframe_insert(a, frame=N)
    return o
def box(n, o, x, y, z, m, bev=.004):
    b = ct.box(n, (o.x + x[0], o.x + x[1]), (o.y + y[0], o.y + y[1]), (o.z + z[0], o.z + z[1]), C, m)
    md = b.modifiers.new("b", "BEVEL"); md.width = bev; md.segments = 3; return b
M = dk.new_mat
# 1 dust: cabinet, ball, cylinder
o = shot((-.9, -1.3, .95), (0, 0, .22), 50); m = M("e1", (.05, .20, .21), .25); b = box("b", o, (-.35, .35), (-.2, .2), (0, .3), m, .01)
bpy.ops.mesh.primitive_uv_sphere_add(radius=.12, segments=64, ring_count=32, location=o + Vector((-.15, 0, .42))); q = bpy.context.object; bpy.ops.object.shade_smooth(); q.data.materials.append(M("e1b", (.35, .03, .05), .15))
f1 = box("f", o, (-1.4, 1.4), (-1.4, 1.4), (-.05, 0), M("e1f", (.30, .24, .2), .3)); dk.dust([b, q], .7); dk.dust(f1, .55, drips=True)
# 2 dust with clean ring and sleeve smear, real thickness
o = shot((-.16, -.42, .30), (0, .02, 0), 50, k=(-.5, .7, .35), kp=22, r=(.8, .5, .5), rp=7); t = box("t", o, (-.45, .45), (-.3, .3), (-.03, 0), M("e2", (.45, .30, .22), .3))
cl = [dk.ring((o.x + .02, .03), .036, .006), dk.disc((o.x + .13, .07), .036), dk.smear((o.x - .16, -.10), (o.x + .02, -.05), .06)]
dk.dust(t, .3, clean=cl); dk.dust_shell(t, .0014, .0022, clean=cl, collection=C)
# 3 edge wear
o = shot((-.5, -.8, .55), (0, 0, .16), 55); b = box("b", o, (-.2, .2), (-.15, .15), (0, .32), M("e3", (.10, .32, .31), .45), .006); dk.edge_wear(b, .6, .012, under=(.20, .17, .14)); dk.dust(b, .35); f = box("f", o, (-1.4, 1.4), (-1.4, 1.4), (-.05, 0), M("e3f", (.2, .18, .16), .6)); dk.dust(f, .6)
# 4 sun fade: the same card before and after
o = shot((0, -1.3, .45), (0, 0, .4), 45)
for i in (0, 1):
    m = M(f"e4{i}", (.8, .1, .1), .4); g = dk.G(m.node_tree); x, y, z = g.sep(g.geo("Position")); u = (x - (o.x - .36 + i * .4)) / .32; ck = g.sst(.49, .51, g.m("PINGPONG", z * 7, .5) + u * .5)
    g.put(dk.principled(m)[0].inputs["Base Color"], g.mixc(g.mixc((.85, .06, .12), (.95, .62, .05), ck), g.mixc((.04, .10, .5), (.02, .35, .25), ck), g.sst(.5, .52, u)))
    b = box("p", o, (-.36 + i * .4, -.04 + i * .4), (0, .004), (.15, .7), m, .001)
    if i: dk.sun_fade(b, None, .85)
box("w", o, (-1.4, 1.4), (.01, .1), (-.4, 1.4), M("e4w", (.55, .42, .34), .8))
# 5 water runs
o = shot((-.5, -2.2, 1.1), (0, 0, 1.0), 40, kp=60); b = box("w", o, (-1.6, 1.6), (0, .1), (-.4, 2.4), M("e5", (.62, .45, .35), .7)); dk.water_run(b, 1.9, 1.7, .8, wet=.5)
# 6 rust
o = shot((-.5, -.8, .55), (0, 0, .2), 55); b = box("b", o, (-.2, .2), (-.1, .1), (0, .4), M("e6", (.45, .47, .46), .3, .8), .01); dk.rust(b, .5); f = box("f", o, (-1.4, 1.4), (-1.4, 1.4), (-.05, 0), M("e6f", (.2, .18, .16), .6)); dk.dust([b, f], .5)
# 7 peel with real plates
o = shot((-.35, -1.0, 1.0), (0, 0, 1.0), 45, k=(-1.1, -.35, 1.6), kp=26); b = box("w", o, (-1.6, 1.6), (0, .1), (-.4, 2.4), M("e7", (.62, .42, .34), .6)); dk.peel(b, .5); dk.peel_plates(o + Vector((-.7, 0, .5)), (1.4, 0, 0), (0, 0, 1.0), 90, (.015, .11), collection=C)
# 8 grime on dry floor
o = shot((-.8, -2.0, 1.2), (0, .4, 0), 32, k=(-.5, 2.2, 1.2), kp=60); f = box("f", o, (-2.4, 2.4), (-2.4, 3), (-.05, 0), M("e8", (.60, .52, .42), .15)); dk.grime_floor(f, .8, path_y=.2, path_width=1.6); dk.dust(f, .35)
# 9 foxed mirror
o = shot((-.5, -1.4, .65), (0, 0, .6), 45); b = box("m", o, (-.35, .35), (0, .01), (.05, 1.15), M("e9", (.9, .9, .9), .02, 1.0), .002); dk.glass_foxed(b, .7, .12); box("w", o, (-1.4, 1.4), (.02, .1), (-.4, 1.6), M("e4w", (.55, .42, .34), .8)); box("c", o, (-1.4, 1.4), (-2.6, -2.5), (0, 1.0), M("e9c", (.05, .3, .32), .5))
# 10 puddles without a map
o = shot((0, -2.2, .7), (0, .6, 0), 30, k=(-.9, 2.6, .9), kp=50, r=(1.2, 2.8, .7), rp=60); f = box("f", o, (-2.6, 2.6), (-2.4, 3), (-.05, 0), M("e10", (.55, .48, .40), .3)); dk.puddles(f, .56, .8, seed=2); box("w", o, (-2.6, 2.6), (3, 3.1), (0, 2), M("e10w", (.5, .3, .25), .7))
w = bpy.data.worlds.new("w"); s.world = w; w.node_tree.nodes["Background"].inputs[0].default_value = (.02, .025, .035, 1)
s.render.resolution_x, s.render.resolution_y = 960, 640; s.cycles.max_bounces = 5; s.view_settings.look = "AgX - Medium High Contrast"
bpy.ops.wm.save_as_mainfile(filepath=ct.ROOT + "/seats/DECAY/test/swatch.blend"); print("frames", N)
