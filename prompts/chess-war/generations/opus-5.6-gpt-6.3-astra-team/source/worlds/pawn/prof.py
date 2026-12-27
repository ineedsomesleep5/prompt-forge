"""what costs the time? renders one frame several times with parts switched off. args: frame,frame pct"""
import bpy, sys, time; sys.path[:0] = [r"{{FOLDER}}\shared"]
import ramgate; ramgate.enter(); import look
fr = [int(x) for x in sys.argv[sys.argv.index("--")+1].split(",")]; pct = int(sys.argv[sys.argv.index("--")+2])
bpy.ops.wm.open_mainfile(filepath=r"{{FOLDER}}\worlds\pawn\pawn_dev.blend"); s = bpy.context.scene; look.apply(s, "pawn"); look.gpu(s); s.render.resolution_percentage = pct; s.cycles.samples = 96; s.render.filepath = r"{{FOLDER}}\worlds\pawn\tests\prof.png"; s.render.image_settings.file_format = "PNG"
def go(f): s.frame_set(f); t = time.time(); bpy.ops.render.render(write_still=True); return time.time()-t
O = bpy.data.objects; sel = lambda *k: [o for o in O if any(o.name.startswith(x) for x in k) and not o.hide_render and o.type in ("MESH", "LIGHT")]
PARTS = dict(straw=sel("PN_straw", "PN_stub"), soil=sel("PN_soil", "PN_stones"), puffs=sel("PN_dust", "PN_smoke", "PN_fire", "PN_column", "PN_wisps", "PN_powder"), lamps=[o for o in O if o.type == "LIGHT" and o.name.startswith("PN_fire")], armies=sel("PN_army", "PN_front"), flings=sel("PN_flings", "PN_hero", "PN_line", "PN_crow"))
for f in fr:
    go(f); base = go(f); r = []
    for k, L in PARTS.items():
        for o in L: o.hide_render = True
        r.append("%s -%.1f" % (k, base-go(f)))
        for o in L: o.hide_render = False
    for m in bpy.data.materials:                                     # subsurface off
        if m.node_tree:
            for n in m.node_tree.nodes:
                if n.type == "BSDF_PRINCIPLED" and n.inputs["Subsurface Weight"].is_linked: m.node_tree.links.remove(n.inputs["Subsurface Weight"].links[0]); n.inputs["Subsurface Weight"].default_value = 0
    r.append("sss -%.1f" % (base-go(f))); print("PROF f%d base %.1f | " % (f, base)+" | ".join(r), flush=True)
