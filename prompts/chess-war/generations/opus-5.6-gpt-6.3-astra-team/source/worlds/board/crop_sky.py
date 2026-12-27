import bpy, numpy as np, sys; sys.path.append(r"{{FOLDER}}\shared"); import ramgate; ramgate.enter(heavy=False)
i = bpy.data.images.load(r"{{FOLDER}}\downloads\board\kloppenheim_06_puresky_8k.exr"); w, h = i.size; a = np.empty(w*h*4, np.float32); i.pixels.foreach_get(a); a = a.reshape(h, w, 4)[h-2200:]   # rows run upwards
l = a[..., :3].max(-1); r, c = np.unravel_index(l.argmax(), l.shape); print("SIZE", w, h, "SUN u", c/w, "elevation", ((h-2200+r)/h-.5)*180, "max", l.max(), "median", np.median(l), "horizon", a[2200-2048-0+20, ::1024, :3].round(2).tolist())
o = bpy.data.images.new("t", w, 2200, float_buffer=True, alpha=False); a[..., :3] = np.minimum(a[..., :3], 30); o.pixels.foreach_set(a.ravel()); s = bpy.context.scene.render.image_settings; s.file_format = "OPEN_EXR"; s.color_mode = "RGB"; s.color_depth = "16"; s.exr_codec = "ZIP"
o.file_format = "OPEN_EXR"; o.filepath_raw = r"{{FOLDER}}\worlds\board\cache\sky_top.exr"; o.save()
