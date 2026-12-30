"""several mirror pictures in one go on frame 1:  -- out=h3 scale=.7 spp=40 crop=.25,.2,1,1 v=image:rm_a:gain,...   (rm_a.json from refl_map.py)"""
import sys, os; sys.path.insert(0, 'core')
from common import *
import film
a = dict(x.split("=", 1) for x in args()); f = int(a.get("f", 1)); S = film.build([f], None, {}, a.get("only", "ARROW,B1").split(",") + ["LOOK"], []); s = S.scene; film.settings(S, int(a.get("spp", 40)), float(a.get("scale", .7)))
x0, y0, x1, y1 = map(float, a.get("crop", ".25,.2,1,1").split(",")); r = s.render; r.use_border = r.use_crop_to_border = True; r.border_min_x, r.border_max_x, r.border_min_y, r.border_max_y = x0, x1, 1 - y1, 1 - y0; s.frame_set(f); film.gpu_slot(); film.fmt(s, "exr"); N = bpy.data.materials["ARROW_A_STEEL"].node_tree.nodes; E, O = [], []
for i, v in enumerate(a["v"].split(",")):
    im, js, g = v.split(":"); J = json.load(open(P("stills/ARROW", js + ".json"))); N["MIR_IMG"].image = bpy.data.images.load(P("publish/tex/ARROW", im + ".exr"), check_existing=True);
    for n, x in (("MIR_U0", J["u0"]), ("MIR_V0", J["v0"]), ("MIR_ZU", J["zu"]), ("MIR_ZV", J["zv"]), ("MIR_UP", J["vup"]), ("MIR_UPU", J["uup"])): N[n].inputs[1].default_value = x
    N["MIR_GAIN"].inputs['Strength'].default_value = float(g); e = P("stills/ARROW", f"{a.get('out', 'h3')}_{i}.exr"); r.filepath = e; bpy.ops.render.render(write_still=True); E.append(e); O.append(e[:-4] + ".png")
import subprocess
subprocess.run([film.PY, P("post", "grade.py"), "--shot", "FILM", "--frames", ",".join([str(f)] * len(E)), "--in", *E, "--out", *O]); print("TRY done")
