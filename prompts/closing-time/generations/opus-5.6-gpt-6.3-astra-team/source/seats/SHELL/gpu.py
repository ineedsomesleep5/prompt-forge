pf=bpy.context.preferences.addons["cycles"].preferences; pf.compute_device_type="OPTIX"; pf.get_devices()
for d in pf.devices: d.use=d.type=="OPTIX"
bpy.context.scene.render.engine="CYCLES"; bpy.context.scene.cycles.device="GPU"; bpy.context.scene.cycles.use_denoising=True
