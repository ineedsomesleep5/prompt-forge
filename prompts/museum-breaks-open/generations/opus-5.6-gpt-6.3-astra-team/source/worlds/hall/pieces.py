"""the real escape pieces of the painters, each with a stand-in if it does not load.  Owner: hall"""
import importlib.util, traceback, time
from hall_water import *
import standins as si
SP = ROOT+"/shared/pieces"; _m = {}
def mod(name):
    if name not in _m:
        s = importlib.util.spec_from_file_location("piece_"+name, SP+"/%s.py" % name); m = importlib.util.module_from_spec(s); s.loader.exec_module(m); _m[name] = m
    return _m[name]
def safe(what, real, stand):
    """real() or, if it fails, stand()"""
    t = time.time()
    try: r = real(); print("PIECE", what, "real %.1fs" % (time.time()-t), flush=True); return r
    except BaseException as e: print("PIECE", what, "STAND-IN:", type(e).__name__, str(e)[:200], flush=True); return stand()
def holder(name, c, child, scale=1., rot=(0, 0, 0), loc=(0, 0, 0)):
    """an empty that I may animate freely; the piece hangs below it"""
    e = obj(name, None, c); child.parent = e; child.location = loc; child.rotation_euler = rot; child.scale = (scale,)*3; return e
_boat = {}
def boat(name, c, length=12.):
    """bow to +x, keel at z = 0"""
    def real():
        o = _boat.get("o")
        if o is None: o = _boat["o"] = mod("wave").boat(c); first = o
        else: first = bpy.data.objects.new(name+"_m", o.data); c.objects.link(first)
        return holder(name, c, first, length/24.)
    return safe("boat", real, lambda: holder(name, c, obj(name+"_m", si.boat(12.), c), length/12.))
def lily(name, c, seed=0, lod=1, frames=None, tint="pale"):
    def real():
        L = mod("lilies"); o = L.lily(name+"_m", lod=lod, seed=seed, tint=L.TINTS[tint], collection=c); L.set_open(o, frames or [(1, 1.)]); return holder(name, c, o)
    return safe("lily", real, lambda: holder(name, c, obj(name+"_m", si.lily(), c)))
def pad(name, c, seed=0, lod=1): return safe("pad", lambda: holder(name, c, mod("lilies").pad(name+"_m", lod=lod, seed=seed, collection=c)), lambda: holder(name, c, obj(name+"_m", si.pad(), c)))
def star(name, c, kind="star_m", lod=1): return safe("star", lambda: holder(name, c, mod("starry").build(kind, lod=lod, collection=c)), lambda: holder(name, c, obj(name+"_m", si.star(), c), rot=(math.pi/2, 0, 0)))
def house(name, c, i=0, lod=1): return safe("house", lambda: holder(name, c, mod("starry").build("house_%d" % (i % 8), lod=lod, collection=c), .35), lambda: holder(name, c, obj(name+"_m", si.house(), c)))
def church(name, c, lod=1): return safe("church", lambda: holder(name, c, mod("starry").build("church", lod=lod, collection=c), .24), lambda: holder(name, c, obj(name+"_m", si.church(), c)))
def hand(name, c, which="adam", lod=1, length=9.):
    """broken end at the origin, fingers to +x"""
    return safe("hand", lambda: holder(name, c, mod("adam").build(name+"_m", lod=lod, which=which, length=length)), lambda: holder(name, c, obj(name+"_m", si.hand(2.6), c), length/14.))
def curve(name, c, pts, radius=None):
    cu = bpy.data.curves.new(name, "CURVE"); cu.dimensions = "3D"; s = cu.splines.new("POLY"); s.points.add(len(pts)-1); s.points.foreach_set("co", np.c_[np.asarray(pts, float), np.ones(len(pts))].ravel()); o = obj(name, cu, c); o.hide_render = True; return o
def band(name, c, pts, width, lod=1, flow=.03, seed=0, keys=None, face=None):
    """ribbon of red sky along the points"""
    def real():
        S = mod("scream"); cv = curve(name+"_cu", c, pts); b = S.band(name, cv, width=width, lod=lod, flow=flow, seed=seed, face=face, collection=c); (S.key(b, "Front", keys) if keys else None); b["curve"] = cv.name; return b
    def stand(): P0 = np.asarray(pts, float); return obj(name, si.ribbon(name, lambda u: (tuple(np.array([np.interp(u*(len(P0)-1), np.arange(len(P0)), P0[:, k]) for k in range(3)])), (.2, .3, 1.)), width, si.m_glow("red"), 300), c)
    return safe("band", real, stand)
