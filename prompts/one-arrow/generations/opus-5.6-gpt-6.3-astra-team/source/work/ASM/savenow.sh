#!/bin/bash
# savenow.sh R07 R08 ..  : save sections one after the other, then open each one the way the farm does
for s in "$@"; do r=$(venv/Scripts/python.exe -c "import json;a=json.load(open('core/sections.json'))['$s'];print(f'{a[0]}-{a[1]}')")
venv/Scripts/python.exe tools/q.py scene --prio ${GB:+--gb $GB} --timeout 600 -- --python core/film.py -- --sec $r --save $s > tmp/asm_save_$s.log 2>&1
venv/Scripts/python.exe tools/q.py cpu --prio --gb 5 --timeout 200 -- --python work/ASM/t_open.py -- render/scenes/$s.blend > tmp/asm_open_$s.log 2>&1
{ date +%T; echo $s; grep -ah "SAVED\|HOLES\|NOT SAVED\|MOVERS\|FAILED\|missing" tmp/asm_save_$s.log | cut -c1-220; grep -ah "LIBS\|OPEN" tmp/asm_open_$s.log; } >> tmp/asm_savenow.txt; done
