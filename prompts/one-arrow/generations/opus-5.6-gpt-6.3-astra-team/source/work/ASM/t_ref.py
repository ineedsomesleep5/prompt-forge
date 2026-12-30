"""locked.blend --python work/ASM/t_ref.py -- R11 841 x0 y0 x1 y1 spp   the same crop with many samples and no denoiser, to judge what the denoiser does"""
import bpy, sys, os, json; ROOT = os.getcwd(); sys.path[:0] = [ROOT + "/render", ROOT + "/core"]; import finalset, farm
a = sys.argv[sys.argv.index("--") + 1:]; sec, f = a[0], int(a[1]); x0, y0, x1, y1 = map(int, a[2:6]); s = bpy.context.scene; finalset.apply(s, farm.table(sec, {})); r = s.render; c = s.cycles
c.use_denoising = False; c.use_adaptive_sampling = False; c.samples = int(a[6]); r.use_border = True; r.use_crop_to_border = True; r.border_min_x, r.border_max_x, r.border_min_y, r.border_max_y = x0 / 1920, x1 / 1920, 1 - y1 / 1080, 1 - y0 / 1080
s.frame_set(f); r.motion_blur_shutter = json.loads(s["shutter"]).get(str(f), .5); r.filepath = ROOT + f"/work/ASM/cost/ref_{sec}_{f}.exr"; bpy.ops.render.render(write_still=True)
