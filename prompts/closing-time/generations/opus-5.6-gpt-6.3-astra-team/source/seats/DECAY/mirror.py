"""What would every floor point mirror? Floor as a perfect mirror through the film camera (linear EXR) plus a world position pass.
bl.py script DECAY seats/DECAY/test/stage.blend seats/DECAY/mirror.py -- frames..."""
import sys, os, time
sys.path.insert(0, r"{{FOLDER}}/common")
import bpy, numpy as np, ct
fr = [int(a) for a in sys.argv[sys.argv.index("--") + 1:]]
sc = bpy.context.scene; out = ct.ROOT + "/seats/DECAY/test/mirror"; os.makedirs(out, exist_ok=True)
pf = bpy.context.preferences.addons["cycles"].preferences; pf.compute_device_type = "OPTIX"; pf.refresh_devices()
for d in pf.devices: d.use = d.type == "OPTIX"
sc.cycles.device = "GPU"; sc.render.use_persistent_data = True; sc.render.use_motion_blur = False
def mat(n, build):
    m = bpy.data.materials.new(n); t = m.node_tree; t.nodes.clear(); o = t.nodes.new("ShaderNodeOutputMaterial"); t.links.new(build(t), o.inputs[0]); return m
def mir(t): g = t.nodes.new("ShaderNodeBsdfGlossy"); g.inputs["Roughness"].default_value = 0; g.inputs["Color"].default_value = (1, 1, 1, 1); return g.outputs[0]
def pos(t):
    g = t.nodes.new("ShaderNodeNewGeometry"); e = t.nodes.new("ShaderNodeEmission"); a = t.nodes.new("ShaderNodeVectorMath"); a.operation = "ADD"; a.inputs[1].default_value = (100, 100, 100); t.links.new(g.outputs["Position"], a.inputs[0]); t.links.new(a.outputs[0], e.inputs[0]); return e.outputs[0]
M, P = mat("MIR", mir), mat("POS", pos)
fl = [ob for ob in sc.objects if ob.name.startswith("SHELL_floor_ground")]; print("floor", [f.name for f in fl])
for f in fl:
    for i in range(len(f.data.materials)): f.data.materials[i] = M
sc.render.resolution_percentage = 50; im_ = sc.render.image_settings; im_.file_format = "OPEN_EXR"; im_.color_mode = "RGB"; vl = sc.view_layers[0]
for k in ("mir", "pos"):
    vl.material_override = P if k == "pos" else None; im_.color_depth = "32" if k == "pos" else "16"; sc.cycles.samples = 1 if k == "pos" else 32; sc.cycles.use_denoising = k == "mir"; sc.cycles.pixel_filter_type = "BOX" if k == "pos" else "BLACKMAN_HARRIS"; sc.cycles.max_bounces = 0 if k == "pos" else 8
    if k == "pos": sc.cycles.sample_clamp_direct = 0; sc.cycles.sample_clamp_indirect = 0; sc.cycles.filter_width = .01
    for f in fr: t = time.time(); sc.frame_set(f); sc.render.filepath = f"{out}/{k}{f:04d}.exr"; bpy.ops.render.render(write_still=True); print("MIRROR", k, f, round(time.time() - t, 1), flush=True)
