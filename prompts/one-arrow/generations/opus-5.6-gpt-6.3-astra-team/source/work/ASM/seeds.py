"""seeds.py FRAME name name ...   difference between two noise seeds of the same frame = what flickers; ref = high sample picture = what is lost"""
import sys, cv2, numpy as np; A = sys.argv[1:]; sys.argv = sys.argv[:1]; exec(open("work/ASM/flicker.py").read().split("for a in sys.argv")[0]); f = A[0]; L = lambda n: np.clip(load(f"work/ASM/fin/{n}_{int(f):04d}.exr"), 0, 1) ** .6
r = L(f"r{f}")
for n in A[1:]:
    a, b = L(f"{n}a{f}"), L(f"{n}b{f}"); d = cv2.blur(np.abs(a - b).mean(-1), (7, 7)); e = np.abs(a - r).mean(-1); print(f"f{f} {n:8s} flicker mean {d.mean()*1000:5.2f} p99 {np.percentile(d,99)*1000:6.2f} | error to reference {e.mean()*1000:5.2f} p99 {np.percentile(e,99)*1000:6.2f}")
