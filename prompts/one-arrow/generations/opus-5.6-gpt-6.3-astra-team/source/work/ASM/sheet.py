"""sheet.py OUT cols R03:316 R04:334 ... : check frames graded, side by side"""
import sys, os, subprocess, numpy as np, cv2; o, c = sys.argv[1], int(sys.argv[2]); X = [x.split(":") for x in sys.argv[3:]]; os.makedirs("tmp/asm_sheet", exist_ok=True); PY = os.path.abspath("venv/Scripts/python.exe"); I = []
P = [(f"work/ASM/seam/{s}_{int(f):04d}.exr", f"tmp/asm_sheet/{s}_{int(f):04d}.png", s, f) for s, f in X]
subprocess.run([PY, "post/grade.py", "--shot", "FILM", "--frames", ",".join(str(int(p[3])) for p in P), "--in"] + [p[0] for p in P] + ["--out"] + [p[1] for p in P], stdout=subprocess.DEVNULL)
for a, b, s, f in P: i = cv2.imread(b); i = cv2.resize(i, (960, 540)); cv2.putText(i, f"{s} f{f}", (10, 26), 0, .8, (255, 255, 255), 2); I.append(i)
while len(I) % c: I.append(np.zeros_like(I[0]))
cv2.imwrite(o, np.vstack([np.hstack(I[k:k + c]) for k in range(0, len(I), c)]))
