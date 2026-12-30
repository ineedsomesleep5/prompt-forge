#!/bin/bash
# far.sh : light far versions of all men, 4 parallel lanes -> publish/F_FAR_0..3.blend (linked by core/fighters.py). Run after every rebuild that changes a pose.
cd "$(dirname "$0")/../.."; A=(cross1 cut1 guard1 kick1 thrown1 cross2 thrust1 parry1 smash1 kneel1 grap1 grap2 stagger1 guard2 fallen1 thrust2 parry2 charge1 cut2 crawl1 run1)
for k in ${@:-0 1 2 3}; do L=(); for ((i=k;i<${#A[@]};i+=4)); do L+=("${A[i]}"); done; (rm -f tmp/POSE_far_$k.blend; venv/Scripts/python.exe tools/q.py cpu --gb 1.8 --timeout 170 -- --python work/POSE/far.py -- part $k "${L[@]}" > tmp/POSE_farl$k.txt 2>&1; [ -s tmp/POSE_far_$k.blend ] && grep -c '^FAR' tmp/POSE_farl$k.txt && cp tmp/POSE_far_$k.blend publish/F_FAR_$k.tmp && mv -f publish/F_FAR_$k.tmp publish/F_FAR_$k.blend) & done; wait
grep -hE "^FAR|Error|line [0-9]|Q:" tmp/POSE_farl?.txt | cut -c1-160; ls -la publish/F_FAR_*.blend; echo FARDONE $(date +%H:%M:%S)
