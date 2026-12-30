#!/bin/bash
# go.sh NAME SCALE SPP frames|a-b/step [extra]   background-safe film render with short output + sheet
n=$1; sc=$2; sp=$3; fr=$4; shift 4; rm -f stills/CAM/$n/*.png; if [[ $fr == *-* ]]; then a="--range ${fr%/*} --step ${fr#*/}"; else a="--frames $fr"; fi
venv/Scripts/python.exe tools/q.py gpu --timeout 500 ${GB:+--gb $GB} -- --python core/film.py -- $a --scale $sc --spp $sp --out stills/CAM/$n "$@" > tmp/cam_$n.log 2>&1
grep -h "Q: \|FAILED\|BUILD" tmp/cam_$n.log | cut -c1-420; venv/Scripts/python.exe work/CAM/sheet.py stills/CAM/$n.jpg 480 4 "stills/CAM/$n/F_0*.png"
