venv/Scripts/python.exe work/ASM/twin.py R04:370,371,372,373
until grep -q "^Q:" tmp/asm_open_R01.log 2>/dev/null; do sleep 2; done
venv/Scripts/python.exe work/ASM/twin.py R01:60,61,62,63 R07:600,601,602,603,604,605,606,607,608,609,610,611,612,613
venv/Scripts/python.exe work/ASM/twin.py R01:60,61,62
venv/Scripts/python.exe work/ASM/twin.py R07:600,601,602,603,604,605
