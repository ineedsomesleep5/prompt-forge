"""ADAM (world 5, frames 1201-1500, plates 1171-1200): builds the whole scene headless and saves worlds/adam/<name>.blend.  args: [out name] [parts to skip,...]"""
import os, sys
if sys.platform == "win32":
    import ctypes; k = ctypes.windll.kernel32; k.SetPriorityClass(k.GetCurrentProcess(), 0x4000)
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(HERE, "pub"), os.path.join(os.path.dirname(os.path.dirname(HERE)), "shared")]
import ramgate; ramgate.enter(heavy=False)
import bpy, time; T0 = time.time()
A = sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else []; NAME = A[0] if A else "adam"; SKIP = set(A[1].split(",")) if len(A) > 1 else set()
bpy.ops.wm.read_factory_settings(use_empty=True)
from ad_scene import *
s = bpy.context.scene; look.base(s, "adam"); import traceback
def rss():
    """memory of this process in GB"""
    from ctypes import wintypes as W; import ctypes as C
    class P(C.Structure): _fields_ = [("cb", W.DWORD), ("pf", W.DWORD)]+[(n, C.c_size_t) for n in ("pw", "ws", "a", "b", "c", "d", "page", "pp")]
    p = P(); p.cb = C.sizeof(p); f = C.windll.psapi.GetProcessMemoryInfo; f.argtypes = [W.HANDLE, C.c_void_p, W.DWORD]; C.windll.kernel32.GetCurrentProcess.restype = W.HANDLE; f(C.windll.kernel32.GetCurrentProcess(), C.byref(p), p.cb); return p.page/2**30
def part(good, bad=None):
    """a part that fails must never cost the whole turn"""
    t = time.time()
    try: r = good(); print("PART %-28s %5.1fs  RAM %.1f GB" % (getattr(good, "__name__", "?"), time.time()-t, rss()), flush=True); return r
    except Exception:
        traceback.print_exc(); print("PART FAILED", good, flush=True)
        return bad() if bad else None
C = camera(); light()
def real_hands(): import ad_fresco; return ad_fresco.hands(LEVEL)
def real_clouds(): import ad_cloud; ad_cloud.clouds(); ad_cloud.ring_front(); ad_cloud.well(); ad_cloud.arm_ends()
def real_burst(): import ad_burst; ad_burst.build()
def life(): import ad_life; [part(f) for f in (lambda: ad_life.waterfalls(HANDS), ad_life.birds, ad_life.flakes, ad_life.stones, ad_life.colour_streams, ad_life.spout, ad_life.lightning)]
def real_night(): import ad_night; ad_night.night(); part(ad_night.rain); import ad_burst; part(ad_burst.falling)
def ring():
    import ad_ring; [part(f) for f in (ad_ring.waves, ad_ring.stars, ad_ring.bands, ad_ring.flowers)]
LEVEL = 2
HANDS = part(real_hands, hands); part(lambda: sun_links(HANDS)); part(life); part(real_clouds, sea_grey); part(real_burst, burst_grey); part(real_night, roof_grey); part(ring); part(lambda: exit_gate(C)); part(lambda: gate.add_paint(C, X_IN, scale=1.))
bpy.ops.outliner.orphans_purge(do_recursive=True) if False else None
gate.refresh("adam")
def seq_check():
    """every picture sequence must know its first frame, its length and its offset (one with default values gave a magenta window)"""
    for t_ in list(bpy.data.node_groups)+[m.node_tree for m in bpy.data.materials if m.node_tree]:
        for n in t_.nodes:
            if n.type == "TEX_IMAGE" and n.image and n.image.source == "SEQUENCE": u = n.image_user; print("SEQ", t_.name, n.image.filepath, "start", u.frame_start, "length", u.frame_duration, "offset", u.frame_offset, "keys", bool(t_.animation_data), flush=True)
part(seq_check)
bpy.context.preferences.filepaths.save_version = 0
if __name__ != "__main__" or "--world" not in sys.argv: bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE, NAME+".blend"), compress=True)
print("OK built %s in %.0fs" % (NAME, time.time()-T0), flush=True)
