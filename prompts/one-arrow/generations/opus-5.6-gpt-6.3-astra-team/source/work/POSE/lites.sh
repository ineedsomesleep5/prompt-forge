#!/bin/bash
# lites.sh q PART.. : rebuild light parts for both sides, 4 lanes
cd "$(dirname "$0")/../.."; q=$1; shift; J=(); for p in "$@"; do J+=("$p A" "$p B"); done
lane() { for ((i=$1;i<${#J[@]};i+=4)); do set -- $1 ${J[i]}; venv/Scripts/python.exe tools/q.py cpu --timeout 100 -- --python work/POSE/lite.py -- $2 $3 $q > tmp/POSE_lite_$2_$3_$q.txt 2>&1; done; }
for k in 0 1 2 3; do lane $k & done; wait; for j in "${J[@]}"; do set -- $j; grep -hE "LITE|Error|line [0-9]" tmp/POSE_lite_$1_$2_$q.txt | cut -c1-330; done; date +%H:%M:%S
