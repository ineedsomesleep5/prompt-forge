"""runs all sections of the rough cut, two at a time, restarts what died, only renders missing frames.  super.py NAME SCALE SPP"""
import sys, os, subprocess, time, glob
name, scale, spp = sys.argv[1:4]; out = f"stills/CAM/{name}"; ext = "exr"; TILL = {r: "x" for r in sys.argv[5:] if r[0] != "-"} if "--adopt" in sys.argv else {}
SEC = [("169-312", "B1,B2,B5,B6,B7", "ARROW,B4"), ("761-846", "B1,B2,B4,B5,B6,POSE", "ARROW,B7,B8"), ("433-552", "B1,B2,B6,B7,B4,POSE", "ARROW,B5"), ("553-672", "B1,B2,B4,B5,POSE", "ARROW,B6"), ("673-760", "B1,B2,B4,B5,B6,POSE", "ARROW,B7"), ("313-432", "B1,B2,B6,B7", "ARROW,B4,POSE"), ("1-96", "POSE,B2,B4,B5,B6,B7", "B1,ARROW"), ("97-168", "POSE,B4,B5,B6,B7", "B1,B2,ARROW")]
NEED = {"673-760": "publish/SAM_A_FAR.blend"}
PASS = [1]                                       # pass 1: every second frame of everything (the rest by optical flow, work/CAM/fill.py); pass 2: the frames between, battle first
def want(r): a, b = map(int, r.split("-")); return [f for f in range(a, b + 1) if (f % 2 or PASS[0] == 2) and not os.path.exists(f"{out}/F_{f:04d}.{ext}")]
ODD = {s[0] for s in SEC}
def missing(r): return len(want(r))
run, tries, STOP = {}, {}, {}
def ext_alive(r):
    if r not in TILL: return False
    t = open(f"tmp/cam_rc_{r}.log", errors="replace").read()
    if "Q: waited" in t: TILL.pop(r); return False
    if not want(r) or time.time() > STOP.get(r, 9e9):      # an adopted run that has made all we want: end it
        subprocess.run(["powershell", "-c", "Get-CimInstance Win32_Process -Filter \"Name='blender.exe'\" | Where-Object { $_.CommandLine -match 'CAM/rough.py' -and $_.CommandLine -match '--range %s ' } | ForEach-Object { Stop-Process -Id $_.ProcessId -Force }" % r]); TILL.pop(r); print("ended", r, flush=True); return False
    return True
while True:
    for r, p in list(run.items()):
        if p.poll() is not None: print(time.strftime("%H:%M:%S"), "end", r, "missing", missing(r), flush=True); run.pop(r)
    todo = [s for s in SEC if missing(s[0]) and s[0] not in run and not ext_alive(s[0]) and os.path.exists(NEED.get(s[0], "."))]
    if "--once" in sys.argv and not todo and not run and not TILL: print(time.strftime("%H:%M:%S"), "PASS 1 DONE", flush=True); break
    if "--once" not in sys.argv and PASS[0] == 1 and len(run) < 2 and not todo and not TILL: PASS[0] = 2; tries.clear(); print(time.strftime("%H:%M:%S"), "PASS 2", flush=True); SEC[:] = [x for n in ("313-432", "169-312", "553-672", "97-168", "673-760", "761-846", "433-552", "1-96") for x in SEC if x[0] == n]; continue
    if not todo and not run and not any(missing(s[0]) for s in SEC): print("ALL DONE", flush=True); break
    if todo and len(run) + sum(ext_alive(x) for x in list(TILL)) < 2:
        s = min(todo, key=lambda s: tries.get(s[0], 0) * 40 - (missing(s[0]) if PASS[0] == 1 else 0)); r = s[0]; tries[r] = tries.get(r, 0) + 1
        if tries[r] > 6: print("GIVE UP", r, flush=True); SEC.remove(s); continue
        lg = open(f"tmp/cam_rc_{r}.log", "w"); print(time.strftime("%H:%M:%S"), "start", r, flush=True)
        run[r] = subprocess.Popen([sys.executable, "tools/q.py", "gpu", "--prio", "--timeout", "1400", "--", "--python", "work/CAM/rough.py", "--", "--range", r, "--missing", *(["--frames", ",".join(map(str, want(r)))] if r in ODD else []), "--scale", scale, "--spp", spp, "--without", s[1], "--live", s[2], "--out", out, "--exr"], stdout=lg, stderr=subprocess.STDOUT)
    time.sleep(3)
