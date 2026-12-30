"""SHELL, 00:38. DIRECTORY board: the print can be seen while the box is unlit (director, round 18).
Works on an opened section file. Touches ONE thing: the base colour of the material on SHELL_DIRECTORY (was the version already darkened for its back light, now the plain print).
Emission, lamp keys, geometry, all other objects: unchanged. Safe to call twice.
    import sys; sys.path.insert(0, r"{{FOLDER}}/seats/SHELL"); import dir_print; dir_print.apply()      # then save"""
import bpy
PNG = r"{{FOLDER}}/seats/SHELL/tex/directory.png"
def apply(name="SHELL_DIRECTORY", tint=(.72, .70, .64)):
    ob = bpy.data.objects.get(name)
    if ob is None: print("DIRPRINT no", name, "in this file, nothing done"); return False
    m = ob.material_slots[0].material; nt = m.node_tree
    if nt.nodes.get("DIRPRINT"): print("DIRPRINT already there"); return True
    others = [o.name for o in bpy.data.objects if o is not ob and o.type == "MESH" and any(s.material is m for s in o.material_slots)]
    if others: raise RuntimeError("DIRPRINT material is shared with %s" % others)
    old = next(n for n in nt.nodes if n.type == "TEX_IMAGE"); p = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    im = bpy.data.images.load(PNG, check_existing=True); im.colorspace_settings.name = "sRGB"
    if not im.packed_file: im.pack()
    t = nt.nodes.new("ShaderNodeTexImage"); t.name = t.label = "DIRPRINT"; t.image = im; t.interpolation = old.interpolation; t.extension = old.extension
    nt.links.new(old.inputs[0].links[0].from_socket, t.inputs[0])
    x = nt.nodes.new("ShaderNodeMix"); x.data_type = "RGBA"; x.blend_type = "MULTIPLY"; x.name = "DIRPRINT_dust"
    fac = next(s for s in x.inputs if s.identifier == "Factor_Float"); a = next(s for s in x.inputs if s.identifier == "A_Color"); b = next(s for s in x.inputs if s.identifier == "B_Color")
    fac.default_value = 1.0; b.default_value = (*tint, 1); nt.links.new(t.outputs[0], a); nt.links.new(next(s for s in x.outputs if s.identifier == "Result_Color"), p.inputs["Base Color"])
    print("DIRPRINT done:", m.name); return True
