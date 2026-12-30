#!/bin/bash
# strip.sh TAG FIRST LAST STEP ONLY : small graded motion strip -> tmp/strip_TAG.png + work/FIRE/strip_TAG.mp4
F=$(seq -s, $2 $4 $3); venv/Scripts/python.exe tools/q.py gpu --timeout 170 -- --python core/film.py -- --frames $F --scale .25 --spp 16 --only $5 --out work/FIRE/strip_$1 --tag s --exr > tmp/fire_strip_$1.log 2>&1
venv/Scripts/python.exe - $1 $F <<'P'
import sys, subprocess, cv2, numpy as np, os
t, F = sys.argv[1], [int(a) for a in sys.argv[2].split(",")]; d = f"work/FIRE/strip_{t}"; I = [f"{d}/F_s_{f:04d}.exr" for f in F]; O = [p[:-4] + ".png" for p in I]
print(subprocess.run([sys.executable, "post/grade.py", "--in", *I, "--out", *O, "--jobs", "1"], capture_output=True, text=True).stdout[-200:]); a = []
for f, p in zip(F, O): x = cv2.resize(cv2.imread(p), (320, 180)); cv2.putText(x, str(f), (4, 16), 0, .5, (255, 255, 255), 1); a.append(x)
a += [a[0] * 0] * (-len(a) % 6); cv2.imwrite(f"tmp/strip_{t}.png", np.vstack([np.hstack(a[i:i + 6]) for i in range(0, len(a), 6)]))
P
tail -1 tmp/fire_strip_$1.log; date
