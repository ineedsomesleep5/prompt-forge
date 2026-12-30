"""Sandbox test: owner X asks 4 times, then Y and Z once each; 3 slots, cap 2. Expected: X X Y first, Z before the third X."""
import os, sys, subprocess, time, shutil, tempfile
if len(sys.argv) > 1:
    sys.path.insert(0, "work/ASM"); import qlock_new as q
    q.slots = lambda k: 3; q.room = lambda s=(): 99; q.vram_free = lambda: 99; f = q.acquire("scene"); print(sys.argv[1], round(time.time() % 100, 1), flush=True); time.sleep(2); os._exit(0)
d = tempfile.mkdtemp(dir="work/ASM"); P = []
for i, (o, w) in enumerate((("X", .25),) * 4 + (("Y", .25), ("Z", .25))): P.append(subprocess.Popen([sys.executable, __file__, f"{o}{i}"], env={**os.environ, "Q_LOCKS": os.path.abspath(d), "Q_OWNER": o}, stdout=subprocess.PIPE, text=True)); time.sleep(w)
t = time.time(); left = dict(enumerate(P)); order = []
while left and time.time() - t < 25:
    for i, p in list(left.items()):
        if p.poll() is not None: order.append(p.stdout.read().strip()); del left[i]
    time.sleep(.05)
[p.kill() for p in left.values()]; print("finished in order", order, "stuck", len(left)); shutil.rmtree(d, ignore_errors=True)
