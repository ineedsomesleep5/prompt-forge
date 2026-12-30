import bpy, sys; sys.path[:0] = [r"{{FOLDER}}/common", r"{{FOLDER}}/seats/SHELL"]
import ct; ct.reset(); import mats
m = mats.terrazzo("T_terrazzo"); t = m.node_tree; s = bpy.context.scene
for n in ("DK_Map", "DK_MapB", "DK_Swap", "DK_Wet"): x = t.nodes.get(n); print("NODE", n, bool(x), getattr(getattr(x, "image", None), "filepath", ""), [l.to_node.name for o in x.outputs for l in o.links][:6])
for f in (1, 313, 577, 629, 630, 793, 1440): s.frame_set(f); d = m.evaluated_get(bpy.context.evaluated_depsgraph_get()); print("FRAME", f, "swap", t.nodes["DK_Swap"].outputs[0].default_value)
print("Film linked", t.nodes["DK_Wet"].inputs["Film"].is_linked, "nodes", len(t.nodes)); f2 = mats.ceramic("T_foodtile"); print("food has swap", bool(f2.node_tree.nodes.get("DK_Swap")))
import decay as dk
for c in dk._fcurves(t): print("CURVE", c.data_path, [(k.co[0], k.co[1], k.interpolation) for k in c.keyframe_points], "eval", [c.evaluate(f) for f in (1, 313, 629, 630, 793)])
bpy.ops.mesh.primitive_plane_add(size=2); o = bpy.context.object; o.data.materials.append(m)
for f in (1, 313, 629, 630, 793, 1440):
    s.frame_set(f); dg = bpy.context.evaluated_depsgraph_get(); e = o.evaluated_get(dg).data.materials[0]; print("ON OBJECT", f, "original", t.nodes["DK_Swap"].outputs[0].default_value, "evaluated", e.node_tree.nodes["DK_Swap"].outputs[0].default_value)
