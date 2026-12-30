"""Wet floor test hall: stand-in mall with coloured signs, tube bars and dark galleries. Saves seats/DECAY/test/floor.blend with two cameras' worth of frames:
frame 1 low (eye height 1.5), 2 hero wide (z 6.5), 3 very close and low, 4 straight look at a shore."""
import sys, math, random
sys.path.insert(0, r"{{FOLDER}}/common")
import bpy, ct, decay as dk
from mathutils import Vector
s = ct.reset(); C = ct.coll("T"); rnd = random.Random(4)
def emit(n, c, p):
    m = bpy.data.materials.new(n); t = m.node_tree or (setattr(m, "use_nodes", True) or m.node_tree); t.nodes.clear(); e = t.nodes.new("ShaderNodeEmission"); e.inputs[0].default_value = (*c, 1); e.inputs[1].default_value = p
    t.links.new(e.outputs[0], t.nodes.new("ShaderNodeOutputMaterial").inputs[0]); return m
# stand-in terrazzo
ter = dk.new_mat("T_terrazzo", (.62, .53, .42), .22); g = dk.G(ter.node_tree); P = g.geo("Position"); d, c = g.voro(P, 95); e = g.voro(P, 95, "DISTANCE_TO_EDGE"); r = g.sep(c)[0]
chip = g.mixc((.60, .52, .42), (.30, .24, .20), g.sst(.55, .56, r)); chip = g.mixc(chip, (.55, .30, .26), g.sst(.8, .81, r)); chip = g.mixc((.66, .58, .47), chip, g.sst(.06, .10, e))
x, y, z = g.sep(P); band = g.sst(5.15, 5.16, g.abs(y)); chip = g.mixc(chip, (.50, .24, .21), band * .75)
dia = g.abs(g.abs(g.m("PINGPONG", x - 9.5, 2.0))) + g.abs(y); chip = g.mixc(chip, (.05, .20, .20), g.sst(.82, .81, dia) * .85); g.put(dk.principled(ter)[0].inputs["Base Color"], chip)
for a in (x, y): pass
fl = ct.box("floor", (-21, 42), (-9.5, 9.5), (-.1, 0), C, ter)
gn = ter.node_tree.nodes.new("ShaderNodeGroup"); gn.node_tree = dk.floor_group(); pr = dk.principled(ter)[0]; ter.node_tree.links.new(pr.inputs["Base Color"].links[0].from_socket, gn.inputs["Color"]); ter.node_tree.links.new(gn.outputs[0], dk._out(ter).inputs[0])
wall = dk.new_mat("T_wall", (.55, .38, .29), .7); ceil = dk.new_mat("T_ceil", (.5, .46, .38), .9); dark = dk.new_mat("T_dark", (.03, .03, .035), .3)
for sgn in (-1, 1):
    ct.box("gal", (7.5, 41.5), (sgn * 3.6, sgn * 7), (4.2, 4.8), C, wall); ct.box("up", (7.5, 41.5), (sgn * 7, sgn * 7.1), (4.8, 9.4), C, dark); ct.box("back", (7.5, 41.5), (sgn * 9, sgn * 9.1), (0, 4.2), C, wall)
    for i, x0 in enumerate(range(8, 41, 7)):
        ct.box("pier", (x0 - .3, x0 + .3), (sgn * 6, sgn * 6.4), (0, 4.2), C, wall); ct.box("fascia", (x0, x0 + 7), (sgn * 6, sgn * 6.2), (3, 4.2), C, wall)
        col = [(1, .08, .45), (.05, .75, .9), (1, .55, .2), (.45, .15, 1), (.1, .9, .35)][(i * 2 + (sgn > 0)) % 5]
        ct.box("sign", (x0 + 1.5, x0 + 5.2), (sgn * 5.93, sgn * 5.97), (3.35, 3.5), C, emit("s", col, 22)); ct.box("blade", (x0 + .8, x0 + .83), (sgn * 4.7, sgn * 5.3), (2.4, 3.1), C, emit("b", col, 9))
        ct.box("shop", (x0 + 1, x0 + 6), (sgn * 8.7, sgn * 8.75), (1.2, 2.8), C, emit("w", [(1, .62, .3), (.35, .5, 1)][i % 2], 2.2))
ct.box("ceil", (7.5, 41.5), (-7, 7), (9.4, 9.5), C, ceil); ct.box("end", (-21, -20.5), (-9.5, 9.5), (0, 9.4), C, wall)
for x0 in (9.5, 13.5, 17.5, 21.5, 25.5):
    for k in range(4):
        if rnd.random() > .2: ct.box("bar", (x0 - .06, x0 + .06), (-3.3 + k * 1.7, -1.9 + k * 1.7), (9.05, 9.1), C, emit("t", (.85, 1, .86), 14 * rnd.uniform(.4, 1)))
w = bpy.data.worlds.new("w"); s.world = w; wn = w.node_tree or (setattr(w, "use_nodes", True) or w.node_tree); wn.nodes["Background"].inputs[0].default_value = (.01, .016, .03, 1)
moon = bpy.data.objects.new("moon", bpy.data.lights.new("moon", "SUN")); C.objects.link(moon); moon.rotation_euler = Vector(ct.MOON_DIR).to_track_quat("Z", "Y").to_euler(); moon.data.energy = .25; moon.data.color = (.6, .75, 1)
cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam")); C.objects.link(cam); s.camera = cam
for fr, p, t, l in ((1, (6.6, -.3, 1.55), (13, .4, 0.6), 26), (2, (38.5, 0, 6.5), (10, 0, 3.1), 25), (3, (13.2, -.7, 1.5), (15.6, 1.6, 0), 35), (4, (9.6, -1.2, .9), (10.4, -2.2, 0), 50)):
    cam.location = p; cam.rotation_euler = (Vector(t) - Vector(p)).to_track_quat("-Z", "Y").to_euler(); cam.data.lens = l
    for q, a in ((cam, "location"), (cam, "rotation_euler"), (cam.data, "lens")): q.keyframe_insert(a, frame=fr)
s.cycles.samples = 64; s.cycles.max_bounces = 6; s.cycles.use_light_tree = True; s.view_settings.look = "AgX - Medium High Contrast"; s.view_settings.exposure = .6
bpy.ops.wm.save_as_mainfile(filepath=ct.ROOT + "/seats/DECAY/test/floor.blend")
