"""is the picture before 1022 the same in two files?  same.py <a.blend> <b.blend> <frames>   then the lava in motion from b (every 2nd frame, 25 %)   (through the queue only)"""
import sys, os; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.join(HERE, "..", "..", "shared"), os.path.join(HERE, "..", "..", "shared", "pieces")]
import ramgate; ramgate.enter()
import bpy, look, numpy as np
a, b, fr = sys.argv[sys.argv.index("--")+1:][:3]; fr = [int(x) for x in fr.split(",")]; O = os.path.join(HERE, "tests", "same"); os.makedirs(O, exist_ok=True); R = {}
def px(p): im = bpy.data.images.load(p); q = np.array(im.pixels[:]); bpy.data.images.remove(im); return q
for t, f_ in (("a", a), ("b", b)):
    bpy.ops.wm.open_mainfile(filepath=f_); s = bpy.context.scene; look.gpu(s); look.apply(s, "bishop", 16, True); s.render.resolution_percentage = 40
    for f in fr:
        s.frame_set(f); p = os.path.join(O, "%s_%04d.png" % (t, f)); s.render.filepath = p; bpy.ops.render.render(write_still=True); R[t, f] = px(p)
for f in fr: d = np.abs(R["a", f]-R["b", f])*255; print("SAME %d max %.1f mean %.4f" % (f, d.max(), d.mean()), flush=True)
