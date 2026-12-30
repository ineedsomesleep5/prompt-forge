"""Sandbox: 6 GB free. BIG needs 9, SMALL needs 2. SMALL must pass BIG; an old BIG (waiting > 4 min) must not be passed."""
import os, sys, subprocess, time, shutil, tempfile
if len(sys.argv) > 1:
    sys.path.insert(0, "work/ASM"); import qlock_new as q
    q.slots = lambda k: 3; q.room = lambda s=(): 6; q.vram_free = lambda: 99; q.acquire("scene", expect=float(sys.argv[1]), t0=float(sys.argv[2]) or None); print("in", flush=True); os._exit(0)
def case(t0, name):
    d = tempfile.mkdtemp(dir="work/ASM"); env = {**os.environ, "Q_LOCKS": os.path.abspath(d), "Q_OWNER": "X"}
    b = subprocess.Popen([sys.executable, __file__, "9", str(t0)], env=env, stdout=subprocess.PIPE); time.sleep(.6); s = subprocess.Popen([sys.executable, __file__, "2", "0"], env=env, stdout=subprocess.PIPE); time.sleep(3); print(name, "| small got in:", s.poll() is not None, "| big waits:", b.poll() is None); b.kill(); s.kill(); time.sleep(.2); shutil.rmtree(d, ignore_errors=True)
case(0, "fresh big"); case(time.time() - 300, "old big  ")
