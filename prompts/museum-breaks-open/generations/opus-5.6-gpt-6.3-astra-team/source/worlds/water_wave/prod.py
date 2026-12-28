"""makes finished frames: python prod.py <frames: a-b[:step] or a,b,c> <pct> <spp> <out folder> [--plate] [--budget 24] [--crop x,y,w,h]
mesh + light (this process, card) -> Cycles (one Blender beside it) -> spray, AgX. Frames that exist are skipped; stops by itself before the turn of the queue ends"""
import sys, os, time, subprocess, numpy as np; sys.path.insert(0, r"D:\Blender Videos\museum\worlds\water_wave")
os.environ["OPENCV_IO_ENABLE_OPENEXR"] = "1"
import argparse; p = argparse.ArgumentParser(); p.add_argument("fr"); p.add_argument("pct"); p.add_argument("spp"); p.add_argument("out"); p.add_argument("--plate", action="store_true"); p.add_argument("--budget", type=float, default=24); p.add_argument("--m", type=int, default=4); p.add_argument("--crop"); p.add_argument("--nowin", action="store_true"); p.add_argument("--keep"); p.add_argument("--scream", action="store_true"); a = p.parse_args(); a.nowin and os.environ.update(NOWIN="1")
import mk, splat
if a.scream: sys.path.insert(0, r"D:\Blender Videos\museum\worlds\water_scream"); import sscene as scene
else: import scene
def rm(p):
    """a file that Blender still holds is tried again, and left for the end if need be: it must never stop a long render"""
    for i in range(20):
        try: os.path.exists(p) and os.remove(p); return
        except PermissionError: time.sleep(.1)
if os.path.exists(os.path.join(mk.HERE, "HOLD")): sys.exit("held back")
splat.PLATE = a.plate; C = r"C:\Users\Guest\museum_water_cache\water_wave"; T = os.path.join(C, "prod_%d" % os.getpid()); os.makedirs(T, exist_ok=True); os.makedirs(a.out, exist_ok=True); fr = []
for q in a.fr.split(","):
    if "-" in q: r, *s = q.split(":"); x, y = r.split("-"); fr += list(range(int(x), int(y)+1, int(s[0]) if s else 1))
    else: fr.append(int(q))
fr = list(dict.fromkeys(fr)); px = "p" if a.plate else "o"; todo = [f for f in fr if not os.path.exists(os.path.join(a.out, "%s_%04d.png" % (px, f)))]; print("OUT frames", len(fr), "to do", len(todo), flush=True); t0 = time.time()
if todo:
    log = open(os.path.join(T, "blender.log"), "w"); B = subprocess.Popen([r"D:/Blender/blender-5.2.0-windows-x64/blender.exe", "-b", "--factory-startup", "--threads", "6", "--python-exit-code", "1", "--python", r"D:\Blender Videos\museum\worlds\water_scream\scyc.py" if a.scream else os.path.join(mk.HERE, "wcyc.py"), "--", "--frames", ",".join(map(str, todo)), "--dir", T, "--out", T, "--pct", a.pct, "--spp", a.spp, "--wait", "900"]+(["--crop", a.crop] if a.crop else []), stdout=log, stderr=subprocess.STDOUT, creationflags=0x4000)
    import atexit; atexit.register(lambda: open(os.path.join(T, "STOP"), "w").close() if os.path.isdir(T) else None)      # whatever happens here, Blender does not wait in vain
    M = lambda f: os.path.join(T, "m_%04d.npz" % f); N = lambda f: os.path.join(T, "c_%04d.npy" % f); made = []; done = 0; i = 0; ok = True; tl = time.time()
    while True:
        late = time.time()-t0 > a.budget*60
        if os.path.exists(os.path.join(mk.HERE, 'HALT')): print('rror stopped by HALT'); ok = False; break      # soft stop: no process is killed while it works on the card
        if i < len(todo) and len(made) < 2 and not late: f = todo[i]; scene.mesh(f, T, a.m); made.append(f); i += 1
        elif made and os.path.exists(N(made[0])):
            f = made.pop(0); time.sleep(.05); a.keep and (os.makedirs(a.keep, exist_ok=True), __import__("shutil").copy(N(f), a.keep), __import__("shutil").copy(os.path.join(T, "c_%04d.png" % f), a.keep)); scene.spray(f, T, a.out); rm(N(f)); rm(M(f)); rm(os.path.join(T, "c_%04d.png" % f)); done += 1; print("OUT frame %d ready, %.1fs a frame" % (f, (time.time()-tl)/done), flush=True)
        elif made:
            if B.poll() is not None: print("rror Blender stopped"); print(open(log.name).read()[-2500:]); ok = False; break
            time.sleep(.1)
        else: break
    open(os.path.join(T, "STOP"), "w").close(); B.wait(60); log.close()
    if ok:
        for q in os.listdir(T): rm(os.path.join(T, q))
        os.listdir(T) or os.rmdir(T)
    print("DONE %d frames, %d left, %.0fs" % (done, len(todo)-done, time.time()-t0)); sys.exit(0 if ok else 1)
