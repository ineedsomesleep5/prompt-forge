"""SHELL, 01:45. ONLY section E, patch at load, OPTIONAL (director decides). The dirt lane beside the escalator lies under DECAY's dust and cannot be seen at eye height.
This lays the same lane (same mask, same key SHELL_side: 0 at f0577, 1 from f0612) ON the dust. Seen from above (f0668, f0700) it fades to nothing, there the picture stays as approved.
    import sys; sys.path.insert(0, r"{{FOLDER}}/seats/SHELL"); import side_dust; side_dust.apply()
Touches one material: the terrazzo of SHELL_floor_ground. Safe to call twice. Way back: do not call it."""
import bpy
def apply(gain=1.25, dark=(.030, .026, .021)):
    o = bpy.data.objects.get("SHELL_floor_ground"); m = next((s.material for s in o.material_slots if s.material and s.material.node_tree and s.material.node_tree.nodes.get("SHELL_side")), None) if o else None
    if m is None: raise RuntimeError("SIDEDUST floor material not found")
    t = m.node_tree; N = t.nodes; L = t.links
    if N.get("SIDEDUST"): print("SIDEDUST already there"); return True
    sd = [l.to_node for l in N["SHELL_side"].outputs[0].links]
    k = [n for n in N if n.type == "MATH" and n.operation == "MINIMUM" and any(not i.is_linked and abs(i.default_value - .45) < 1e-4 for i in n.inputs[:2])]
    if len(sd) != 1 or len(k) != 1 or sd[0].type != "MATH": raise RuntimeError("SIDEDUST needs the floor of shell_side2, found %d %d" % (len(sd), len(k)))
    out = next(n for n in N if n.type == "OUTPUT_MATERIAL" and n.inputs[0].is_linked); src = out.inputs[0].links[0].from_socket
    def math_(op, a, b):
        n = N.new("ShaderNodeMath"); n.operation = op
        for i, v in enumerate((a, b)):
            if isinstance(v, (int, float)): n.inputs[i].default_value = v
            else: L.new(v, n.inputs[i])
        return n.outputs[0]
    geo = N.new("ShaderNodeNewGeometry"); dot = N.new("ShaderNodeVectorMath"); dot.operation = "DOT_PRODUCT"; L.new(geo.outputs["Incoming"], dot.inputs[0]); L.new(geo.outputs["True Normal"], dot.inputs[1])
    r = N.new("ShaderNodeMapRange"); r.interpolation_type = "SMOOTHSTEP"; L.new(math_("ABSOLUTE", dot.outputs["Value"], 0.0), r.inputs[0]); r.inputs[1].default_value = .22; r.inputs[2].default_value = .50; r.inputs[3].default_value = 1.0; r.inputs[4].default_value = 0.0
    f = math_("MULTIPLY", math_("MULTIPLY", sd[0].outputs[0], k[0].outputs[0]), math_("MULTIPLY", r.outputs[0], gain))
    d = N.new("ShaderNodeBsdfDiffuse"); d.inputs[0].default_value = (*dark, 1); x = N.new("ShaderNodeMixShader"); x.name = x.label = "SIDEDUST"; L.new(f, x.inputs[0]); L.new(src, x.inputs[1]); L.new(d.outputs[0], x.inputs[2]); L.new(x.outputs[0], out.inputs[0])
    print("SIDEDUST done:", m.name); return True
