import bpy
s=bpy.context.scene; w=bpy.data.worlds.new("w"); s.world=w; w.use_nodes=True; b=w.node_tree.nodes["Background"]; b.inputs[0].default_value=(.35,.5,1,1); b.inputs[1].default_value=float(ARGS.get("sky","0.6"))
s.cycles.max_bounces=5; s.cycles.sample_clamp_indirect=4; s.view_settings.exposure=float(ARGS.get("exp","0.5")); s.cycles.use_light_tree=True
if ARGS.get("sheet"): pass
