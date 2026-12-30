#!/bin/bash
# wait.sh SEC : up to 112 s, returns early on new mail, farm event or auto event
n=$(ls board/mail | wc -l); a=$(wc -l < tmp/asm_farm.log); b=$(wc -l < tmp/asm_auto.txt)
for i in $(seq 1 ${2:-22}); do sleep 5; [ $(ls board/mail | wc -l) != $n ] && break; [ $(wc -l < tmp/asm_farm.log) != $a ] && break; [ $(wc -l < tmp/asm_auto.txt) != $b ] && break; done
date +%T; tail -n 1 render/log/$1.csv; ls render/frames/$1/*.exr | wc -l; tail -n +$((a+1)) tmp/asm_farm.log; tail -n +$((b+1)) tmp/asm_auto.txt; venv/Scripts/python.exe work/ASM/mail.py | grep -v "no new mail"; df -h . | tail -1 | awk '{print $4}'
