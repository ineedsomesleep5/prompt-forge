"""AIR PASS: only the moon shafts in the damp air of the court, everything else black. Native size (director), cheap. Owner: LIGHT.
  python tools/bl.py render RENDER master/sec_F.blend frames=745-864 out=frames/air pct=100 samples=24 exr=PIZ pre=common/air_pre.py
grade.py adds frames/air/f####.exr (if the file is there) times look.json "air" gain. Never needs to be redone when the amount changes."""
import sys; sys.path.insert(0, r"{{FOLDER}}/common") if sys.platform == "win32" else None
import bpy
sc = bpy.context.scene; hz = bpy.data.objects.get("LIGHT_haze")
assert hz and bpy.data.objects.get("LIGHT_moon_air"), "LIGHT collection missing"
hz.hide_render = False
_w = bpy.data.objects.get("LIGHT_haze_west")
if _w:                                             # second box over the west wing: only from f700 (SHELL opens the rooflight there at that frame), everything before stays as approved
    for _f, _h in ((1, True), (700, False)): _w.hide_render = _h; _w.keyframe_insert("hide_render", frame=_f)
for o in list(sc.objects):
    if o.type == "LIGHT" and o.name != "LIGHT_moon_air": bpy.data.objects.remove(o); continue
    if o.name == "LIGHT_moon_air": o.hide_render = False; o.data.animation_data_clear(); o.data.energy = 16.0
    elif "lit" in o:
        o.animation_data and [o.animation_data.action.fcurve_ensure_for_datablock(o, p, index=0).keyframe_points.clear() for p in ('["lit"]', '["cath"]') if o.animation_data.action and p[2:-2] in o]
        o["lit"] = 0.0
        if "cath" in o: o["cath"] = 0.0
def _through(nt, seen=()):
    """can light pass this material? glass, cut-out leaves, webs, curtains"""
    for n in nt.nodes:
        if n.type in ("BSDF_TRANSPARENT", "BSDF_GLASS", "BSDF_REFRACTION", "BSDF_TRANSLUCENT", "HOLDOUT", "VOLUME_SCATTER", "PRINCIPLED_VOLUME", "VOLUME_ABSORPTION"): return True
        if n.type == "GROUP" and n.node_tree and n.node_tree.name not in seen and _through(n.node_tree, (*seen, n.node_tree.name)): return True
        if n.type == "BSDF_PRINCIPLED":
            a, t = n.inputs.get("Alpha"), n.inputs.get("Transmission Weight")
            if a and (a.is_linked or a.default_value < .999) or t and (t.is_linked or t.default_value > .001): return True
    return False
_blk = bpy.data.materials.new("AIR_black"); _t = _blk.node_tree; _t.nodes.clear(); _o = _t.nodes.new("ShaderNodeOutputMaterial"); _b = _t.nodes.new("ShaderNodeBsdfDiffuse"); _b.inputs[0].default_value = (0, 0, 0, 1); _t.links.new(_b.outputs[0], _o.inputs["Surface"])
_op = {m.name for m in bpy.data.materials if m.node_tree and m != _blk and not m.name.startswith("LIGHT_haze") and not _through(m.node_tree)}; _n = 0
for _d in [*bpy.data.meshes, *bpy.data.curves]:                         # solid things only have to be in the way: one plain black for all of them
    for _i, _m in enumerate(_d.materials):
        if _m and _m.name in _op: _d.materials[_i] = _blk; _n += 1
for _ob in sc.objects:
    for _sl in _ob.material_slots:
        if _sl.link == "OBJECT" and _sl.material and _sl.material.name in _op: _sl.material = _blk; _n += 1
print("AIR PASS: %d opaque materials replaced in %d slots, %d kept" % (len(_op), _n, len(bpy.data.materials) - len(_op)), flush=True)
for m in bpy.data.materials:                       # nothing glows in this pass
    nt = m.node_tree
    if not nt or m.name.startswith("LIGHT_haze"): continue
    for n in nt.nodes:
        s = n.inputs.get("Strength") if n.type == "EMISSION" else n.inputs.get("Emission Strength") if n.type == "BSDF_PRINCIPLED" else None
        if s is None: continue
        for l in list(s.links): nt.links.remove(l)
        s.default_value = 0
w = bpy.data.worlds.new("AIR_black"); w.node_tree.nodes.clear(); sc.world = w
c = sc.cycles; c.max_bounces = c.diffuse_bounces = c.glossy_bounces = c.transmission_bounces = c.volume_bounces = 0; c.transparent_max_bounces = 8; c.use_adaptive_sampling = False; c.sample_clamp_indirect = 0; c.sample_clamp_direct = 0
c.denoising_input_passes = "RGB"; c.denoising_prefilter = "FAST"; c.seed = 7; sc.view_layers[0].use_pass_combined = True; sc.view_layers[0].use_pass_mist = False; sc.render.use_compositing = False
print("AIR PASS ready", flush=True)
