"""background watcher: python board/watch.py MINUTES N glob [glob...]   exits when N of the globs have a file newer than now, on 2+ paused jobs, or after MINUTES"""
import sys, os, time, json, glob
R = r"{{FOLDER}}/"; end = time.time() + 60 * float(sys.argv[1]); need = int(sys.argv[2]); t0 = time.time(); P = sys.argv[3:]
while time.time() < end:
    time.sleep(3); hit = [p for p in P if any(os.path.getmtime(f) > t0 for f in glob.glob(R + p) if ".tmp" not in f and os.path.exists(f))]
    try: paused = json.load(open(R + "tools/cpu.json"))["paused"]
    except Exception: paused = []
    if len(hit) >= need or len(paused) > 1: time.sleep(2); print("NEW", hit, "PAUSED", paused); break
else: print("TIME", hit)
