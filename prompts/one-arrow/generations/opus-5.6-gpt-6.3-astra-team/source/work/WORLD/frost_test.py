import sys; sys.path.insert(0, "core"); from common import *
import time, frost; a = args(); reset(); c = append_collection("publish/" + a[0] + ".blend", a[0]); objs = [o for o in c.all_objects if o.type == 'MESH']; print(len(objs), "objs", [m.type for o in objs[:40] for m in o.modifiers][:10], sum(len(o.data.polygons) for o in objs))
bpy.context.view_layer.update(); P0 = [o.matrix_world @ Vector(b) for o in objs for b in o.bound_box]; lo = Vector(map(min, *P0)); hi = Vector(map(max, *P0)); ctr = (lo + hi) / 2; t = time.time(); frost.apply(None, objs, snow=float(a[1]), frost=float(a[2]), mud=float(a[3])); print("frost", round(time.time() - t, 1), "s", lo, hi)
setup_render(w=1000, h=1000, spp=48); w = bpy.data.worlds.new("W"); bpy.context.scene.world = w; w.use_nodes = True; bg = next(n for n in w.node_tree.nodes if n.type == 'BACKGROUND'); bg.inputs[0].default_value = (.30, .38, .50, 1); bg.inputs[1].default_value = .9
area("K", ctr + Vector((3, 2, 1.2)), ctr, 2.5, 260, (1, .8, .62)); area("F", ctr + Vector((-3, -1, .3)), ctr, .5, 40, (1, .45, .15))
fy = float(a[4]) if len(a) > 4 else 1.
camera(ctr + Vector((-.6, -fy * 4.4, .7)), ctr, 50); render(f"stills/WORLD/frost_{a[0]}_full.png"); camera(Vector((ctr.x - .35, ctr.y - fy * 1.3, hi.z + .15)), Vector((ctr.x, ctr.y, hi.z - .30)), 50, name="C2"); render(f"stills/WORLD/frost_{a[0]}_top.png")
