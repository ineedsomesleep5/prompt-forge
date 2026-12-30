#!/bin/bash
# sims.sh NAME.. : cloth sims in batches of 4 (each batch ~50 s in the queue)
cd "$(dirname "$0")/../.."; A=("$@"); for ((i=0;i<${#A[@]};i+=4)); do L=(); for n in "${A[@]:i:4}"; do L+=("F_$n:A:5.5"); done; venv/Scripts/python.exe tools/q.py run --timeout 170 -- venv/Scripts/python.exe work/POSE/cloth/multi.py "${L[@]}" 2>&1 | grep -E "exit|Q:" | cut -c1-40; done; echo SIMSDONE $(date +%H:%M:%S)
