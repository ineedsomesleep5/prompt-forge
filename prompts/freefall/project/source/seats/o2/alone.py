"""is a frame alone the same as the frame in a run, and which way does the blur point? blender -b --factory-startup -P alone.py"""
import sys, numpy as np
from pathlib import Path
H = Path(__file__).resolve().parent; __file__ = str(H / "clay.py"); sys.argv = sys.argv[:1] + ["--", "alone", "w=640"]
exec(compile((H / "clay.py").read_text().split("for f in fs:")[0], "clay_head", "exec"))
ob = build._obs["rows"]; sb = build._obs["shards"]
def grab():
    g = bpy.context.evaluated_depsgraph_get(); out = []
    for o in (ob, sb): m = o.data; a = np.empty(len(m.vertices) * 3, np.float32); m.vertices.foreach_get("co", a); q = np.empty(len(m.vertices) * 4, np.float32); m.attributes["rot"].data.foreach_get("value", q); z = np.empty(len(m.vertices), np.float32); m.attributes["size"].data.foreach_get("value", z); out += [a, q, z]
    return out
def shot(f, tag):
    s.frame_set(f); g = grab(); e = H / "look" / ("alone_%d_%s.exr" % (f, tag)); s.render.filepath = str(e); bpy.ops.render.render(write_still=True); fc.save_look_png(e, e.with_suffix(".png")); im = bpy.data.images.load(str(e)); p = np.empty(len(im.pixels), np.float32); im.pixels.foreach_get(p); bpy.data.images.remove(im); e.unlink(); return g, p
for f in (241, 480, 630):
    A = shot(f, "alone")
    for k in (f - 2, f - 1): s.frame_set(k); s.frame_set(k, subframe=.25)
    B = shot(f, "run"); print("SAME", f, "table", all(np.array_equal(x, y) for x, y in zip(A[0], B[0])), "picture max difference", float(np.abs(A[1] - B[1]).max()), flush=True)
    s.render.use_motion_blur = False
    for sg, tg in ((-.25, "a"), (.25, "b")):
        fi = f if sg > 0 else f - 1; s.frame_set(fi, subframe=sg % 1); e = H / "look" / ("alone_%d_%s.exr" % (f, tg)); s.render.filepath = str(e); bpy.ops.render.render(write_still=True); fc.save_look_png(e, e.with_suffix(".png")); e.unlink()
    s.render.use_motion_blur = True
