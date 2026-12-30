"""twin.py A:f1,f2,.. [B:f1,f2,..]   farm workers in the sandbox exactly like the real farm, one or two at once; prints s/frame of each"""
import sys, os, json, subprocess, time, glob, re
R = os.path.abspath("."); PY = os.path.join(R, "venv", "Scripts", "python.exe"); sys.argv, A = sys.argv[:1], sys.argv[1:]
sys.path.insert(0, "render"); import farm
E = {**os.environ, "FARM_R": os.path.join(R, "work", "ASM", "farmbox")}; P = []; t0 = time.time(); tag = "+".join(x.split(":")[0] for x in A)
for i, x in enumerate(A):
    s, fr = x.split(":"); d = os.path.join(R, "work", "ASM", "twin", tag, s); os.makedirs(d, exist_ok=True); [os.remove(p) for p in glob.glob(d + "/*")]
    mf = f"work/ASM/twin/{tag}_{s}.json"; json.dump({"settings": farm.table(s, {})}, open(mf, "w")); lg = f"tmp/asm_twin_{tag}_{s}.log"
    P.append((s, lg, subprocess.Popen([PY, "tools/q.py", "gpu", "--prio", "--gb", str(farm.GB.get(s, 16)), "--timeout", "900", "--", f"render/locked/T_{s}.blend", "--python", "render/worker.py", "--", s, d, f"W{i}", fr, mf], env=E, stdout=open(lg, "w"), stderr=subprocess.STDOUT)))
for s, lg, p in P: p.wait()
for s, lg, p in P:
    t = open(lg, errors="replace").read(); print(tag, s, "exit", p.returncode, [m[1] + ": " + m[2] for m in re.finditer(r"DONE \w+ (\d+) ([\d.]+s)", t)], (re.findall(r"Q: .*", t) or [""])[-1], flush=True)
