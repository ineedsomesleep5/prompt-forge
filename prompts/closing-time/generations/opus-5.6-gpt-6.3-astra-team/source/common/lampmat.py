"""Finished emissive materials, all wired to power.py (lit, lit_rgb, cath). Owner: LIGHT. Use inside Blender:

    import lampmat
    ob.data.materials.append(lampmat.tube());            ct.tag_lamp(ob, "B3", "tube")        # bare fluorescent tube, long axis = LONGEST local axis of the mesh
    ob.data.materials.append(lampmat.diffuser());        ct.tag_lamp(ob, "B3", "tube")        # yellowed prismatic cover with dead insects, tubes glow behind it
    ob.data.materials.append(lampmat.neon("magenta"));   ct.tag_lamp(ob, "RECORD_SIGN_01", "neon"); ob["ct_rgb"] = lampmat.NEON["magenta"]
    ob.data.materials.append(lampmat.signbox(image=img)) ; ct.tag_lamp(ob, "MENU_03", "sign")  # backlit plastic, UV mapped picture
    lampmat.bulb(), lampmat.mercury(), lampmat.led((r,g,b))

Same arguments = same material (shared). One object per lamp, tube group or neon segment."""
import sys
sys.path.insert(0, r"{{FOLDER}}/common")
import bpy, ct

# linear sRGB of the gas or phosphor, luminance roughly 0.3 to 1. Strongly coloured on purpose, AgX softens them
NEON = {"red": (1.0, .045, .012), "orange": (1.0, .17, .012), "magenta": (1.0, .035, .36), "pink": (1.0, .16, .34), "rose": (1.0, .22, .26), "violet": (.42, .07, 1.0),
        "blue": (.05, .16, 1.0), "cyan": (.03, .62, 1.0), "turquoise": (.02, .85, .62), "green": (.05, 1.0, .16), "lime": (.38, 1.0, .05), "yellow": (1.0, .56, .05), "warmwhite": (1.0, .62, .32), "white": (.85, .95, 1.0)}

def _new(name):
    m = bpy.data.materials.get(name)
    if m: return m, None
    m = bpy.data.materials.new(name); m.node_tree.nodes.clear(); return m, m.node_tree
def _n(nt, kind, **kw):
    n = nt.nodes.new(kind)
    for k, v in kw.items(): setattr(n, k, v)
    return n
def _math(nt, op, a, b=None, clamp=False):
    n = _n(nt, "ShaderNodeMath", operation=op, use_clamp=clamp)
    for i, v in enumerate((a, b)):
        if v is None: continue
        if hasattr(v, "type") and hasattr(v, "links"): nt.links.new(v, n.inputs[i])
        else: n.inputs[i].default_value = v
    return n.outputs[0]
def _mixc(nt, fac, a, b, blend="MIX"):
    n = _n(nt, "ShaderNodeMix", data_type="RGBA", blend_type=blend); ins = [i for i in n.inputs if i.enabled]
    for s, v in zip(ins, (fac, a, b)):
        if hasattr(v, "links"): nt.links.new(v, s)
        else: s.default_value = v if s.type == "VALUE" else (*v, 1)
    return [o for o in n.outputs if o.enabled][0]
def _attr(nt, name): return _n(nt, "ShaderNodeAttribute", attribute_type="OBJECT", attribute_name=name)
def _ramp(nt, fac, pts):
    n = _n(nt, "ShaderNodeValToRGB"); e = n.color_ramp.elements
    while len(e) < len(pts): e.new(.5)
    for x, (p, c) in zip(e, pts): x.position = p; x.color = (*c, 1) if len(c) == 3 else c
    nt.links.new(fac, n.inputs[0]); return n.outputs[0]
def _out(nt, sh): o = _n(nt, "ShaderNodeOutputMaterial"); nt.links.new(sh, o.inputs[0])
def _pbsdf(nt, col, rough, emit_col, emit, spec=.5):
    b = _n(nt, "ShaderNodeBsdfPrincipled")
    for k, v in (("Base Color", col), ("Roughness", rough), ("Emission Color", emit_col), ("Emission Strength", emit), ("Specular IOR Level", spec)):
        s = b.inputs[k]
        if hasattr(v, "links"): nt.links.new(v, s)
        else: s.default_value = (*v, 1) if s.type == "RGBA" else v
    _out(nt, b.outputs[0]); return b
def _along(nt, axis):
    """0 at both ends .. 1 in the middle, from Generated coordinates"""
    tc = _n(nt, "ShaderNodeTexCoord"); sp = _n(nt, "ShaderNodeSeparateXYZ"); nt.links.new(tc.outputs["Generated"], sp.inputs[0]); u = sp.outputs["XYZ".index(axis)]
    return _math(nt, "MULTIPLY", _math(nt, "MINIMUM", u, _math(nt, "SUBTRACT", 1.0, u)), 2.0), u

def tube(strength=7.5, axis="X", age=.5):
    """bare T8/T12 tube: darkened ends, orange cathodes, phosphor a little uneven. axis = local long axis of the mesh"""
    m, nt = _new(f"LIGHT_tube_{axis}_{strength:g}_{age:g}")
    if nt is None: return m
    e, u = _along(nt, axis); lit = ct.lit_node(nt).outputs["Fac"]; rgb = _attr(nt, "lit_rgb").outputs["Color"]; cath = _attr(nt, "cath").outputs["Fac"]
    body = _ramp(nt, e, [(0, (0, 0, 0)), (.035, (.10, .10, .10)), (.10 + .10 * age, (.62, .62, .62)), (.42, (1, 1, 1))])
    ends = _ramp(nt, e, [(0, (0, 0, 0)), (.02, (1, 1, 1)), (.05, (.5, .5, .5)), (.12, (.05, .05, .05)), (.2, (0, 0, 0))])
    a = _math(nt, "MULTIPLY", _math(nt, "MULTIPLY", lit, body), strength); b = _math(nt, "MULTIPLY", _math(nt, "MULTIPLY", cath, ends), 2.2)
    ca = _n(nt, "ShaderNodeEmission"); nt.links.new(rgb, ca.inputs[0]); nt.links.new(a, ca.inputs[1])
    cb = _n(nt, "ShaderNodeEmission"); cb.inputs[0].default_value = (1, .22, .03, 1); nt.links.new(b, cb.inputs[1])
    gl = _n(nt, "ShaderNodeBsdfPrincipled"); gl.inputs["Base Color"].default_value = (.62, .61, .57, 1); gl.inputs["Roughness"].default_value = .22
    dk = _ramp(nt, e, [(0, (.10, .09, .08)), (.06, (.22, .19, .16)), (.16, (.62, .61, .57)), (1, (.66, .65, .61))]); nt.links.new(dk, gl.inputs["Base Color"])
    s1 = _n(nt, "ShaderNodeAddShader"); s2 = _n(nt, "ShaderNodeAddShader"); nt.links.new(ca.outputs[0], s1.inputs[0]); nt.links.new(cb.outputs[0], s1.inputs[1]); nt.links.new(s1.outputs[0], s2.inputs[0]); nt.links.new(gl.outputs[0], s2.inputs[1]); _out(nt, s2.outputs[0]); return m

def diffuser(strength=1.7, axis="X", yellow=.6, insects=True, lamps=2):
    """acrylic cover: the tubes show as soft bars behind it, yellowed, dust and dead insects lying inside. Long axis = local X, width = local Y"""
    m, nt = _new(f"LIGHT_diff_{axis}_{strength:g}_{yellow:g}_{int(insects)}_{lamps}")
    if nt is None: return m
    e, u = _along(nt, axis); other = "Y" if axis == "X" else "X"; tc = _n(nt, "ShaderNodeTexCoord"); sp = _n(nt, "ShaderNodeSeparateXYZ"); nt.links.new(tc.outputs["Generated"], sp.inputs[0]); w = sp.outputs["XYZ".index(other)]
    bars = _math(nt, "ABSOLUTE", _math(nt, "SINE", _math(nt, "MULTIPLY", w, 3.14159 * lamps))); bars = _math(nt, "ADD", _math(nt, "MULTIPLY", _math(nt, "POWER", bars, 2.2), .62), .38)
    lit = ct.lit_node(nt).outputs["Fac"]; rgb = _attr(nt, "lit_rgb").outputs["Color"]; cath = _attr(nt, "cath").outputs["Fac"]
    lng = _ramp(nt, e, [(0, (.10, .10, .10)), (.10, (.45, .45, .45)), (.30, (1, 1, 1))]); oi = _n(nt, "ShaderNodeObjectInfo")
    ob = _n(nt, "ShaderNodeVectorMath", operation="ADD"); nt.links.new(tc.outputs["Object"], ob.inputs[0]); cr = _n(nt, "ShaderNodeCombineXYZ")
    for i in (0, 1): nt.links.new(_math(nt, "MULTIPLY", oi.outputs["Random"], 37.0 + 19 * i), cr.inputs[i])
    nt.links.new(cr.outputs[0], ob.inputs[1]); no = _n(nt, "ShaderNodeTexNoise"); no.inputs["Scale"].default_value = 2.6; no.inputs["Detail"].default_value = 4; nt.links.new(ob.outputs[0], no.inputs[0])
    stain = _ramp(nt, no.outputs[0], [(.36, (1, .97, .88)), (.58, (.95, .82, .55)), (.72, (.62, .42, .20))]); tint = _mixc(nt, yellow, (1, 1, 1), stain); dirt = None
    if insects:
        vo = _n(nt, "ShaderNodeTexVoronoi"); vo.inputs["Scale"].default_value = 17; vo.inputs["Randomness"].default_value = 1; st = _n(nt, "ShaderNodeMapping"); st.inputs["Scale"].default_value = (1, 1.5, 1); nt.links.new(ob.outputs[0], st.inputs[0]); nt.links.new(st.outputs[0], vo.inputs[0])
        cs = _n(nt, "ShaderNodeSeparateColor"); nt.links.new(vo.outputs["Color"], cs.inputs[0]); size = _math(nt, "MULTIPLY", _math(nt, "POWER", cs.outputs[0], 5.0), .23)
        spot = _math(nt, "GREATER_THAN", vo.outputs["Distance"], size); dirt = _math(nt, "ADD", _math(nt, "MULTIPLY", spot, .82), .18)
        tint = _mixc(nt, 1.0, tint, dirt, "MULTIPLY")
    col = _mixc(nt, 1.0, rgb, tint, "MULTIPLY"); s = _math(nt, "MULTIPLY", _math(nt, "MULTIPLY", _math(nt, "MULTIPLY", lit, bars), lng), strength)
    ends = _ramp(nt, e, [(0, (.2, .2, .2)), (.06, (1, 1, 1)), (.17, (.10, .10, .10)), (.25, (0, 0, 0))]); og = _n(nt, "ShaderNodeEmission"); og.inputs[0].default_value = (1, .24, .035, 1); nt.links.new(_math(nt, "MULTIPLY", _math(nt, "MULTIPLY", cath, ends), .55), og.inputs[1])
    b = _n(nt, "ShaderNodeBsdfPrincipled"); b.inputs["Roughness"].default_value = .38; nt.links.new(_mixc(nt, 1.0, tint, (.62, .60, .54), "MULTIPLY"), b.inputs["Base Color"])
    em = _n(nt, "ShaderNodeEmission"); nt.links.new(col, em.inputs[0]); nt.links.new(s, em.inputs[1]); a1 = _n(nt, "ShaderNodeAddShader"); a2 = _n(nt, "ShaderNodeAddShader")
    nt.links.new(em.outputs[0], a1.inputs[0]); nt.links.new(og.outputs[0], a1.inputs[1]); nt.links.new(a1.outputs[0], a2.inputs[0]); nt.links.new(b.outputs[0], a2.inputs[1]); _out(nt, a2.outputs[0]); return m

def neon(color="magenta", strength=3.4):
    """glass tube: a paler hot core, deep saturated edge, dusty glass when off. color = a name in NEON or a linear rgb"""
    rgb = NEON[color] if isinstance(color, str) else tuple(color); m, nt = _new(f"LIGHT_neon_{color if isinstance(color, str) else '%.2f_%.2f_%.2f' % rgb}_{strength:g}")
    if nt is None: return m
    lit = ct.lit_node(nt).outputs["Fac"]; lw = _n(nt, "ShaderNodeLayerWeight"); lw.inputs[0].default_value = .5; f = lw.outputs["Facing"]; hot = tuple(c * .80 + .20 * max(rgb) for c in rgb)
    col = _mixc(nt, _ramp(nt, f, [(.05, (0, 0, 0)), (.55, (1, 1, 1))]), hot, rgb); pr = _ramp(nt, f, [(0, (1, 1, 1)), (.45, (.72, .72, .72)), (.9, (.30, .30, .30))])
    s = _math(nt, "MULTIPLY", _math(nt, "MULTIPLY", lit, pr), strength); _pbsdf(nt, tuple(.35 + .25 * c for c in rgb), .25, col, s); return m

def signbox(color=(1, 1, 1), image=None, strength=1.15, uneven=.35):
    """backlit plastic face. image: a bpy image (UV mapped) or None for one flat colour"""
    key = image.name if image else "%.2f_%.2f_%.2f" % tuple(color); m, nt = _new(f"LIGHT_sign_{key[:40]}_{strength:g}")
    if nt is None: return m
    lit = ct.lit_node(nt).outputs["Fac"]; rgb = _attr(nt, "lit_rgb").outputs["Color"]; tc = _n(nt, "ShaderNodeTexCoord")
    if image: ti = _n(nt, "ShaderNodeTexImage", image=image); nt.links.new(tc.outputs["UV"], ti.inputs[0]); face = ti.outputs[0]
    else: rg = _n(nt, "ShaderNodeRGB"); rg.outputs[0].default_value = (*color, 1); face = rg.outputs[0]
    no = _n(nt, "ShaderNodeTexNoise"); no.inputs["Scale"].default_value = 1.7; no.inputs["Detail"].default_value = 2; nt.links.new(tc.outputs["Object"], no.inputs[0]); ev = _math(nt, "ADD", _math(nt, "MULTIPLY", no.outputs[0], 2 * uneven), 1 - uneven)
    s = _math(nt, "MULTIPLY", _math(nt, "MULTIPLY", lit, ev), strength); _pbsdf(nt, _mixc(nt, 1.0, face, (.72, .70, .64), "MULTIPLY"), .42, _mixc(nt, 1.0, face, rgb, "MULTIPLY"), s); return m

def _simple(name, col, strength, base, rough, use_rgb):
    m, nt = _new(name)
    if nt is None: return m
    c = _attr(nt, "lit_rgb").outputs["Color"] if use_rgb else col; lit = ct.lit_node(nt).outputs["Fac"]; _pbsdf(nt, base, rough, c, _math(nt, "MULTIPLY", lit, strength)); return m
def bulb(strength=9.0): return _simple(f"LIGHT_bulb_{strength:g}", None, strength, (.55, .50, .42), .2, True)
def mercury(strength=6.0): return _simple(f"LIGHT_mercury_{strength:g}", None, strength, (.6, .62, .64), .25, True)
def led(color=(1, .05, .01), strength=3.0): return _simple("LIGHT_led_%.2f_%.2f_%.2f_%g" % (*color, strength), color, strength, tuple(.1 + .2 * c for c in color), .3, False)
