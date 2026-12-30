"""mirror version 4: six of ARMY's soldiers close to a low lens, black against our own flames.  -- bg=m3a out=mirror_v4 shift=5
soldiers rendered alone (transparent), laid over work/ARROW/<bg>.exr (72x36 deg, lat0 -7), written to publish/tex/ARROW/<out>.exr"""
import sys, os, math; sys.path.insert(0, 'core')
from common import *
import numpy as np, json
from mathutils import Vector, Matrix
a = dict(x.split("=", 1) for x in args()); K = int(a.get('up', 1)); W, H = 2600 * K, 1300 * K; LON, LAT, L0 = 72., 36., -7.; sh = float(a.get("shift", 5)); gain = float(a.get("rim", 1.))
reset(); s = bpy.context.scene; meta = json.load(open(P("core", "army_meta.json")))
with bpy.data.libraries.load(P("publish", "ARMY.blend"), link=False) as (src, dst): dst.collections = [c for c in src.collections if c in ("ARMY_SOL", "ARMY_SPEAR")]
C = {c.name: sorted(c.objects, key=lambda o: o.name) for c in dst.collections}; print("HERO", {k: (len(v), v[0].name, v[1].name) for k, v in C.items()})
# (soldier, lon right+, distance, turn, spear index or None)
CAST = [(8, -17.5, 16.5, 75, 3), (61, -12.4, 20.5, -90, 6), (31, -7.6, 16.0, 105, None), (16, -3.2, 16.5, 88, None), (29, 2.6, 16.0, 95, 4), (36, 8.2, 17., -95, None), (8, 13., 18., -70, 8)]
if "cast" in a: CAST = json.loads(a["cast"])
for k, (i, lon, d, turn, sp) in enumerate(CAST):
    th = math.radians(lon); M = Matrix.Translation((d * math.cos(th), -d * math.sin(th), 0)) @ Matrix.Rotation(math.radians(turn - lon), 4, 'Z'); o = C["ARMY_SOL"][i * meta["levels"]]; q = o.copy(); q.matrix_world = M; s.collection.objects.link(q); m = meta["soldiers"][i]; g = m.get("spear")
    if sp is not None and g:
        z = Vector(g["dir"]).normalized(); R = z.to_track_quat('Z', 'Y').to_matrix().to_4x4(); q = C["ARMY_SPEAR"][sp * meta["spear_levels"]].copy(); q.matrix_world = M @ Matrix.Translation(Vector(g["grip"]) - z * g["b"]) @ R; s.collection.objects.link(q)
def area(loc, at, sx, sy, w, col): l = bpy.data.lights.new("L", 'AREA'); l.shape = 'RECTANGLE'; l.size, l.size_y, l.energy, l.color = sx, sy, w * gain, col; o = bpy.data.objects.new("L", l); o.location = loc; o.rotation_euler = (Vector(at) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler(); s.collection.objects.link(o); o.visible_camera = False
area((16, 5, 5), (6, 1, 1), 12, 8, 2600, (1, .52, .20)); area((15, -7, 4), (6, -1, 1), 8, 6, 1500, (1, .48, .18)); area((-3, 0, 5), (6, 0, 1), 8, 8, 60, (.45, .62, 1.))
w = bpy.data.worlds.new("W"); s.world = w; w.use_nodes = True; next(n for n in w.node_tree.nodes if n.type == 'BACKGROUND').inputs[0].default_value = (.03, .035, .05, 1)
c = bpy.data.cameras.new("PANO"); o = bpy.data.objects.new("PANO", c); s.collection.objects.link(o); s.camera = o; c.type = 'PANO'; c.panorama_type = 'EQUIRECTANGULAR'; c.longitude_min, c.longitude_max, c.latitude_min, c.latitude_max = map(math.radians, (-LON / 2, LON / 2, L0, L0 + LAT)); o.location = (0, 0, .62); o.rotation_euler = (math.pi / 2, 0, -math.pi / 2)
r = s.render; r.engine = 'CYCLES'; s.cycles.samples = 48; s.cycles.use_denoising = True; r.film_transparent = True; r.resolution_x, r.resolution_y, r.resolution_percentage = W, H, 100; r.image_settings.file_format = 'OPEN_EXR'; r.image_settings.color_mode = 'RGBA'; r.image_settings.color_depth = '16'
try: import shot; shot.gpu()
except Exception as e:
    pr = bpy.context.preferences.addons['cycles'].preferences; pr.compute_device_type = 'OPTIX'; pr.get_devices(); [setattr(d, 'use', d.type == 'OPTIX') for d in pr.devices]
s.cycles.device = 'GPU'; r.filepath = P("work", "ARROW", "hero_fg.exr"); bpy.ops.render.render(write_still=True)
def px(p): i = bpy.data.images.load(p); (i.scale(W, H) if tuple(i.size) != (W, H) else None); x = np.empty(i.size[0] * i.size[1] * 4, 'f4'); i.pixels.foreach_get(x); return x.reshape(i.size[1], i.size[0], 4)
fg, bg = px(r.filepath), px(P("work", "ARROW", a.get("bg", "m3a") + ".exr")); k = int(sh / LAT * H); b = np.concatenate([bg[k:], bg[-k:][::-1]], 0); y = np.linspace(L0, L0 + LAT, H)[:, None, None]
b = b[..., :3] * np.interp(y, [-7, -2, 4, 8], [.35, .55, 1.05, 1.15]); vl = float(a.get("veil", .0))
if vl:      # smoke lit by the fires, low between the soldiers and the castle: they stand out as black shapes
    rg = np.random.default_rng(5); nz = np.zeros((H, W), 'f4')
    for f_, am in ((5, 1.), (11, .6), (24, .35), (52, .2)):
        g_ = rg.random((f_ + 2, 2 * f_ + 2)).astype('f4'); yy = np.linspace(0, f_, H); xx = np.linspace(0, 2 * f_, W); j, i_ = yy.astype(int), xx.astype(int); fy, fx = yy - j, xx - i_; fy = (fy * fy * (3 - 2 * fy))[:, None]; fx = (fx * fx * (3 - 2 * fx))[None]
        nz += am * ((g_[j][:, i_] * (1 - fx) + g_[j][:, i_ + 1] * fx) * (1 - fy) + (g_[j + 1][:, i_] * (1 - fx) + g_[j + 1][:, i_ + 1] * fx) * fy)
    nz = (nz / 2.15)[..., None]; v_ = vl * np.interp(y, [-4, -2, 1.5, 5, 10], [.35, .85, 1., .6, .0]) * np.clip((nz - .28) / .34, .25, 1.); hot = np.interp(nz, [.3, .7], [.7, 1.5]) * np.interp(y, [-3, 1, 6], [1.15, 1., .75]); b = b * (1 - v_) + v_ * hot * np.array([1.9, .74, .22], 'f4')
al = fg[..., 3:4]; out = np.ones((H, W, 4), 'f4'); out[..., :3] = b * (1 - al) + fg[..., :3] * float(a.get('dark', 1.))
os.makedirs(P("publish", "tex", "ARROW"), exist_ok=True); im = bpy.data.images.new("OUT", W, H, float_buffer=True, alpha=False); im.pixels.foreach_set(out.ravel()); im.update(); r.image_settings.color_mode = 'RGB'; r.film_transparent = False; f = P("publish", "tex", "ARROW", a.get("out", "mirror_v4") + ".exr"); im.save_render(f, scene=s)
r.image_settings.file_format = 'PNG'; r.image_settings.color_depth = '8'; im.save_render(P("stills", "ARROW", a.get("out", "mirror_v4") + ".png"), scene=s); print("HERO done", f)
