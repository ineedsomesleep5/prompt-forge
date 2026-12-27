"""numbers of the night sky line (1543-1712), shared by pano_d.py (renders its pictures) and bk_dusk.py (shows them)"""
import math
A, OLD, B = 1543, 1551, 1712                                                     # first frame, last frame in which the old clouds are still behind the new ones, last frame
C0 = (2.4, -66., 34.5)                                                           # lens place of the day picture (pano.py)
# lens place = frame; picture: left, right, lowest, highest in degrees (0 = +y, clockwise); clouds "old" = where the skins of the entry stand, "new" = where the day clouds stand; towers that stay away; light of the day as well
KEYS = [dict(f=1549, box=(-42, 44, -28, 32), set="old", drop=(), day=False), dict(f=1591, box=(-34, 66, -30, 30), set="new", drop=(4,), day=False), dict(f=1655, box=(-12, 118, -26, 32), set="new", drop=(4,), day=False),
        dict(f=1686, box=(-6, 118, -34, 30), set="new", drop=(4,), day=False), dict(f=1692, box=(-16, 90, -38, 27), set="new", drop=(), day=False), dict(f=1696, box=(-24, 88, -40, 24), set="new", drop=(), day=False), dict(f=1701, box=(-34, 88, -40, 22), set="new", drop=(), day=True)]
CUTS = [(1556, 1564), (1604, 1610), (1675, 1681), (1688, 1690), (1694, 1694), (1698, 1699)]                  # one picture hands over to the next: first and last frame of the change
END = (1706, 1712); MORPH = (1699, 1706)                                         # the last one hands over to the day picture; before that its relief slides onto the shape of the day picture
RES = 27.; NEAR = 135.                                                           # pixels per degree; nearer than this the old ground under the soft puffs stays
DIR = r"{{FOLDER}}\worlds\board\cache"
def size(i, k=1.): l, r, lo, hi = KEYS[i]["box"]; return int(round((r-l)*RES*k/2))*2, int(round((hi-lo)*RES*k/2))*2
def pose():
    import bk_nightc; return bk_nightc.pose()
def small(name):
    """the picture from its small half-float file (exr_half.py) if that is the same picture, else the original; both lie in DIR"""
    import bpy, os, numpy as np
    a, b = os.path.join(DIR, name), os.path.join(DIR, name[:-4]+"_h.exr"); old = bpy.data.images.get(os.path.basename(b)) or bpy.data.images.get(name)
    if old: return old
    if not os.path.exists(b): print("SMALL no small file of", name, flush=True); return bpy.data.images.load(a)
    x, y = bpy.data.images.load(a), bpy.data.images.load(b)
    for q in (x, y): q.colorspace_settings.name = "Non-Color"; q.alpha_mode = "CHANNEL_PACKED"
    if tuple(x.size) == tuple(y.size): u, v = (np.empty(len(q.pixels), np.float32) for q in (x, y)); x.pixels.foreach_get(u); y.pixels.foreach_get(v); d = np.abs(u-v); e, em = float(d.max()), float(d.mean())
    else: e = em = 9.
    good = e < .002; print("MULTI small %s: largest difference %.6f, mean %.7f -> %s" % (name, e, em, "small file" if good else "ORIGINAL"), flush=True); bpy.data.images.remove(x if good else y); return y if good else x
