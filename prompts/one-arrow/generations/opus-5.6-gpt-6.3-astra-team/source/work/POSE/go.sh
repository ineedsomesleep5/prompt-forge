#!/bin/bash
# go.sh NAME.. : arm + sim + build of these soldiers in batches.   STEP=build skips arm and sim
cd "$(dirname "$0")/../.."; PY=venv/Scripts/python.exe; PYW=$(cygpath -w "$PWD/$PY"); N=("$@"); T=$$
batch() { m=$1; shift; k=0; for ((i=0;i<$#;i+=4)); do L=("${@:i+1:4}"); $PY tools/q.py cpu --timeout 200 -- --python work/POSE/dress.py -- $m ${L[@]} > tmp/POSE_${m}_${T}_$i.txt 2>&1 & done; wait $(jobs -p); cat tmp/POSE_${m}_${T}_*.txt | grep -E "^ARM|DRESSED|Error|line [0-9]"; }
if [ "$STEP" != build ]; then [ "$STEP" = sim ] || batch arm "${N[@]}"
 S=(); for n in "${N[@]}"; do S+=("F_$n:A:${H:-5.5}"); done
 for ((i=0;i<${#S[@]};i+=5)); do $PY tools/q.py run --timeout 240 -- "$PYW" work/POSE/cloth/multi.py "${S[@]:i:5}" & done; wait; fi
batch build "${N[@]}"; echo ALLDONE $(date +%H:%M)
