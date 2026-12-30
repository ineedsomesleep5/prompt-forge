#!/bin/bash
# after a camera change: all flame sets again, two at a time
b() { for s in "$@"; do venv/Scripts/python.exe tools/q.py run --gpu --timeout 900 -- venv/Scripts/python.exe work/FIRE/bake.py $s > tmp/fire_bake_$s.log 2>&1; grep "brightest\|done\|Error\|exit" tmp/fire_bake_$s.log; done; }
(b GREAT LOGS LOGS2 STAKES; b TORCH) & (bash work/FIRE/bakeB5.sh 1.1; b CART HOUSE HOUSE_S) & wait
echo ALL DONE; date
