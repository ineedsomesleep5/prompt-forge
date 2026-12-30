"""director's quick box model through the rough camera, to check sight lines. -> board/dir/"""
import sys; sys.path.insert(0, r"{{FOLDER}}/common")
import ct, bpy, math
s = ct.reset(); c = ct.coll("BOX")
def M(n, col, e=0, rough=.6):
    m = bpy.data.materials.new(n); m.use_nodes = True; b = m.node_tree.nodes["Principled BSDF"]; b.inputs["Base Color"].default_value = (*col, 1); b.inputs["Roughness"].default_value = rough
    if e: b.inputs["Emission Color"].default_value = (*col, 1); b.inputs["Emission Strength"].default_value = e
    return m
flo, wal, cei, sto, tub, blk, pud = M("f", (.45, .4, .33), rough=.35), M("w", (.55, .38, .28)), M("c", (.5, .5, .48)), M("s", (.1, .1, .12)), M("t", (1, .95, .85), 14), M("b", (.05, .2, .2)), M("p", (.01, .01, .01), rough=.02)
B = ct.box
B("floor", (-20.5, 41.5), (-13, 13), (-.1, 0), c, flo); B("anchor", (-20.7, -20.5), (-7, 7), (0, 9.4), c, wal)
for q in (1, -1):
    B("wing", (-20.5, -9.5), (6 * q, 6.3 * q), (0, 9.4), c, wal); B("gal", (6.0, 41.5), (3.6 * q, 7 * q), (4.2, 4.8), c, wal); B("up", (7.5, 41.5), (7 * q, 7.3 * q), (4.8, 9.4), c, wal); B("rail", (7.5, 41.5), (3.6 * q, 3.63 * q), (4.8, 5.85), c, blk)
    B("store", (7.5, 41.5), (6 * q, 6.3 * q), (2.9, 4.2), c, wal); B("lowback", (29.3, 41.5), (6 * q, 6.3 * q), (0, 4.2), c, wal); B("fw", (41.5, 65.5), (12 * q, 12.3 * q), (4.8, 10), c, wal); B("fo", (41.4, 41.6), (7 * q, 12 * q), (4.8, 12), c, wal)
    B("court", (-10.5, 7.5), (9 * q, 9.3 * q), (0, 9.4), c, wal); B("ring", (-10.5, 7.5), (6.4 * q, 9 * q), (4.2, 4.8), c, wal); B("ringr", (-10.5, 7.5), (6.4 * q, 6.43 * q), (4.8, 5.85), c, blk)
for k, (n, q, x0, x1) in ct.STORES.items():
    B(k, (x0, x1), (q * 12, q * 12.2), (0, 3), c, M(k, {"RECORD": (.9, .1, .6), "TV": (.1, .5, .9), "FASHION": (.9, .6, .4), "ARCADE": (.4, .1, .9)}.get(k, (.1, .1, .1)), 1.2)); B(k + "p", (x1, x1 + .4), (q * 6, q * 12), (0, 3), c, wal)
B("ceil", (7.5, 41.5), (-7, 7), (9.4, 9.6), c, cei); B("cw", (-20.5, -7.3), (-9, 9), (9.4, 9.6), c, cei); B("cc", (4.3, 7.5), (-9, 9), (9.4, 9.6), c, cei)
B("ffloor", (41.5, 65.5), (-12, 12), (4.2, 4.8), c, flo); B("land", (39.8, 41.5), (-3.6, 3.6), (4.2, 4.8), c, flo); B("fend", (65.5, 65.7), (-12, 12), (4.8, 13), c, wal)
for n, (x, on, off) in ct.BANKS.items():
    if n in ("COURT", "WEST", "F1", "F2", "F3"): continue
    B("bar" + n, (x - .1, x + .1), (-3.3, 3.3), (9.05, 9.15), c, tub)
    for q in (1, -1): B("sof" + n, (x - .6, x + .6), (4.7 * q, 5.0 * q), (4.17, 4.19), c, tub); B("upl" + n, (x - .6, x + .6), (5.2 * q, 5.5 * q), (9.36, 9.39), c, tub)
B("clock", (-.42, .42), (-.42, .42), (2.98, 3.85), c, blk); B("post", (-.1, .1), (-.1, .1), (0, 3), c, blk); bpy.ops.mesh.primitive_cylinder_add(radius=.375, depth=.02, location=(0, 0, 3.4), rotation=(0, math.pi / 2, 0)); d = bpy.context.object; d.scale = (1, 1, 43); d.data.materials.append(M("dial", (.8, .75, .6), .4))
bpy.ops.mesh.primitive_cylinder_add(radius=ct.FOUNTAIN_R, depth=.45, location=(*ct.FOUNTAIN, .22)); bpy.context.object.data.materials.append(cei)
bpy.ops.mesh.primitive_cylinder_add(radius=ct.TREE_PLANTER_R, depth=.6, location=(*ct.TREE, .3)); bpy.context.object.data.materials.append(cei); B("trunk", (1.85, 1.95), (-4.55, -4.45), (0, 5), c, blk)
for i, x, y, hx, hy in ct.PUDDLES:
    z = 4.803 if x > 41 else .003; bpy.ops.mesh.primitive_circle_add(vertices=48, radius=1, fill_type="NGON", location=(x, y, z)); o = bpy.context.object; o.scale = (hx, hy, 1); o.data.materials.append(pud)
me = bpy.data.meshes.new("esc"); W = 1.6; me.from_pydata([(29.5, -W, .02), (29.5, W, .02), (30.5, -W, .02), (30.5, W, .02), (38.81, -W, 4.8), (38.81, W, 4.8), (39.8, -W, 4.8), (39.8, W, 4.8)], [], [(0, 2, 3, 1), (2, 4, 5, 3), (4, 6, 7, 5)]); o = bpy.data.objects.new("esc", me); c.objects.link(o); me.materials.append(blk)
import random; random.seed(3)
for x in range(43, 65, 2):
    for y in range(-10, 11, 2):
        if x < 51 and -2.6 < y < 1.0 or math.hypot(x - 51.5, y + 1.2) < 1.8 or math.hypot(x - 45.6, y - 2.9) < 1.4: continue
        ox, oy = x + random.uniform(-.3, .3), y + random.uniform(-.3, .3); B("t", (ox - .4, ox + .4), (oy - .4, oy + .4), (5.5, 5.54), c, wal); B("ch", (ox - .3, ox - .27), (oy - .3, oy - .27), (5.54, 6.1), c, blk); B("ch", (ox + .27, ox + .3), (oy + .27, oy + .3), (5.54, 6.1), c, blk)
B("hero", (51.1, 51.9), (-1.6, -.8), (5.5, 5.54), c, wal); bpy.ops.mesh.primitive_cylinder_add(radius=.04, depth=.09, location=(51.5, -1.2, 5.585)); bpy.context.object.data.materials.append(M("cup", (.8, .8, .75)))
bpy.ops.mesh.primitive_uv_sphere_add(radius=.05, location=ct.PENDANT); bpy.context.object.data.materials.append(M("pen", (1, .5, .2), 60)); B("palm", (45.5, 45.7), (2.8, 3.0), (4.8, 8.2), c, M("palm", (.9, .1, .5), 3))
w = bpy.data.worlds.new("w"); s.world = w; w.use_nodes = True; w.node_tree.nodes["Background"].inputs[0].default_value = (.05, .08, .14, 1); w.node_tree.nodes["Background"].inputs[1].default_value = .5
ct.film_camera(s); s.cycles.samples = 24
pf = bpy.context.preferences.addons["cycles"].preferences; pf.compute_device_type = "OPTIX"; pf.get_devices()
for d in pf.devices: d.use = d.type == "OPTIX"
s.cycles.device = "GPU"; s.cycles.use_denoising = True; s.render.resolution_percentage = 33; s.render.use_persistent_data = True; s.view_settings.exposure = .5
import os; os.makedirs(ct.ROOT + "/board/dir", exist_ok=True)
for fr in (1, 97, 125, 150, 181, 205, 240, 277, 313, 350, 385, 420, 457, 500, 529, 577, 640, 700, 745, 793, 830, 865, 900, 940, 1000, 1060, 1110, 1160, 1200, 1250, 1345, 1440):
    s.frame_set(fr); s.render.filepath = f"{ct.ROOT}/board/dir/f{fr:04d}.png"; bpy.ops.render.render(write_still=True)
