"""boot of every Blender script of world queen: low priority, paths, ramgate, quick test renders on the graphics card"""
import os, sys, ctypes, time, math
if sys.platform == "win32":
    k = ctypes.windll.kernel32; k.SetPriorityClass(k.GetCurrentProcess(), 0x4000)
HERE = os.path.dirname(os.path.abspath(__file__)); _W = os.path.dirname(HERE) if os.path.basename(HERE) == "pub" else HERE; ROOT = os.path.dirname(os.path.dirname(_W)); SH = os.path.join(ROOT, "shared"); sys.path[:0] = [HERE, SH, os.path.join(SH, "pieces")]
import bpy, ramgate
from mathutils import Vector, Matrix
T0 = time.time()
def log(*a): print("INFO %.1fs" % (time.time()-T0), *a, flush=True)
def quick(s, w, h, spp=24):
    import look; look.gpu(s); s.render.resolution_x, s.render.resolution_y, s.render.resolution_percentage = w, h, 100
    look.base(s, "queen"); look.quality(s, "queen"); look.sampling(s, "queen", spp, False); s.render.resolution_x, s.render.resolution_y = w, h
def wipe():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    if not bpy.context.scene: bpy.data.scenes.new("S")
def cam(s, loc, at, lens=50):
    c = bpy.data.cameras.new("c"); o = bpy.data.objects.new("c", c); s.collection.objects.link(o); o.location = loc; o.rotation_euler = (Vector(at)-Vector(loc)).to_track_quat("-Z", "Y").to_euler(); c.lens = lens; c.clip_end = 1e5; s.camera = o; return o
def area(s, loc, at, size, e, col=(1, 1, 1)):
    l = bpy.data.lights.new("a", "AREA"); l.energy = e; l.size = size; l.color = col; o = bpy.data.objects.new("a", l); s.collection.objects.link(o); o.location = loc; o.rotation_euler = (Vector(at)-Vector(loc)).to_track_quat("-Z", "Y").to_euler(); return o
def shoot(s, p):
    t = time.time(); s.render.filepath = os.path.join(HERE, "tests", p); bpy.ops.render.render(write_still=True); print("OUT %.1fs" % (time.time()-t), s.render.filepath, flush=True)
