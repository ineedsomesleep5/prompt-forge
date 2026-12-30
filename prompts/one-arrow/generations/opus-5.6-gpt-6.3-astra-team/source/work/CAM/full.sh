#!/bin/bash
# full.sh NAME SCALE SPP STEP [extra]  -> renders the whole film in chunks through the queue, 3 at a time; frames stills/CAM/NAME
n=$1; sc=$2; sp=$3; st=$4; shift 4; mkdir -p stills/CAM/$n
one() { venv/Scripts/python.exe tools/q.py gpu --timeout 900 -- --python core/film.py -- --frames $(seq -s, $1 $ST $2) --sec $1-$2 --scale $SC --spp $SP --out stills/CAM/$N $X > tmp/cam_$N_$1.log 2>&1; grep -h "Q: \|FAILED" tmp/cam_$N_$1.log | cut -c1-200; }
export -f one; export N=$n SC=$sc SP=$sp ST=$st X="$*"
printf '%s\n' "1 96" "97 168" "169 240" "241 312" "313 376" "377 432" "433 496" "497 552" "553 612" "613 672" "673 744" "745 846" | xargs -P 4 -L 1 bash -c 'one $0 $1'
ls stills/CAM/$n/*.png | wc -l
