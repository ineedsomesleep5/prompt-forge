#!/bin/bash
# after every "SHOT DONE": lookout, strip, clip. One line per step in tmp/asm_auto.txt. Stops at 05:30.
PY=venv/Scripts/python.exe; touch tmp/asm_auto_seen.txt
while [ $(date +%H%M) -gt 1200 ] || [ $(date +%H%M) -lt 0530 ]; do
 grep "SHOT DONE" tmp/asm_farm.log | sed 's/.*SHOT DONE \(R[0-9]*\) rev \([0-9]*\).*/\1_\2/' | while read k; do grep -q "^$k$" tmp/asm_auto_seen.txt && continue; echo $k >> tmp/asm_auto_seen.txt; s=${k%_*}
  { echo "== $(date +%T) $k"; $PY render/lookout.py render/frames/$s | tail -n 1; $PY render/strip.py $s 12 | tail -n 1; rm -f tmp/clip/$s/F_*.exr; $PY render/clip.py $s | grep -v BORDERS; echo "-- $(date +%T) $k ready"; } >> tmp/asm_auto.txt 2>&1 < /dev/null; done
 sleep 5; done
