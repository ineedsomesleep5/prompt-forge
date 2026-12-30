"""WORLD: clods.npz -> publish/CLODS.blend. Collections CL_<shape>_<stuff>: shape kick0-2, splash0-1, sheet0; stuff mud / slush / snow;  CL_lumps = 10 loose lumps 1 m wide.   Origin = the foot / impact on the ground, throws towards +X."""
import sys; sys.path.insert(0, "core"); from common import *
import numpy as np; from world import NT, new_mat
reset(); d = np.load(P("tmp", "WORLD", "clods.npz")); R = np.random.default_rng(8)
def stuff(name, mudf):
    m, n = new_mat("WORLD_clod_" + name); tc = n.node("ShaderNodeTexCoord").outputs["Object"]; at = n.node("ShaderNodeAttribute", attribute_name="rnd").outputs["Fac"]; a = n.noise(tc, 22., 4); b = n.noise(tc, 120., 3); f = n.noise(tc, 520., 2)
    k = n.map(n.math('ADD', n.math('ADD', n.math('MULTIPLY', a, .8), n.math('MULTIPLY', b, .4)), n.math('MULTIPLY', at, .45)), 1.25 - mudf * 1.0, .95 - mudf * 1.0) if 0 < mudf < 1 else mudf
    mud = n.mix(n.map(b, .3, .7), (.050, .036, .025), (.135, .105, .078)); sn = n.mix(n.map(a, .3, .7), (.78, .79, .80), (.60, .60, .59)); h = n.math('ADD', n.math('MULTIPLY', b, .004), n.math('MULTIPLY', f, .0018)); bp = n.node("ShaderNodeBump", {"Height": h, "Strength": .9, "Distance": 1.}).outputs[0]
    p = n.node("ShaderNodeBsdfPrincipled", {"Base Color": n.mix(k, sn, mud), "Roughness": n.fmix(k, .62, n.map(a, .35, .65, .22, .6)), "IOR": 1.33, "Normal": bp, "Subsurface Weight": n.math('MULTIPLY', n.math('SUBTRACT', 1., k), .6), "Subsurface Scale": .01}); p.inputs["Subsurface Radius"].default_value = (.9, 1., 1.25); n.node("ShaderNodeOutputMaterial", {"Surface": p.outputs[0]}); return m
MT = {"mud": stuff("mud", 1.), "slush": stuff("slush", .5), "snow": stuff("snow", 0.)}
import bmesh; bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=2, radius=.5); bv = np.array([v.co[:] for v in bm.verts]); bf = np.array([[v.index for v in f.verts] for f in bm.faces]); bm.free()
def mesh(name, V, F, rnd):
    me = bpy.data.meshes.new(name); me.vertices.add(len(V)); me.vertices.foreach_set("co", V.astype(np.float32).ravel()); me.loops.add(F.size); me.loops.foreach_set("vertex_index", F.astype(np.int32).ravel()); me.polygons.add(len(F)); me.polygons.foreach_set("loop_start", np.arange(0, F.size, 3, dtype=np.int32)); me.update(calc_edges=True); me.shade_smooth(); a = me.attributes.new("rnd", 'FLOAT', 'POINT'); a.data.foreach_set("value", rnd.astype(np.float32)); me.materials.append(MT["slush"]); return me
for nm in ("kick0", "kick1", "kick2", "splash0", "splash1", "sheet0"):
    v, f, c, s, dr = (d[nm + k] for k in ("_v", "_f", "_c", "_s", "_d")); V, F, Q = [v], [f], [np.full(len(v), .5)]; k = len(v)
    for p, r, e in zip(c, s, dr):
        q = bv * (1 + .55 * (R.random((len(bv), 1)) - .5)) * R.uniform(.6, 1., 3); al = q @ e; q = q + np.outer(al, e) * R.uniform(0, .9); V.append(q * 2 * r + p); F.append(bf + k); Q.append(np.full(len(q), R.random())); k += len(q)
    me = mesh("WORLD_" + nm, np.concatenate(V), np.concatenate(F), np.concatenate(Q))
    for st, m in MT.items(): cc = coll(f"CL_{nm}_{st}"); o = bpy.data.objects.new(f"WORLD_{nm}_{st}", me); cc.objects.link(o); o.material_slots[0].link = 'OBJECT'; o.material_slots[0].material = m
    print(nm, len(me.polygons))
cc = coll("CL_lumps")
for i in range(10): o = bpy.data.objects.new(f"WORLD_lump{i}", mesh(f"WORLD_lump{i}", d[f"lump{i}_v"], d[f"lump{i}_f"], np.full(len(d[f"lump{i}_v"]), R.random()))); cc.objects.link(o)
cb = coll("CL_bits")          # light lumps for the ground, 1 m wide: 0-4 mud, 5-9 slush, 10-11 snow
for i in range(12):
    q = bv * (1 + .9 * (R.random((len(bv), 1)) - .5)) * R.uniform(.40, 1., 3); cut = R.normal(size=(3, 3)); cut /= np.linalg.norm(cut, axis=1)[:, None]; q = q - sum(np.outer(np.maximum(q @ c - R.uniform(.14, .24), 0), c) for c in cut); me = mesh(f"WORLD_bit{i:02d}", q, bf, np.full(len(q), R.random())); me.materials.clear(); me.materials.append(MT["mud" if i < 5 else "slush" if i < 10 else "snow"]); cb.objects.link(bpy.data.objects.new(f"WORLD_bit{i:02d}", me))
publish("CLODS")
if "view" in args():
    setup_render(w=1500, h=900, spp=48); w = bpy.data.worlds.new("w"); bpy.context.scene.world = w; w.use_nodes = True; bg = next(x for x in w.node_tree.nodes if x.type == 'BACKGROUND'); bg.inputs[0].default_value = (.16, .19, .24, 1)
    for c in bpy.data.collections:
        for o in c.objects: o.hide_render = True
    for i, (nm, st) in enumerate((("kick0", "slush"), ("kick1", "mud"), ("kick2", "snow"), ("splash0", "slush"), ("splash1", "mud"), ("sheet0", "slush"))): o = bpy.data.objects[f"WORLD_{nm}_{st}"]; o.hide_render = False; o.location = ((i % 3) * 1.7, 0, -(i // 3) * 1.2)
    for i in range(10): o = bpy.data.objects[f"WORLD_lump{i}"]; o.hide_render = False; o.scale = (.22,) * 3; o.location = (i * .42 - .1, 0, 1.0)
    area("K", (6, 5, 3), (2, 0, 0), 3, 700, (1, .75, .5)); area("F", (-2, -5, 4), (2, 0, 0), 4, 160, (.6, .75, 1)); camera((2, -9, .3), (2, 0, .0), 55); render("stills/WORLD/clods.png")
