"""Queue for every heavy run.  python tools/q.py gpu|cpu|run [--timeout S] [--prio] -- <blender args>
Adds blender.exe -b -Y --factory-startup itself. Example:
  venv/Scripts/python.exe tools/q.py gpu -- --python work/KABUTO/render.py -- --view front
gpu = anything that renders with Cycles. cpu = builds, sims, exports. run = heavy non-Blender command (own python sims):  tools/q.py run --timeout 900 -- venv/Scripts/python.exe work/ME/sim.py
First come, first served, but one owner (the NAME in stills/NAME or work/NAME) gets at most 2 render jobs at a time while others wait. core/shot.py takes the GPU slot only for the rendering itself; its scene building runs in a "scene" slot. Slots: tools/slots.json. Exit code = blender's (124 = timed out)."""
import sys, os, time, subprocess, ctypes
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import qlock
ROOT = qlock.ROOT; BL = r"{{BLENDER}}"
def main():
    a = sys.argv[1:]; kind = a.pop(0); timeout = 300; prio = False
    while a and a[0] != "--":
        o = a.pop(0)
        if o == "--timeout": timeout = float(a.pop(0))
        elif o == "--prio": prio = True
    a = a[1:]
    if kind == "run" and os.path.exists(os.path.join(ROOT, a[0])): a[0] = os.path.abspath(os.path.join(ROOT, a[0]))
    if kind == "gpu" and any(x.replace("\\", "/").endswith(("core/shot.py", "core/film.py", "ASM/t_final.py")) for x in a): kind = "scene"
    import re; o = next((m.group(1) for m in (re.search(r'(?:stills|work|render)[/\\](\w+)', x) for x in reversed(a)) if m), ''); os.environ['Q_OWNER'] = o
    expect = qlock.EXPECT[kind]
    whole = any("CAM/rough.py" in x.replace("\\", "/") or "ARROW/mirror.py" in x.replace("\\", "/") or "ASM/t_cost.py" in x.replace("\\", "/") or "ASM/t_mem.py" in x.replace("\\", "/") for x in a)      # these load the film too
    if kind == "scene" or whole:              # memory for the WHOLE job is claimed before it starts to build: a finished scene that waits for the GPU only blocks memory
        only = a[a.index("--only") + 1].upper().split(",") if "--only" in a[:-1] else next((x[5:].upper().split(",") for x in a if x.startswith("only=")), None); out = a[a.index("--without") + 1].upper().split(",") if "--without" in a[:-1] else []
        cost = {"WORLD": 2, "ARMY": 2.5, "POSE": 6, "FIRE": .7, "ARROW": .3, "B1": 1.5, "B2": 1, "B4": .5, "B6": .7, "B7": 1.5, "B8": .3}; expect = 5.5 + sum(v for k, v in cost.items() if (only is None or k in only) and k not in out) * (.8 if only is None else 1)
    if whole and not (only and any("t_mem" in x for x in a)): expect = max(expect, 22 if any("t_cost" in x or "t_mem" in x for x in a) else 14)
    env = {}
    if kind == "run" and os.path.normcase(a[0]) == os.path.normcase(os.path.join(ROOT, "venv", "Scripts", "python.exe")) and sys._base_executable != sys.executable:
        env = {"__PYVENV_LAUNCHER__": a[0]}; a[0] = sys._base_executable        # start the real interpreter (as multiprocessing does): the venv's python.exe is only a launcher, its memory is always 0
    t0 = time.time(); fh = qlock.acquire(kind, expect=expect, prio=prio, t0=float(os.environ.get("Q_FIRST", 0)) or None)
    w = time.time() - t0; t1 = time.time(); used = 0
    p = subprocess.Popen(a if kind == "run" else [BL, "-b", "-Y", "--factory-startup"] + a, cwd=ROOT, env={"OPENBLAS_NUM_THREADS": "1", **os.environ, "Q_KIND": kind, "Q_PRIO": "1" if prio else "", "Q_T0": str(t0), **env}); qlock.reserve(expect, p.pid); qlock.reserve(0)
    if kind in ("cpu", "run"):
        try: ctypes.windll.kernel32.SetPriorityClass(int(p._handle), 0x4000)
        except Exception: pass
    top = 0
    while True:
        try: rc = p.wait(2); break
        except subprocess.TimeoutExpired:
            top = max(top, qlock.proc_gb(p.pid) or 0)
            try:            # what a job needed once it needs again (Cycles swings by 5-10 GB per frame): keep its peak reserved, not the moment
                if top > 2 and top + .5 > float(open(os.path.join(qlock.LOCKS, f"res-{p.pid}")).read() or 0): qlock.reserve(round(top + 1, 1), p.pid)
            except (OSError, ValueError): pass
            if kind == "scene" and qlock.waiting("gpu", p.pid): continue      # waiting for the GPU does not count
            used += 2
            if used >= timeout: p.kill(); p.wait(); rc = 124; print("Q: TIMED OUT after", timeout, "s"); break
    try: open(os.path.join(ROOT, "tmp", "qlog.csv"), "a").write(f"{time.strftime('%X')},{kind},{top:.1f},{w:.0f},{time.time()-t1:.0f},{rc},{' '.join(['venv-python'] + a[1:] if env else a)[:90].replace(',', ';')}\n")
    except OSError: pass
    print(f"Q: waited {w:.0f}s, ran {time.time()-t1:.0f}s, exit {rc}")
    sys.exit(rc)
main()
