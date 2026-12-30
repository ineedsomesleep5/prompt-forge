#!/bin/bash
# waits until the farm is in a light section (R06-R09), then renders the glove crops; tag $1, frames $2
until tail -n 1 tmp/asm_farm.log | grep -q "starts R0[6-9]"; do sleep 10; done; sleep 30
venv/Scripts/python.exe tools/q.py gpu --prio --gb 28 --timeout 600 -- render/scenes/R01.blend --python work/ASM/t_glove2.py -- R01 $2 $1 .10 > tmp/asm_glove2.log 2>&1
