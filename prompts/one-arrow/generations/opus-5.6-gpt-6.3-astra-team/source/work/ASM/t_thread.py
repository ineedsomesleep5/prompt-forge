"""SCENE.blend --python work/ASM/t_thread.py -- R10 794,802 TAG   the ember as a thin hot thread, drawn along its own way during the shutter (rides with the camera while the shutter is open, so nothing smears it into a bar).
Only a crop round it is rendered, with the farm's settings -> work/ASM/ember/<sec>_<f>_<tag>.exr ; its lamp and everything else stay untouched; work/ASM/paste.py puts the crop into the finished frame"""
import bpy, sys, os, json, math, numpy as np; from mathutils import Matrix, Vector; from bpy_extras.object_utils import world_to_camera_view as W
ROOT = os.getcwd(); sys.path[:0] = [ROOT + "/render", ROOT + "/core"]; import finalset, farm, armour_kit as K
a = sys.argv[sys.argv.index("--") + 1:]; sec, fr, tag = a[0], [int(x) for x in a[1].split(",")], a[2]; s = bpy.context.scene; o = bpy.data.objects["CATCH_ember"]; cam = s.camera; SH = json.loads(s["shutter"]); R0, STR = .000125, 1.5
finalset.apply(s, farm.table(sec, {})); r = s.render; os.makedirs("work/ASM/ember", exist_ok=True); r.use_border = True; r.use_crop_to_border = True
D = {}
for f in fr:
    h = SH.get(str(f), .5) / 2; P = []
    for t in (f - h, f, f + h): s.frame_set(int(t // 1), subframe=t % 1); P.append((o.matrix_world.translation.copy(), cam.matrix_world.copy()))
    q = [m.inverted() @ p for p, m in P]; k = [v / -v.z for v in q]; d = (k[2] - k[0]) * -q[1].z; d.z = 0; D[f] = (q[1], d)       # place and way in camera space, the way seen on the film plane at its depth
me = o.data; n, m = 40, 14; X = np.linspace(-1, 1, n); prof = np.clip(1 - np.abs(X) ** 2.4, 0, 1) ** .75 * (1 + .28 * X) * (1 + .13 * np.sin(X * 6 + 1) + .08 * np.sin(X * 15)); A = np.linspace(0, 2 * math.pi, m, endpoint=False)
V = np.stack([np.repeat(X, m), np.outer(prof, np.cos(A)).ravel(), np.outer(prof, np.sin(A)).ravel()], 1); bend = .34 * np.sin(X * 1.9 + .6) + .16 * np.sin(X * 5.2); V[:, 1] += np.repeat(bend - bend.mean(), m)
F = [(i * m + j, i * m + (j + 1) % m, (i + 1) * m + (j + 1) % m, (i + 1) * m + j) for i in range(n - 1) for j in range(m)]; mat = me.materials[0]; me.clear_geometry(); me.from_pydata(V.tolist(), [], F); me.shade_smooth(); me.update()
k = K.NT(mat); T = k.n("ShaderNodeValue"); x = k.n("ShaderNodeSeparateXYZ"); k.set(x.inputs[0], k.n("ShaderNodeTexCoord").outputs["Object"]); lw = k.n("ShaderNodeLayerWeight"); lw.inputs[0].default_value = .5
ax = k.m("MULTIPLY", k.ss(x.outputs[0], -1., .15), k.ss(x.outputs[0], 1.02, .45)); core = k.m("MULTIPLY", k.ss(lw.outputs["Facing"], .95, .15, .25, 1.), ax); k.out(Base_Color=(.02, .015, .012), Roughness=.9, Emission_Color=k.mix(core, (1., .10, .012), (1., .43, .11)), Emission_Strength=k.m("MULTIPLY", T.outputs[0], k.f(core, .9, 21.)))
o.animation_data_clear(); o.parent = cam; o.matrix_parent_inverse = Matrix.Identity(4)
for f in fr:
    p, d = D[f]; L = d.length; u = d.normalized() if L > 1e-7 else Vector((1, 0, 0)); g = min(1, L / (2 * R0)); T.outputs[0].default_value = .8 + .2 * math.sin(f * .31) + .12 * math.sin(f * .83 + 1)
    w = R0 * (1.25 - .25 * g); o.matrix_local = Matrix.Translation(p) @ Matrix((( u.x, -u.y, 0, 0), (u.y, u.x, 0, 0), (0, 0, 1, 0), (0, 0, 0, 1))) @ Matrix.Diagonal((L * STR / 2 + w, w, w, 1))
    s.frame_set(f); r.motion_blur_shutter = SH.get(str(f), .5); c = W(s, cam, o.matrix_world.translation); print("AT", f, c.x * 1920, (1 - c.y) * 1080, c.z, "len", round(L * 1920 * cam.data.lens / 36 / c.z, 1), flush=True)
    b = max(c.x - 90 / 1920, 0), min(c.x + 90 / 1920, 1), max(c.y - 68 / 1080, 0), min(c.y + 68 / 1080, 1)
    if b[1] - b[0] < .02 or b[3] - b[2] < .02: print("OUT", f); continue
    r.border_min_x, r.border_max_x, r.border_min_y, r.border_max_y = b; r.filepath = f"{ROOT}/work/ASM/ember/{sec}_{f:04d}_{tag}.exr"; bpy.ops.render.render(write_still=True); print("CROP", sec, f, flush=True)
