#!/bin/bash
# rcut.sh NAME SCALE SPP STEP : rough cut of the whole film, sections in parallel
export N=$1 SC=$2 SP=$3 ST=$4; mkdir -p stills/CAM/$N
one() { timeout 1500 venv/Scripts/python.exe tools/q.py gpu --prio --timeout 1400 -- --python work/CAM/rough.py -- --range $1 --step $ST --scale $SC --spp $SP --without $2 --live $3 --out stills/CAM/$N $4 $5 > tmp/cam_rc_$1.log 2>&1; echo "$1 $(grep 'ROUGH' tmp/cam_rc_$1.log) $(grep 'Q:' tmp/cam_rc_$1.log) $(grep -c 'FAILED' tmp/cam_rc_$1.log)"; }
export -f one
printf '%s\n' "${@:5}" | xargs -P 2 -L 1 bash -c 'one $0 $1 $2 $3 $4'
