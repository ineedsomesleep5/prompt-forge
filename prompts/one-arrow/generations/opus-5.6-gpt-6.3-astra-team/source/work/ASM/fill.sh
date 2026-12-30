#!/bin/bash
GB=5 bash work/ASM/savenow.sh R06 & GB=9 bash work/ASM/savenow.sh R02 & wait
T0=1 ; for x in R06:483,554,508:11 R02:118,165:28; do IFS=: read s f g <<< "$x"; venv/Scripts/python.exe tools/q.py gpu --prio --gb $g --timeout 600 -- render/scenes/$s.blend --python work/ASM/t_sr.py -- $s $f > tmp/asm_sr_$s.log 2>&1; echo "$(date +%T) FILL $s $f $(grep -c '^SR' tmp/asm_sr_$s.log)" >> tmp/asm_seamrun.txt; done
