"""which linear colour gives which picture colour: G/R ratio (columns) x strength (rows)"""
import bpy, sys; sys.path[:0] = [r"{{FOLDER}}\shared", r"{{FOLDER}}\worlds\pawn"]
import ramgate; ramgate.enter(heavy=False); import look; bpy.ops.wm.read_factory_settings(use_empty=True); s = bpy.context.scene; c = bpy.data.objects.new("c", bpy.data.cameras.new("c")); s.collection.objects.link(c); s.camera = c; c.data.type = "ORTHO"; c.data.ortho_scale = 10; c.location = (4.5, 3.5, 5); look.apply(s, "pawn"); look.gpu(s)
for i, g in enumerate((.08, .15, .22, .30, .38, .46, .55, .65, .78)):
    for j, k in enumerate((.25, .5, 1., 1.6, 2.5, 4., 7., 12.)):
        m = bpy.data.materials.new("s"); m.use_nodes = True; n = m.node_tree.nodes; n.clear(); e = n.new("ShaderNodeEmission"); o = n.new("ShaderNodeOutputMaterial"); e.inputs[0].default_value = (1, g, g*g*.45, 1); e.inputs[1].default_value = k; m.node_tree.links.new(e.outputs[0], o.inputs[0]); bpy.ops.mesh.primitive_plane_add(size=.96, location=(i+.5, j, 0)); bpy.context.object.data.materials.append(m)
r = s.render; r.resolution_x, r.resolution_y, r.resolution_percentage = 500, 460, 100; s.cycles.samples = 4; r.filepath = r"{{FOLDER}}\worlds\pawn\tests\swatch.png"; r.image_settings.file_format = "PNG"; bpy.ops.render.render(write_still=True); print("SWATCH ok")
