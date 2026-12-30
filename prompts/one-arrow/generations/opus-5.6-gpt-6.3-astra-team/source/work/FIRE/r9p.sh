#!/bin/bash
# r.sh TAG FRAMES ONLY SCALE SPP : film render through the queue, graded, stacked to tmp/fire_<TAG>.png
T=$1; F=$2; O=$3; SC=${4:-.5}; N=${5:-24}
venv/Scripts/python.exe tools/q.py gpu --prio --gb 9 --timeout 200 -- --python core/film.py -- --frames $F --scale $SC --spp $N --only $O --out stills/FIRE --tag $T --stats --exr > tmp/fire_r_$T.log 2>&1
grep -i "FAIL\|Error\|line \|ran\|BUILD\|STATS\|WARN" tmp/fire_r_$T.log | grep -v HIPEW | cut -c1-220 | head -${6:-24}
I=$(for f in ${F//,/ }; do printf "stills/FIRE/F_${T}_%04d.exr " $f; done); G=${I//.exr/.png}
venv/Scripts/python.exe post/grade.py --in $I --out $G --jobs 1 2>&1 | tail -1
venv/Scripts/python.exe - $T $G <<'P'
import cv2, sys, numpy as np
a = [cv2.imread(p) for p in sys.argv[2:]]; w = 1 if len(a) < 4 else 2; a += [a[0] * 0] * (-len(a) % w)
cv2.imwrite(f"tmp/fire_{sys.argv[1]}.png", np.vstack([np.hstack(a[i:i + w]) for i in range(0, len(a), w)]))
P
date
