"""test: distance mist in the alpha channel of the EXR (one file, no extra pass file). exec'd by var.py with mist=1"""
import bpy
sc = bpy.context.scene; vl = sc.view_layers[0]; vl.use_pass_mist = True; m = sc.world.mist_settings; m.start, m.depth, m.falloff = 3.0, 60.0, "LINEAR"
g = bpy.data.node_groups.new("LIGHT_mist", "CompositorNodeTree"); g.interface.new_socket("Image", in_out="OUTPUT", socket_type="NodeSocketColor")
rl = g.nodes.new("CompositorNodeRLayers"); rl.scene = sc; sa = g.nodes.new("CompositorNodeSetAlpha"); out = g.nodes.new("NodeGroupOutput")
try: sa.mode = "REPLACE_ALPHA"
except Exception:
    i = sa.inputs.get("Type") or sa.inputs.get("Mode"); i.default_value = "Replace Alpha"
g.links.new(rl.outputs["Image"], sa.inputs["Image"]); g.links.new(rl.outputs["Mist"], sa.inputs["Alpha"]); g.links.new(sa.outputs[0], out.inputs[0])
sc.compositing_node_group = g; sc.render.use_compositing = True; sc.render.image_settings.color_mode = "RGBA"; print("MIST ready", [s.name for s in rl.outputs][:8], flush=True)
