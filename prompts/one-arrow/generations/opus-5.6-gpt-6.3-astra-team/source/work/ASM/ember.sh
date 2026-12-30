#!/bin/bash
GB=5 bash work/ASM/savenow.sh R06 R08 & GB=5 bash work/ASM/savenow.sh R07 R09 & wait
for x in R06:483,554:11 R07:554,625:11 R08:625,697:11 R09:697,759:11; do IFS=: read s f g <<< "$x"; venv/Scripts/python.exe tools/q.py gpu --prio --gb $g --timeout 600 -- render/scenes/$s.blend --python work/ASM/t_sr.py -- $s $f > tmp/asm_sr_$s.log 2>&1; echo "$(date +%T) EMBER $s $f $(grep -c '^SR' tmp/asm_sr_$s.log)" >> tmp/asm_seamrun.txt; done
