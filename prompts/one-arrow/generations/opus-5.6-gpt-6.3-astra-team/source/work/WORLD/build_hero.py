"""WORLD: hero.npz -> publish/CLODS_HERO.blend: collections CLH_snow (9), CLH_slush (7), CLH_mud (7), CLH_crust (6), CLH_drop (4), CLH_crumbs / CLH_crumbm (6 light ones each).  Unit size: longest half axis 1, instance with scale = half length in metres.
tools/q.py cpu -- --python work/WORLD/build_hero.py      gpu ... -- view"""
import sys; sys.path.insert(0, "core"); from common import *
import numpy as np; from world import NT, new_mat
reset(); d = np.load(P("tmp", "WORLD", "hero.npz")); R = np.random.default_rng(5)
def stuff(name, wet, mudf, unit=1., own=False):
    """wet 0-1, mudf 0-1: share of soil.  a = (cavity, fine cavity) from the field"""
    m, n = new_mat("WORLD_hero_" + name); tc = n.vmath("SCALE", n.node("ShaderNodeTexCoord").outputs["Object"], scale=unit); at = n.node("ShaderNodeAttribute", attribute_name="cav").outputs["Fac"]; af = n.node("ShaderNodeAttribute", attribute_name="fine").outputs["Fac"]; rnd = n.node("ShaderNodeObjectInfo").outputs["Random"]; q = n.vmath('ADD', tc, n.vmath('SCALE', (17., 9., 5.), scale=rnd))
    a = n.noise(q, 2.1, 4); b = n.noise(q, 9., 4, .6); c = n.noise(q, 38., 3, .6); cav = n.map(at, .30, .74); low = n.map(af, .42, .72)
    dirtk = n.math('ADD', n.math('MULTIPLY', a, 1.7), n.math('ADD', n.math('MULTIPLY', b, .55), n.math('MULTIPLY', cav, .30))); lo = 1.62 - mudf * 1.05; k = n.math('MULTIPLY', n.map(dirtk, lo, lo + .20 + .5 * wet), 1. - .35 * wet) if mudf < 1 else 1.
    if own: k = n.map(n.math('ADD', n.node("ShaderNodeAttribute", attribute_name="dirt").outputs["Fac"], n.math('MULTIPLY', n.math('SUBTRACT', b, .5), .9)), .36, .95, 0., .82)
    speck = n.math('MULTIPLY', n.map(n.noise(q, 17., 6, .75, dist=1.2), .60, .72), n.map(a, .40, .62)); k = n.math('MAXIMUM', k, n.math('MULTIPLY', speck, .85)) if mudf < 1 else k
    soil = n.mix(n.map(b, .3, .7), (.050, .046, .041), (.140, .128, .114)); soil = n.mix(n.map(c, .62, .72), soil, (.21, .195, .175)); fresh = n.mix(cav, (.86, .87, .88), (.70, .735, .77)); melt = n.mix(n.map(b, .3, .7), (.50, .485, .46), (.27, .245, .215)); sn = n.mix(n.math('MULTIPLY', wet, n.math('ADD', .45, n.math('MULTIPLY', low, .55))), fresh, melt); col = n.mix(k, sn, soil)
    v = n.node("ShaderNodeTexVoronoi", {"Vector": q, "Scale": 30.}); vs = n.vmath('SUBTRACT', v.outputs["Color"], (.5, .5, .5)); nor = n.node("ShaderNodeNewGeometry").outputs["Normal"]
    h = n.math('ADD', n.math('MULTIPLY', c, .055), n.math('MULTIPLY', n.noise(q, 95., 3, .65), .030)); bp = n.node("ShaderNodeBump", {"Height": h, "Strength": .8 - .35 * wet, "Distance": .8}).outputs[0]; facet = n.vmath('NORMALIZE', n.vmath('ADD', bp, n.vmath('SCALE', vs, scale=.75 * (1 - .45 * wet))))
    ro = n.fmix(k, .52 - .30 * wet, n.map(b, .35, .65, .16, .60)); p = n.node("ShaderNodeBsdfPrincipled", {"Base Color": col, "Roughness": ro, "IOR": 1.32, "Normal": facet if mudf < 1 else bp}); out = p.outputs[0]
    if mudf < 1:
        p.subsurface_method = 'RANDOM_WALK'; n.set(p.inputs["Subsurface Weight"], n.math('MULTIPLY', n.math('SUBTRACT', 1., k), .60)); p.inputs["Subsurface Radius"].default_value = (.85, 1., 1.2); p.inputs["Subsurface Scale"].default_value = .0035
        # grains: every facet a little mirror; the light behind shines through thin edges
        r = n.sep(v.outputs["Color"]); on = n.math('MULTIPLY', n.math('GREATER_THAN', r[0], .86), n.math('SUBTRACT', 1., k)); gn = n.vmath('NORMALIZE', n.vmath('ADD', nor, n.vmath('SCALE', vs, scale=2.2))); gl = n.node("ShaderNodeBsdfAnisotropic", {"Color": (.92, .95, 1.), "Roughness": .12, "Normal": gn}); out = n.node("ShaderNodeMixShader", {0: n.math('MULTIPLY', on, .45), 1: out, 2: gl.outputs[0]}).outputs[0]
        tl = n.node("ShaderNodeBsdfTranslucent", {"Color": n.mix(k, (.86, .89, .93), (.045, .042, .038)), "Normal": bp}); out = n.node("ShaderNodeMixShader", {0: n.math('MULTIPLY', n.math('SUBTRACT', 1., cav), .42), 1: out, 2: tl.outputs[0]}).outputs[0]
    n.node("ShaderNodeOutputMaterial", {"Surface": out}); return m
MT = {"snow": stuff("snow", .12, .16), "slush": stuff("slush", .85, .46), "mud": stuff("mud", .40, .66), "crust": stuff("crust", .05, .05), "erupt": stuff("erupt", .42, .3, 28., True)}
def water():
    m, n = new_mat("WORLD_hero_drop"); p = n.node("ShaderNodeBsdfPrincipled", {"Base Color": (.62, .56, .49), "Roughness": .04, "IOR": 1.33, "Transmission Weight": .9}); n.node("ShaderNodeOutputMaterial", {"Surface": p.outputs[0]}); return m
def mesh(name, V, F, A, mat):
    me = bpy.data.meshes.new(name); me.vertices.add(len(V)); me.vertices.foreach_set("co", V.astype(np.float32).ravel()); me.loops.add(F.size); me.loops.foreach_set("vertex_index", F.astype(np.int32).ravel()); me.polygons.add(len(F)); me.polygons.foreach_set("loop_start", np.arange(0, F.size, 3, dtype=np.int32)); me.update(calc_edges=True); me.shade_smooth()
    for k, nm in enumerate(("cav", "fine", "dirt")[:A.shape[1]]): a = me.attributes.new(nm, 'FLOAT', 'POINT'); a.data.foreach_set("value", A[:, k].astype(np.float32))
    me.materials.append(mat); return me
N = {}
for k in d.files:
    if k.endswith("_v"):
        nm = k[:-2]; kd = nm.rstrip("0123456789"); o = bpy.data.objects.new("WORLD_H" + nm, mesh("WORLD_H" + nm, d[k], d[nm + "_f"], d[nm + "_a"], MT[kd])); coll("CLH_" + kd).objects.link(o); N[kd] = N.get(kd, 0) + 1
import bmesh
def ico(sub): bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=sub, radius=1.); v = np.array([v.co[:] for v in bm.verts]); f = np.array([[v.index for v in f.verts] for f in bm.faces]); bm.free(); return v, f
for kd, m in (("crumbs", "snow"), ("crumbm", "mud")):
    v, f = ico(1)
    for i in range(6): q = v * (1 + .85 * (R.random((len(v), 1)) - .5)) * R.uniform(.55, 1., 3); cut = R.normal(size=3); cut /= np.linalg.norm(cut); q = q - np.outer(np.maximum(q @ cut - .35, 0), cut); q /= np.abs(q).max(); r = np.linalg.norm(q, axis=1); coll("CLH_" + kd).objects.link(bpy.data.objects.new(f"WORLD_H{kd}{i}", mesh(f"WORLD_H{kd}{i}", q, f, np.stack([1 - r, 1 - r], 1), MT[m])))
v, f = ico(3); w = water()
for i in range(4): q = v.copy(); t = (q[:, 0] + 1) / 2; q[:, 1:] *= (.30 + .16 * i * .5) * (.35 + .9 * t ** .8)[:, None] ; q[:, 1] += .12 * np.sin(q[:, 0] * 2.2 + i); q /= np.abs(q).max(); coll("CLH_drop").objects.link(bpy.data.objects.new(f"WORLD_Hdrop{i}", mesh(f"WORLD_Hdrop{i}", q, f, np.zeros((len(q), 2)), w)))
e = np.load(P("tmp", "WORLD", "erupt.npz"))
for k in e.files:
    if k.endswith("_v"):
        nm = k[:-2]; V, F, A = [e[k]], [e[nm + "_f"]], [e[nm + "_a"]]; c = e[nm + "_c"]; nv = len(V[0])
        for big in (False, True):          # crumbs: ragged little solids, stretched a little along their flight
            q = c[(c[:, 3] > .0075) == big]; v0, f0 = ico(2 if big else 1); n = len(q); J = 1 + 1.15 * (R.random((n, len(v0), 1)) - .5); X = v0[None] * J * R.uniform(.5, 1.1, (n, 1, 3)); al = np.einsum('nvk,nk->nv', X, q[:, 4:7]); X = X + al[..., None] * q[:, None, 4:7] * R.uniform(0, .8, (n, 1, 1)); X = X * q[:, 3][:, None, None] + q[:, None, :3]; V.append(X.reshape(-1, 3)); F.append((f0[None] + nv + np.arange(n)[:, None, None] * len(v0)).reshape(-1, 3)); nv += n * len(v0); r0 = (J[..., 0] - 1) * -.6 + .4; A.append(np.stack([r0, r0, np.repeat(q[:, 7:8], len(v0), 1)], 2).reshape(-1, 3))
        coll("CLE_" + nm).objects.link(bpy.data.objects.new("WORLD_E" + nm, mesh("WORLD_E" + nm, np.concatenate(V), np.concatenate(F), np.concatenate(A), MT["erupt"]))); print("ERUPT", nm, sum(len(q) for q in F), len(c))
publish("CLODS_HERO"); print(N)
if "view" in args():
    setup_render(w=1500, h=900, spp=64); w = bpy.data.worlds.new("w"); bpy.context.scene.world = w; w.use_nodes = True; bg = next(x for x in w.node_tree.nodes if x.type == 'BACKGROUND'); bg.inputs[0].default_value = (.035, .045, .06, 1); r = np.random.default_rng(3); y = 0
    for c in list(bpy.data.collections):
        for o in list(c.objects): o.hide_render = True
    for j, (kd, k) in enumerate((("snow", 9), ("slush", 7), ("mud", 7), ("crust", 6))):
        for i in range(k): s = bpy.data.objects[f"WORLD_H{kd}{i}"]; o = bpy.data.objects.new("v", s.data); bpy.context.scene.collection.objects.link(o); e = 1.25 * [.042, .030, .024, .036, .020, .028, .018, .024, .015][i]; o.scale = (e,) * 3; o.rotation_euler = r.uniform(0, 6, 3); o.location = (-.27 + i * .078 + (.02 if j % 2 else 0), r.uniform(-.02, .02), .135 - j * .09)
    if "erupt" in args():
        for o in list(bpy.context.scene.collection.objects): o.hide_render = True
        for nm, x in (("big0", .2), ("foot0", -1.5), ("tall0", 1.5)): o = bpy.data.objects["WORLD_E" + nm]; o.hide_render = False; o.location = (x, 0, 0)
        area("K", (2.6, 2.6, 1.6), (0, 0, .5), 1.4, 420, (1, .47, .17)); area("K2", (-3.0, 2.2, 1.), (0, 0, .4), 1.2, 260, (1, .47, .17)); area("F", (-1, -3, 4.5), (0, 0, .5), 4, 130, (.6, .76, 1)); camera((0.1, -3.1, .75), (0.1, 0, .52), 26, 11, 3.); render("stills/WORLD/erupt.png"); sys.exit()
    area("K", (.9, 1.5, .4), (0, 0, 0), .3, 26, (1, .47, .17)); area("K2", (-1.4, .7, .1), (0, 0, 0), .3, 10, (1, .47, .17)); area("F", (-.6, -.9, 1.9), (0, 0, 0), 1.6, 26, (.6, .76, 1)); camera((0.02, -.62, .02), (0.02, 0, 0), 32, 11, .6); render("stills/WORLD/hero.png")
