#!/bin/bash
# all.sh : build every dressed man in 4 parallel lanes (cpu queue).  all.sh NAME.. = only these
cd "$(dirname "$0")/../.."; A=("$@"); [ ${#A[@]} = 0 ] && A=(cross1 cut1 guard1 kick1 thrown1 cross2 thrust1 parry1 smash1 kneel1 grap1 grap2 stagger1 guard2 fallen1 thrust2 parry2 charge1 cut2 crawl1 run1)
for k in 0 1 2 3; do L=(); for ((i=k;i<${#A[@]};i+=4)); do L+=("${A[i]}"); done; [ ${#L[@]} = 0 ] && continue; venv/Scripts/python.exe tools/q.py cpu --gb 1.8 --timeout 170 -- --python work/POSE/dress.py -- build "${L[@]}" > tmp/POSE_lane$k.txt 2>&1 & done; wait
grep -hE "DRESSED|Error|line [0-9]|Q:" tmp/POSE_lane[0-3].txt | cut -c1-200; grep -h "^COMPACT" tmp/POSE_lane*.txt | cut -c1-60; du -ch $(ls publish/F_*.blend | grep -v lite) | tail -1; echo ALLBUILT $(date +%H:%M:%S)
