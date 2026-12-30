"""small native crop of f0457 out of the locked section D, after headless.py. Nothing saved but one PNG"""
import bpy, time
exec(compile(open(r"{{FOLDER}}/seats/SHOPS/headless.py",encoding="utf8").read(),"headless.py","exec"))
s=bpy.context.scene; s.frame_set(457); r=s.render; r.resolution_x,r.resolution_y,r.resolution_percentage=1920,1080,100; r.use_border=True; r.use_crop_to_border=True; r.border_min_x,r.border_max_x,r.border_min_y,r.border_max_y=.42,1.0,.18,.86
s.cycles.samples=64; r.use_file_extension=True; f=r.image_settings;
try: f.media_type="IMAGE"
except Exception: pass
f.file_format="PNG"; f.color_mode="RGB"; f.color_depth="8"; r.filepath=r"{{FOLDER}}/seats/SHOPS/test/hl_f0457.png"; t=time.time(); bpy.ops.render.render(write_still=True); print("SHOT %.1f s"%(time.time()-t),s.view_settings.view_transform,s.cycles.device)
