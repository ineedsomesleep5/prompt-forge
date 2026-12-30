#!/bin/bash
for x in "$@"; do s=${x%%:*}; f=${x##*:}; venv/Scripts/python.exe tools/q.py gpu --prio --gb 11 --timeout 300 -- render/scenes/$s.blend --python work/ASM/t_sr.py -- $s $f > tmp/asm_sr_$s.log 2>&1; echo "$(date +%T) $s $f" >> tmp/asm_seamrun.txt; done
