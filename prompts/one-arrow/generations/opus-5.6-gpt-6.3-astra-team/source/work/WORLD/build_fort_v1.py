"""WORLD: castle + village silhouettes -> publish/WORLD_FORT.blend (WORLD_FORT).  tools/q.py cpu -- --python work/WORLD/build_fort.py"""
import sys; sys.path.insert(0, "core"); from common import *
import random, numpy as np, fort, ground; from ground import ground_z
reset(); C = coll("WORLD_FORT"); R = random.Random(4); MATS = {}
def mat(n, col, r=.85):
    m = bpy.data.materials.new("WORLD_" + n); m.use_nodes = True; nt = m.node_tree; b = next(x for x in nt.nodes if x.type == 'BSDF_PRINCIPLED'); no = nt.nodes.new("ShaderNodeTexNoise"); no.inputs["Scale"].default_value = .9; no.inputs["Detail"].default_value = 5; rp = nt.nodes.new("ShaderNodeValToRGB"); rp.color_ramp.elements[0].position = .35; rp.color_ramp.elements[1].position = .68
    tc = nt.nodes.new("ShaderNodeNewGeometry"); nt.links.new(tc.outputs["Position"], no.inputs["Vector"]); rp.color_ramp.elements[0].color = (*[c * .35 for c in col], 1); rp.color_ramp.elements[1].color = (*col, 1); nt.links.new(no.outputs[0], rp.inputs[0]); nt.links.new(rp.outputs[0], b.inputs["Base Color"]); b.inputs["Roughness"].default_value = r; MATS[n] = m; return m
for n, c in (("char", (.030, .026, .024)), ("wood", (.075, .055, .042)), ("tile", (.055, .058, .064)), ("clay", (.36, .34, .31)), ("thatch", (.13, .105, .075)), ("roofsnow", (.62, .65, .70)), ("plaster", (.36, .34, .31))): mat(n, c)
from world import NT as WN
def sooty(m):            # one long white wall: tongues of soot licking up from below, burnt through in stretches of metres, never panel by panel
    n = WN(m.node_tree); m.node_tree.nodes.clear(); p = n.node("ShaderNodeNewGeometry").outputs["Position"]; a = n.noise(n.vmath("MULTIPLY", p, (.16, .16, .05)), 1., 3); b = n.noise(n.vmath("MULTIPLY", p, (1.5, 1.5, .28)), 1., 5, .62); c = n.noise(p, 5., 4); k = n.map(n.math("ADD", n.math("ADD", n.math("MULTIPLY", a, 1.5), n.math("MULTIPLY", b, .7)), n.math("MULTIPLY", c, .18)), .98, 1.34)
    col = n.mix(k, n.mix(n.map(c, .3, .7), (.36, .34, .31), (.24, .22, .20)), (.022, .019, .017)); n.node("ShaderNodeOutputMaterial", {"Surface": n.node("ShaderNodeBsdfPrincipled", {"Base Color": col, "Roughness": .9}).outputs[0]})
sooty(MATS["plaster"])
class B:
    def __init__(s): s.v = []; s.f = []; s.m = []; s.ml = list(MATS)
    def quad(s, p, m): k = len(s.v); s.v += [tuple(q) for q in p]; s.f.append(tuple(range(k, k + len(p)))); s.m.append(s.ml.index(m))
    def beam(s, a, b, t, m, u=None):
        a, b = Vector(a), Vector(b); d = (b - a).normalized(); x = d.cross(Vector((0, 0, 1)) if abs(d.z) < .95 else Vector((1, 0, 0))).normalized(); y = d.cross(x); t2 = (u or t) / 2; t /= 2; k = len(s.v); s.v += [tuple(p + x * i * t + y * j * t2) for p in (a, b) for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        for q in ((0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7), (0, 3, 2, 1), (4, 5, 6, 7)): s.f.append(tuple(k + i for i in q)); s.m.append(s.ml.index(m))
    def box(s, x0, y0, z0, x1, y1, z1, m):
        k = len(s.v); s.v += [(x, y, z) for z in (z0, z1) for x, y in ((x0, y0), (x1, y0), (x1, y1), (x0, y1))]
        for q in ((0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)): s.f.append(tuple(k + i for i in q)); s.m.append(s.ml.index(m))
    def roof(s, w, d, z, h, over, ruin, tile="tile", hip=.55, seed=0):
        """curved roof: w along y, d along x. Burnt parts are missing panels, rafters stay"""
        r = random.Random(seed); ny, nz = max(8, int(w / .55)), 7; Y = (w / 2 + over); X = d / 2 + over; ridge = Y * (1 - hip * d / w * .9)
        def pt(side, u, t):   # u -1..1 along y, t 0 eave .. 1 ridge
            sag = t ** 1.55 * .75 + t * .25; lift = .11 * h * abs(u) ** 5 * (1 - t); yy = u * (Y + (ridge - Y) * min(1, t * 1.15)); return Vector((side * X * (1 - t), yy, z + h * sag + lift))
        for side in (-1, 1):
            holes = [(r.uniform(-.9, .9), r.uniform(.1, .95), r.uniform(.16, .42) * ruin ** .5) for _ in range(int(1 + 7 * ruin))]
            for i in range(ny):
                u0, u1 = -1 + 2 * i / ny, -1 + 2 * (i + 1) / ny
                for j in range(nz):
                    t0, t1 = j / nz, (j + 1) / nz; um, tm = (u0 + u1) / 2, (t0 + t1) / 2
                    if any(((um - a) / 1.) ** 2 + ((tm - b) * .8) ** 2 < c * c for a, b, c in holes) or r.random() < .10 * ruin: continue
                    sn = r.random() > .25 + 1.5 * ruin and tile != "char"; q = [pt(side, u0, t0), pt(side, u1, t0), pt(side, u1, t1), pt(side, u0, t1)]; s.quad(q, tile); s.quad([p + Vector((0, 0, .09 + .10 * sn)) for p in q], "roofsnow" if sn else tile)
                if i % 2 == 0:
                    for j in range(nz): s.beam(pt(side, u0, j / nz) - Vector((0, 0, .10)), pt(side, u0, (j + 1) / nz) - Vector((0, 0, .10 + .2 * ruin * r.random())), .10, "char", .14)
            for j in range(0, nz + 1, 2): s.beam(pt(side, -1, j / nz) - Vector((0, 0, .2)), pt(side, 1, j / nz) - Vector((0, 0, .2)), .14, "char")
        for e in (-1, 1):           # gable ends
            top = pt(1, e, 1); a, b = pt(-1, e, .55), pt(1, e, .55)
            if r.random() > ruin: s.quad([a, b, top], "char")
        s.beam((0, -ridge, z + h + .15), (0, ridge, z + h + .1), .34, tile, .45); [s.beam((0, e * ridge, z + h + .1), (0, e * (ridge + .35), z + h + .75), .16, tile) for e in (-1, 1)]
    def walls(s, w, d, z0, z1, ruin, m, seed, win=True):
        r = random.Random(seed); X, Y = d / 2, w / 2
        for a, b, n in (((-X, -Y), (-X, Y), w), ((X, -Y), (X, Y), w), ((-X, -Y), (X, -Y), d), ((-X, Y), (X, Y), d)):
            k = max(3, int(n / .9))
            for i in range(k + 1): q = i / k; p = (a[0] + (b[0] - a[0]) * q, a[1] + (b[1] - a[1]) * q); s.beam((*p, z0), (*p, z1), .2, "char")
            for zz in (z0 + .1, (z0 + z1) / 2, z1 - .1): s.beam((*a, zz), (*b, zz), .18, "char")
            for i in range(k):
                for zz, z2 in ((z0, (z0 + z1) / 2), ((z0 + z1) / 2, z1)):
                    if r.random() < ruin * .8 or (win and zz > z0 and r.random() < .3): continue
                    q0, q1 = i / k, (i + 1) / k; p = [(a[0] + (b[0] - a[0]) * q, a[1] + (b[1] - a[1]) * q) for q in (q0, q1)]; s.quad([(*p[0], zz), (*p[1], zz), (*p[1], z2), (*p[0], z2)], "char" if r.random() < .25 + ruin * .7 else m)
    def obj(s, name, x, y, rot, sink=.4):
        me = bpy.data.meshes.new("WORLD_" + name); me.from_pydata(s.v, [], s.f); [me.materials.append(MATS[k]) for k in s.ml]; me.polygons.foreach_set("material_index", s.m); me.update(); o = bpy.data.objects.new("WORLD_" + name, me); C.objects.link(o); o.location = (x, y, ground_z(x, y) - sink); o.rotation_euler.z = math.radians(rot); return o
for i, (nm, kind, x, y, rot, w, d, h, n, ruin) in enumerate(fort.FORT):
    b = B(); z = .4
    if kind in ("keep", "gate"):
        if kind == "keep":     # stone base
            q = [(-d / 2 - 1.3, -w / 2 - 1.3), (d / 2 + 1.3, -w / 2 - 1.3), (d / 2 + 1.3, w / 2 + 1.3), (-d / 2 - 1.3, w / 2 + 1.3)]; t = [(a * .86, c * .88) for a, c in q]; [b.quad([(*q[k], -2), (*q[(k + 1) % 4], -2), (*t[(k + 1) % 4], z), (*t[k], z)], "wood") for k in range(4)]
        for s in range(n):
            f = (.80 if kind == "keep" else .96) ** s; hh = h * (.82 ** s if kind == "keep" else 1); ru = min(1, ruin * (.6 + .5 * s)); b.walls(w * f, d * f, z, z + hh, ru * .8, "clay" if kind == "keep" else "wood", i * 9 + s); z += hh; last = s == n - 1
            if kind == "keep" or last: b.roof(w * f, d * f, z - .15, 2.4 * .75 ** (n - 1) + .9 if last else 1.25, 1.25 * f, ru, seed=i * 7 + s, hip=.6 if last else .15); z += 1.0
    elif kind == "house": b.walls(w, d, z, z + h, ruin * .7, "clay", i * 9); b.roof(w, d, z + h - .1, d * .42, 1.3, ruin, seed=i * 7)
    elif kind == "thatch": b.walls(w, d, z, z + h, ruin * .7, "wood", i * 9); b.roof(w, d, z + h - .5, d * .62 + .5, 1.0, ruin, "thatch", .45, i * 7)
    else:
        for a in (-1, 1):
            for c in (-1, 1): b.beam((a * d * .62, c * w * .62, -.5), (a * d * .42, c * w * .42, h + 1.6), .24, "char")
            for k in range(3): z0, z1 = h * k / 3, h * (k + 1) / 3; b.beam((a * d * .58, -w * .56, z0), (a * d * .5, w * .5, z1), .13, "char"); b.beam((-d * .56, a * w * .58, z0), (d * .5, a * w * .5, z1), .13, "char")
        b.box(-d * .6, -w * .6, h - .15, d * .6, w * .6, h, "wood"); b.walls(w * 1.05, d * 1.05, h, h + .95, ruin * .6, "wood", i, False); b.roof(w, d, h + 1.6, 1.3, .7, ruin, "wood", seed=i * 7)
    b.obj(nm, x, y, rot)
def line(P, fn):
    for a, c in zip(P, P[1:]):
        if a and c: fn(Vector((*a, 0)), Vector((*c, 0)))
bw = B()
def clay(a, c):
    n = int((c - a).length / .8)
    for i in range(n):
        p, q = a.lerp(c, i / n), a.lerp(c, (i + 1) / n); z = ground_z(p.x, p.y) - .4; z2 = ground_z(q.x, q.y) - .4; gap = lambda v: 2.7 - 2.3 * float(ground.ss(.20, .42, ground.fbm(np.array([v.y / 5.5]), np.array([v.x / 9.]), 88, 3))[0]) * (.7 + .3 * math.sin(v.y * 7.3)); h0, h1 = gap(p), gap(q); hh = 2.7 if min(h0, h1) > 2.6 else 0
        bw.quad([(p.x, p.y, z), (q.x, q.y, z2), (q.x, q.y, z2 + h1), (p.x, p.y, z + h0)], "plaster")
        if i % 3 == 0: bw.beam((p.x - .06, p.y, z), (p.x - .06, p.y, z + max(1.2, h0) + .25 * (h0 < 2.6)), .17, "char")
        if hh == 2.7: [bw.quad([(p.x + s * .55, p.y, z + hh - .1), (q.x + s * .55, q.y, z2 + hh - .1), (q.x, q.y, z2 + hh + .4), (p.x, p.y, z + hh + .4)], "roofsnow" if s < 0 and R.random() < .6 else "tile") for s in (-1, 1)]
line(fort.WALL, clay); o = bw.obj("WALL", 0, 0, 0); o.location = (0, 0, 0); bp = B()
def logs(a, c):
    n = int((c - a).length / .27)
    for i in range(n):
        if R.random() < .06: continue
        p = a.lerp(c, i / n); z = ground_z(p.x, p.y); hh = R.uniform(1.9, 2.5) * (.4 if R.random() < .06 else 1); le = Vector((R.gauss(0, .06), R.gauss(0, .05), 0)); t = R.uniform(.15, .21); bp.beam((p.x, p.y, z - .4), (p.x + le.x, p.y + le.y, z + hh), t, "char" if R.random() < .5 else "wood"); bp.beam((p.x + le.x, p.y + le.y, z + hh), (p.x + le.x, p.y + le.y, z + hh + .3), t * .5, "wood")
line(fort.PALISADE, logs); o = bp.obj("PALISADE", 0, 0, 0); o.location = (0, 0, 0)
print("fort faces", sum(len(o.data.polygons) for o in C.objects)); publish("WORLD_FORT")
if "view" not in args(): sys.exit()
setup_render(w=1280, h=540, spp=24); night = bpy.data.worlds.new("w"); bpy.context.scene.world = night; night.use_nodes = True; next(n for n in night.node_tree.nodes if n.type == 'BACKGROUND').inputs[0].default_value = (.5, .45, .42, 1)
camera((60, 0, 2), (150, 4, 14), 42); render("stills/WORLD/fort.png")
