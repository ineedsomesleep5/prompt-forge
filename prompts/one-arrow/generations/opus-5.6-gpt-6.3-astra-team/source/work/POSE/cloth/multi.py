"""several sims in one queue slot: multi.py KEY:GARM[:mm] ..."""
import sys, subprocess, os
for a in sys.argv[1:]:
    k, g, *h = a.split(':'); f = f'work/POSE/cloth/data/sim_{k}.npz'
    if os.path.exists(f): os.remove(f)
    r = subprocess.run([sys.executable, 'work/POSE/cloth/sim.py', k, g, *h], capture_output=True, text=True); open(f'tmp/POSE_sim_{k}.txt', 'w').write(r.stdout + r.stderr); print(k, 'exit', r.returncode, (r.stdout + r.stderr)[-150:].replace('\n', ' | '), flush=True)
