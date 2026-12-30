"""Sandbox, 12 GB free: a --prio gpu job that needs 14 waits; a normal scene job (8 GB) must NOT take the memory, a small cpu job (1.5) may."""
import os, sys, subprocess, time, shutil, tempfile
if len(sys.argv) > 1:
    sys.path.insert(0, "work/ASM"); import qlock_new as q
    q.slots = lambda k: 3; q.room = lambda s=(): 12; q.vram_free = lambda: 99; q.acquire(sys.argv[1], expect=float(sys.argv[2]), prio=sys.argv[3] == "1"); os._exit(0)
d = tempfile.mkdtemp(dir="work/ASM"); env = {**os.environ, "Q_LOCKS": os.path.abspath(d), "Q_OWNER": "X"}; go = lambda *a: subprocess.Popen([sys.executable, __file__, *a], env=env)
p = go("gpu", "14", "1"); time.sleep(.7); s = go("scene", "8", "0"); c = go("cpu", "1.5", "0"); time.sleep(2.5); print("prio waits", p.poll() is None, "| scene held back", s.poll() is None, "| cpu got in", c.poll() is not None)
p.kill(); time.sleep(16.5); print("prio gone -> scene got in", s.poll() is not None); s.kill(); c.kill(); time.sleep(.2); shutil.rmtree(d, ignore_errors=True)
