"""framing tests: the film scene at one frame seen by several cameras.  tools/q.py gpu -- --python work/ARCHER/frame1.py -- TAG [--spp 24] [--w 640] [--only B1,ARROW] [--f 1] [--json file] [--names A,B]"""
import sys; sys.path.insert(0, 'core'); from common import *
import film, json, os
a = args(); tag = a[0]; opt = lambda k, d: a[a.index(k) + 1] if k in a else d
spp = int(opt('--spp', 24)); w = int(opt('--w', 640)); only = [x for x in opt('--only', '').split(',') if x]; f = int(opt('--f', 1)); C = json.load(open(P(opt('--json', 'work/ARCHER/frame1.json')))); nm = opt('--names', '')
S = film.build([f], None, {}, only, [x for x in opt('--without', '').split(',') if x]); film.settings(S, spp, w / 1920, True, True, False); s = S.scene; s.frame_set(f); film.gpu_slot()
tip = Vector(S.path.tip(f)); out = []; r = s.render; r.image_settings.file_format = 'PNG'
for c in C:
    if nm and c["n"] not in nm.split(','): continue
    o = bpy.data.objects.new("F1_" + c["n"], bpy.data.cameras.new("F1_" + c["n"])); s.collection.objects.link(o); d = o.data; d.sensor_width = 36; d.clip_start = .004; d.clip_end = 4000; o.location = c["loc"]
    q = (Vector(c["target"]) - Vector(c["loc"])).to_track_quat('-Z', 'Y') @ Quaternion((0, 0, 1), math.radians(c.get("roll", 0))); o.rotation_mode = 'QUATERNION'; o.rotation_quaternion = q; d.lens = c["lens"]
    d.dof.use_dof = True; d.dof.aperture_fstop = c["fstop"]; fp = tip + Vector((-c.get("fb", .03), 0, 0)); d.dof.focus_distance = (fp - o.location).dot(q @ Vector((0, 0, -1))); s.camera = o
    p = P(f"stills/ARCHER/{tag}_{c['n']}.png"); r.filepath = p; bpy.ops.render.render(write_still=True); out.append(p); print("STILL", p, flush=True)
import subprocess; subprocess.run([P("venv/Scripts/python.exe"), P("work/ARCHER/sheet.py"), P(f"stills/ARCHER/{tag}.jpg"), "3" if len(out) > 4 else "2", *out])
