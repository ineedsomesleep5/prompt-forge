#!/bin/bash
# rf.sh TAG FRAMES [SPP] : caving roof, upper left part of the picture at full size, graded as part of the whole frame -> tmp/fire_TAG.png
T=$1; F=$2; N=${3:-32}
FIRE_FALL=${MODE:-new} venv/Scripts/python.exe tools/q.py gpu --prio --gb 9 --timeout 280 -- --python core/film.py -- --frames $F --only WORLD,FIRE,LOOK --crop ${CROP:-0,0,.6,.45} --scale 1 --spp $N --exr --out stills/FIRE --tag $T > tmp/fire_r_$T.log 2>&1
grep -i "FAIL\|Error\|line \|BUILD \|WARN\|Q:" tmp/fire_r_$T.log | grep -v HIPEW | cut -c1-220
venv/Scripts/python.exe work/FIRE/rf_view.py $T $F ${CROP:-0,0,.6,.45}
date
