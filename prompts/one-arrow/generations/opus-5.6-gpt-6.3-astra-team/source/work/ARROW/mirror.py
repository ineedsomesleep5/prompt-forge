"""panorama of our own battlefield for the blade: -- pos=27,-1.5,1.35 yaw=0 f=240 fov=120x46 lat0=-9 w=2400 out=m1 [only=WORLD,FIRE,ARMY,POSE]"""
import sys, os; sys.path.insert(0, 'core')
from common import *
import film
a = dict(x.split("=", 1) for x in args()); f = int(a.get("f", 240)); on = [x for x in a.get("only", "WORLD,ARMY,FIRE").split(",")]
S = film.build([f], None, {}, on + ["LOOK"], []); s = S.scene; film.settings(S, int(a.get("spp", 40)), 1, False, False)
import lod
try: s.frame_set(f); lod.join_instances(list(s.objects)); lod.fit(S, list(s.objects), 1.5)
except Exception as e: print("lod", e)
c = bpy.data.cameras.new("PANO"); o = bpy.data.objects.new("PANO", c); s.collection.objects.link(o); c.type = 'PANO'; c.panorama_type = 'EQUIRECTANGULAR'; lon, lat = map(float, a.get("fov", "120x46").split("x")); l0 = float(a.get("lat0", -9))
c.longitude_min, c.longitude_max = math.radians(-lon / 2), math.radians(lon / 2); c.latitude_min, c.latitude_max = math.radians(l0), math.radians(l0 + lat); c.clip_end = 4000; c.clip_start = .05
s.camera = o; r = s.render; w = int(a.get("w", 2400)); r.resolution_x, r.resolution_y, r.resolution_percentage = w, int(w * lat / lon), 100; s.frame_set(f); film.gpu_slot()
for k, q in enumerate(a.get("pos", "27,-1.5,1.35").split(";")):
    q = [float(x) for x in q.split(",")]; o.location = q[:3]; o.rotation_euler = (math.pi / 2, 0, math.radians(-90 + (q[3] if len(q) > 3 else 0))); nm = a.get("out", "m") + "abcdefg"[k]
    r.image_settings.file_format = 'OPEN_EXR'; r.image_settings.color_depth = '16'; r.filepath = P("work/ARROW", nm + ".exr"); bpy.ops.render.render(write_still=True); print("STILL", r.filepath)
    i = bpy.data.images.load(r.filepath); r.image_settings.file_format = 'PNG'; r.image_settings.color_depth = '8'; i.save_render(P("stills/ARROW", nm + ".png"), scene=s)
