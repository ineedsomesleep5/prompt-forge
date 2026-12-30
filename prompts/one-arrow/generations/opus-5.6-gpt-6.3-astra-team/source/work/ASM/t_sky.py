"""SCENE.blend --python work/ASM/t_sky.py -- R05 483 : why is the sky light on the snow weaker? quarter size, one change at a time, numbers for ground tiles"""
import bpy, sys, os, json, time, numpy as np; ROOT = os.getcwd(); sys.path[:0] = [ROOT + "/render", ROOT + "/core"]; import finalset, farm
a = sys.argv[sys.argv.index("--") + 1:]; sec = a[0]; f = int(a[1]); s = bpy.context.scene; finalset.apply(s, {**farm.table(sec, {}), "samples": 48}); r = s.render; c = s.cycles; r.resolution_percentage = 25; r.use_simplify = True; r.simplify_subdivision_render = 4; c.texture_limit_render = "1024"; c.use_adaptive_sampling = False; c.use_denoising = False; r.use_persistent_data = True; s.frame_set(f); r.motion_blur_shutter = json.loads(s["shutter"]).get(str(f), .5)
def go(n): t = time.time(); r.filepath = ROOT + f"/work/ASM/seam/sky_{sec}_{n}.exr"; bpy.ops.render.render(write_still=True); print("SKY", sec, n, round(time.time() - t, 1), flush=True)
go("base"); c.transparent_max_bounces = 256; go("transp256"); c.transparent_max_bounces = 32; c.use_light_tree = False; go("notree"); c.use_light_tree = True
B = [o for o in s.objects if o.type == "LIGHT" and not o.hide_render]
for o in B: o.hide_render = True
go("skyonly")
