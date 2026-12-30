"""Sandbox. A: 6 GB free, --prio gpu job needs 14 -> a built scene (Q_KIND=scene, needs 3) gets the GPU, a fresh gpu job (needs 5) does not.
B: nothing unreserved, 9 GB really free, two built scenes -> exactly one gets in (no mutual wait), the second when the first is done."""
import os, sys, subprocess, time, shutil, tempfile
if len(sys.argv) > 1:
    sys.path.insert(0, "work/ASM"); import qlock_new as q
    rm = float(sys.argv[3]); q.slots = lambda k: 3; q.room = lambda s=(): rm; q.free_gb = lambda: 9.; q.vram_free = lambda: 99; q.acquire("gpu", expect=float(sys.argv[1]), prio=sys.argv[2] == "1"); print("in", flush=True); time.sleep(float(sys.argv[4])); os._exit(0)
def box():
    d = tempfile.mkdtemp(dir="work/ASM"); env = {**os.environ, "Q_LOCKS": os.path.abspath(d), "Q_OWNER": "X"}; env.pop("Q_KIND", 0)
    return d, lambda e, *a: subprocess.Popen([sys.executable, __file__, *a], env={**env, **e}, stdout=subprocess.PIPE, text=True)
S = {"Q_KIND": "scene"}
d, go = box(); p = go({}, "14", "1", "6", "0"); time.sleep(.6); f = go({}, "5", "0", "6", "0"); time.sleep(.3); s = go(S, "3", "0", "6", "0"); time.sleep(3)
a = (p.poll() is None, s.poll() == 0, f.poll() is None); [x.kill() for x in (p, f, s)]; time.sleep(.3); shutil.rmtree(d, ignore_errors=True)
print("A prio waits, built scene in, fresh held back:", a, "OK" if all(a) else "FAIL")
d, go = box(); x = go(S, "5", "0", "0", "3"); y = go(S, "5", "0", "0", "3"); time.sleep(2); n1 = (x.poll(), y.poll()); own = len([n for n in os.listdir(d) if n.startswith("own-gpu")]); time.sleep(8); n2 = (x.poll(), y.poll())
[z.kill() for z in (x, y)]; time.sleep(.3); shutil.rmtree(d, ignore_errors=True); print("B one at a time:", own, n1, "| both done:", n2, "OK" if own == 1 and n2 == (0, 0) else "FAIL")
