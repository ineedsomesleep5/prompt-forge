r"""The one render command of the film. Owner: director. Call it through shared\r.mjs (queue + low priority), see team notes.
blender -b --factory-startup --threads 8 --python shared/run.py -- --world wave --frames 160,250,400 --res-pct 50 --spp 32"""
import sys, os, re, time, argparse, subprocess, runpy, traceback
if sys.platform == "win32":
    import ctypes; _k = ctypes.windll.kernel32; _k.SetPriorityClass(_k.GetCurrentProcess(), 0x4000)
else: os.nice(10)
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE); sys.path.insert(0, HERE)
import bpy, look
bpy.context.preferences.system.memory_cache_limit = 512      # MB; Blender's file cache grows over long ranges (hall measured 19:27: 8.1 -> 6.8 GB)
p = argparse.ArgumentParser(prog="run.py")
p.add_argument("--world", required=True, choices=look.ORDER)
p.add_argument("--blend", help="default worlds/<world>/<world>.blend"); p.add_argument("--build", help="run this build script instead of loading a .blend")
p.add_argument("--frames"); p.add_argument("--range", dest="rng"); p.add_argument("--step", type=int, default=1)
p.add_argument("--plates", action="store_true", help="render the world's 30 plates into plates/<world>/p_####.png + .exr")
p.add_argument("--grey", action="store_true", help="plates + whole range, 25 %%, 8 spp, every 2nd frame, into worlds/<world>/grey")
p.add_argument("--res-pct", type=int, help="percent of 1440x1800"); p.add_argument("--spp", type=int); p.add_argument("--threshold", type=float); p.add_argument("--outdir")
p.add_argument("--crop", help="x,y,w,h in 1440x1800 pixels from the top left: renders only that window at --res-pct 100")
p.add_argument("--size", help="picture size at 100 %%, default 1440x1800")
p.add_argument("--camera", help="render from another camera object"); p.add_argument("--final", action="store_true"); p.add_argument("--resume", action="store_true", help="skip frames that exist"); p.add_argument("--max-min", type=float, default=25)
argv = sys.argv[sys.argv.index("--")+1:]; i = 0
while i < len(argv)-1:                                            # "--frames -29,0" : argparse would take the minus for an option
    if argv[i] in ("--frames", "--range") and argv[i+1].startswith("-") and re.match(r"-\d", argv[i+1]): argv[i:i+2] = [argv[i]+"="+argv[i+1]]
    i += 1
a = p.parse_args(argv); W = a.world; T0 = time.time()
import ramgate; ramgate.enter()
if a.size: look.RES = tuple(int(x) for x in a.size.split("x"))
elif a.final: look.RES = look.final_size(os.environ.get("MUS_FINAL_ROOT"))
if look.RES != (1440, 1800): print("SIZE %dx%d" % look.RES, flush=True)

def peak_ram():
    if sys.platform != "win32": return 0
    class C(ctypes.Structure): _fields_ = [("cb", ctypes.c_ulong), ("pf", ctypes.c_ulong)]+[(n, ctypes.c_size_t) for n in ("pws", "ws", "a", "b", "c", "d", "pfu", "ppfu")]
    c = C(); c.cb = ctypes.sizeof(c); _k.GetCurrentProcess.restype = ctypes.c_void_p; g = ctypes.windll.psapi.GetProcessMemoryInfo; g.argtypes = [ctypes.c_void_p, ctypes.c_void_p, ctypes.c_ulong]
    g(_k.GetCurrentProcess(), ctypes.byref(c), c.cb); return c.ppfu/2**30
def vram():
    try: return int(subprocess.run(["nvidia-smi", "--query-gpu=memory.used", "--format=csv,noheader,nounits"], capture_output=True, text=True, creationflags=0x08000000 if sys.platform == "win32" else 0, timeout=10).stdout.split()[0])
    except Exception: return 0
V0 = vram(); PEAK = [0.0]
def on_stats(*args):
    t = " ".join(x for x in args if isinstance(x, str)); i = t.find("Mem: ")
    if i >= 0:
        try: q = t[i+5:].split()[0].strip(",| "); PEAK[0] = max(PEAK[0], float(q[:-1])*{"M": 1/1024, "G": 1, "K": 1/2**20}.get(q[-1], 0))
        except Exception: pass
bpy.app.handlers.render_stats.append(on_stats)

if a.build:
    sys.path.insert(0, os.path.dirname(os.path.abspath(a.build))); old, sys.argv = sys.argv, [a.build, "--"]
    try: runpy.run_path(a.build, run_name="__main__")
    finally: sys.argv = old
else:
    f = a.blend or os.path.join(ROOT, "worlds", W, W+".blend")
    if not os.path.exists(f): raise SystemExit("NO FILE "+f)
    bpy.ops.wm.open_mainfile(filepath=f, load_ui=False)
if on_stats not in bpy.app.handlers.render_stats: bpy.app.handlers.render_stats.append(on_stats)
s = bpy.context.scene
if a.camera: s.camera = bpy.data.objects[a.camera]
if not s.camera: raise SystemExit("NO CAMERA in the scene")
try:
    import gate
    early = a.final and os.environ.get("MUS_EARLY") == "1"        # only director/final_render.mjs sets this: frames before the exit gate opens, rendered before the next world's final plates exist
    if early: print("EARLY FINAL: the exit gate is still closed in these frames", flush=True)
    def not_real(): return sorted({int(g["gate_X"]) for g in bpy.data.node_groups if "gate_X" in g and gate.plate_path(g["gate_X"])[1] != "real"})
    if a.final and not early and not a.plates:                    # plates never show the exit gate, so they need nothing
        gate.ROOT = os.environ.get("MUS_FINAL_ROOT") or os.path.join(ROOT, "final")                   # finals only ever use final/plates/<world>/
        if not_real(): raise SystemExit("NO FINAL PLATES for crossing %s, render them first" % not_real())
        print("PLATES FROM", gate.ROOT, flush=True)
    print("GATE refresh:", gate.refresh(W), flush=True)
except ImportError: print("GATE module not there yet", flush=True)
except Exception: traceback.print_exc()
look.gpu(s); print("LOADED %s in %.0fs" % (W, time.time()-T0), flush=True)

def norm(f): return f-1800 if W == "hall" and f > 1770 else f      # hall: 1771..1800 are its scene frames -29..0
def frames():
    if a.frames: return [norm(int(x)) for x in a.frames.split(",")]
    if a.rng: lo, hi = (norm(int(x)) for x in re.fullmatch(r"(-?\d+)-(-?\d+)", a.rng).groups())
    else: lo, hi = look.RANGE[W]
    return list(range(lo, hi+1, a.step))
jobs = []        # (frame, png path, also exr?, res_pct, spp)
def add(fr, d, pre, ex, pct, spp): jobs.extend((f, os.path.join(d, "%s_%04d.png" % (pre, look.num(f))), ex, pct, spp) for f in fr)
PL = range(look.PLATES[W][0], look.PLATES[W][1]+1); pdir = os.path.join(ROOT, "plates", W); final = a.final
if a.grey:
    add(PL, a.outdir and os.path.join(a.outdir, "plates") or pdir, "p", True, a.res_pct or 25, a.spp or 8)
    lo, hi = look.RANGE[W]; add(range(lo, hi+1, 2 if a.step == 1 else a.step), a.outdir or os.path.join(ROOT, "worlds", W, "grey"), "f", False, a.res_pct or 25, a.spp or 8)
elif a.plates: add([f for f in (frames() if a.frames or a.rng else PL)], a.outdir or pdir, "p", True, a.res_pct or 100, a.spp)
else: add(frames(), a.outdir or os.path.join(ROOT, "worlds", W, "tests"), "f", False, a.res_pct or (100 if final or a.crop else 25), a.spp)

look.apply(s, W, a.spp, final)
if a.threshold: s.cycles.adaptive_threshold = a.threshold
def save(path, fmt):
    getattr(look, fmt)(s); tmp = path+".%d.tmp%s" % (os.getpid(), os.path.splitext(path)[1]); bpy.data.images["Render Result"].save_render(tmp, scene=s); look.png(s)
    for k in range(60):                                    # another program (check tool, virus scanner) may be reading the file for a moment
        try: os.replace(tmp, path); break
        except PermissionError:
            if k == 59: raise
            time.sleep(0.25)
def shot(f, png, ex, pct, spp):
    r = s.render; r.resolution_percentage = pct
    if spp: s.cycles.samples = spp; s.cycles.adaptive_min_samples = min(spp, s.cycles.adaptive_min_samples)
    s.frame_set(f); look.frame_look(s, W, f); t = time.time(); bpy.ops.render.render(write_still=False)
    os.makedirs(os.path.dirname(png), exist_ok=True)
    if ex: save(png[:-4]+".exr", "exr")
    save(png, "png"); dt = time.time()-t
    print("FRAME %d %.1fs %dx%d spp %d gpu-peak %.1f GB -> %s" % (look.num(f), dt, r.resolution_x*pct//100, r.resolution_y*pct//100, s.cycles.samples, PEAK[0], png), flush=True); return dt

if a.crop:
    x, y, w, h = (float(v) for v in a.crop.split(",")); X_, Y_ = look.RES; r = s.render; r.use_border = r.use_crop_to_border = True
    r.border_min_x, r.border_max_x, r.border_min_y, r.border_max_y = x/X_, (x+w)/X_, 1-(y+h)/Y_, 1-y/Y_
def others():
    """is another GPU job running beside us right now? (budget numbers only count when the card is shared)"""
    n = 0; d = "D:/demos/_gpu/queue"
    try:
        import json
        for q in os.listdir(d):
            if q.endswith(".json"):
                try: n += json.load(open(os.path.join(d, q)))["state"] == "running"
                except Exception: pass
    except OSError: pass
    return max(0, n-1)
ts, sh = [], []
for f, png, ex, pct, spp in jobs:
    if a.resume and os.path.exists(png) and os.path.getsize(png) > 1000 and (not final or look.png_size(png) == look.RES) and (not ex or os.path.exists(png[:-4]+".exr")): continue
    if time.time()-T0 > a.max_min*60: print("TIME CAP: run the same command with --resume to go on from", f); break
    try: ts.append(shot(f, png, ex, pct, spp)); sh.append(others())
    except Exception: traceback.print_exc(); print("FRAME", f, "FAILED", flush=True)
if ts:
    m = sorted(ts[1:] or ts); av = sum(m)/len(m); n_ = sum(sh)/len(sh); full = not a.crop and jobs[0][3] == 100 and s.cycles.samples >= 64
    print("SUMMARY %s: %d frames, first %.1fs, average %.1fs, worst %.1fs | other jobs on the card: %.1f on average | gpu memory: cycles peak %.1f GB, card before %.1f now %.1f GB | RAM peak %.1f GB | total %.0fs" % (W, len(ts), ts[0], av, m[-1], n_, PEAK[0], V0/1024, vram()/1024, peak_ram(), time.time()-T0), flush=True)
    if full:
        KS = look.RES[0]*look.RES[1]/2592000        # the limits are for 1440x1800 with 64 samples and ONE other job on the card
        print("BUDGET %s: average %.1fs (limit 12), worst %.1fs (limit 25), gpu %.1f GB (limit 7), RAM %.1f GB (limit 10) -> %s%s" % (W, av, m[-1], PEAK[0], peak_ram(), "OK" if av <= 12*KS and m[-1] <= 25*KS and PEAK[0] <= 7 and peak_ram() <= 10 else "OVER BUDGET", "   (measured ALONE on the card: a shared card is about 1.6-2x slower)" if n_ < .5 else "   (TWO other jobs on the card: with one it is about 1.3-1.5x faster)" if n_ > 1.5 else ""), flush=True)
        try:
            with open(os.path.join(ROOT, "renders", "times.csv"), "a") as fh: fh.write("%s,%s,%s,%d,%d,%.1f,%.1f,%.1f,%.1f,%.1f\n" % (time.strftime("%H:%M"), W, ("final" if final else "plates" if a.plates else "test")+":%d-%d" % (jobs[0][0], jobs[-1][0])+("" if look.RES[0] == 1440 else "@%d" % look.RES[0]), len(ts), s.cycles.samples, av, m[-1], PEAK[0], peak_ram(), n_))
        except OSError: pass
