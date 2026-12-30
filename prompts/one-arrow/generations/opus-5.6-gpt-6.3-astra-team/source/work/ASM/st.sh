#!/bin/bash
# short state of the night
date +%T; for f in tmp/locks/wait-* tmp/locks/own-gpu* tmp/locks/own-scene*; do [ -e "$f" ] && echo "$f $(cat $f)"; done | sed 's/tmp.locks.//'
tail -n 2 tmp/asm_farm.log; for s in R01 R07 R08 R09 R10 R02 R06 R05 R03 R04; do n=$(ls render/frames/$s/*.exr 2>/dev/null | wc -l); [ $n -gt 0 ] && echo -n "$s $n  "; done; echo
tail -n 2 tmp/asm_seamrun.txt
powershell -NoProfile -c "\$o=Get-CimInstance Win32_OperatingSystem; 'free commit GB {0:n0} free ram {1:n0} disk {2:n0}' -f (\$o.FreeVirtualMemory/1MB),(\$o.FreePhysicalMemory/1MB),((Get-PSDrive C).Free/1GB)"
venv/Scripts/python.exe work/ASM/mail.py | tail -n ${1:-14}
