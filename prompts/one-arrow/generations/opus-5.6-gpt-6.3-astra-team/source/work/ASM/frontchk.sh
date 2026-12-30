#!/bin/bash
# waits for each saved scene (newer than 23:14), renders its check frames
T=$(date -d "today 23:14" +%s)
for x in "$@"; do IFS=: read s f g <<< "$x"; p=render/scenes/$s.blend; [ $s = R01 ] || while [ $(stat -c %Y $p 2>/dev/null || echo 0) -lt $T ]; do sleep 2; done
venv/Scripts/python.exe tools/q.py gpu --prio --gb $g --timeout 600 -- $p --python work/ASM/t_sr.py -- $s $f > tmp/asm_sr_$s.log 2>&1; echo "$(date +%T) $s $f $(grep -c '^SR' tmp/asm_sr_$s.log)" >> tmp/asm_seamrun.txt; done
