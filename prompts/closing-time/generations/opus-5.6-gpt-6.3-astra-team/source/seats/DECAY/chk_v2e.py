import bpy
out = []
for n in ("DECAY_F_only_ESC", "DECAY_strips_old", "DECAY_props_ESC", "DECAY_palms_ESC", "DECAY_palms_ESC_oldfronds", "DECAY_finds_FOOD", "DECAY_litter_FOOD", "SHELL_wall_tiles"):
    o = bpy.data.objects.get(n)
    if o is None or o.name not in bpy.context.scene.objects: print("CHK", n, "NOT IN FILE"); continue
    k = []
    if o.animation_data and o.animation_data.action:
        for f in o.animation_data.action.layers[0].strips[0].channelbags[0].fcurves:
            if f.data_path == "hide_render": k = [(p.co[0], p.co[1], p.interpolation) for p in f.keyframe_points]
    print("CHK", n, len(o.data.vertices), "hide keys", k, "mats", sorted(m.name for m in o.data.materials if m and any(q in m.name for q in ("foil", "strip", "chain", "palm_floor")))[:8])
s = bpy.context.scene
for f in (577, 629, 630, 700):
    if s.frame_start <= f <= s.frame_end: s.frame_set(f); print("CHK hidden at", f, {n[6:]: bpy.data.objects[n].hide_render for n in ("DECAY_F_only_ESC", "DECAY_strips_old", "DECAY_palms_ESC_oldfronds") if n in bpy.data.objects})
print("CHK libraries", len(bpy.data.libraries), "images not packed", [i.name for i in bpy.data.images if i.source == "FILE" and not i.packed_file and i.users][:5], "near water", [m.name for m in bpy.data.materials if m.node_tree and m.node_tree.nodes.get("DK_Near")], "missing links", sum(o.library is not None for o in bpy.data.objects))
