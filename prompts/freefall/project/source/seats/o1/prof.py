import sys, time
from pathlib import Path
import bpy, numpy as np
H = Path(__file__).resolve().parent; sys.path[:0] = [str(H), str(H.parents[1] / "common")]
sys.argv = sys.argv[:1] + ["--"]
import master, freefall_common as fc
sc = bpy.context.scene
for o in list(bpy.data.objects): bpy.data.objects.remove(o, do_unlink=True)
fc.setup_render(sc, 6, (480, 270), True); master.assemble(sc); sc.render.filepath = str(H / "_prof.exr")
def T(label, n=3):
    a = []
    for k in range(n): sc.frame_set(250 + k); t = time.time(); bpy.ops.render.render(write_still=True); a.append(time.time() - t)
    print(f"[prof] {label}: " + " ".join(f"{x:.2f}" for x in a), flush=True)
def S(label):
    a = []
    for k in range(3): t = time.time(); sc.frame_set(260 + k); a.append(time.time() - t)
    print(f"[prof] frame_set {label}: " + " ".join(f"{x:.2f}" for x in a), flush=True)
S("all"); hs = list(bpy.app.handlers.frame_change_pre); print("[prof] handlers", len(hs), len(bpy.app.handlers.frame_change_post))
for h in hs: t = time.time(); h(sc); print("[prof] handler", h.__module__, h.__qualname__, round(time.time() - t, 3))
T("all"); sc.render.use_motion_blur = False; T("no blur"); sc.render.use_motion_blur = True
sc.cycles.use_denoising = False; T("no denoise"); sc.cycles.use_denoising = True
sc.render.use_persistent_data = False; T("not persistent"); sc.render.use_persistent_data = True
bpy.app.handlers.frame_change_pre.clear(); T("blur, no handlers"); S("no handlers")
c = bpy.data.collections["CHANDELIER"]; c.hide_render = c.hide_viewport = True; T("no chandelier"); 
c = bpy.data.collections["HOUSE"]; c.hide_render = c.hide_viewport = True; T("no house either")
