#!/bin/bash
# go2.sh TAG FRAMES ONLY GB [scale] [spp] : like go.sh with my own memory claim; env (LOOK_RAKE=.. LOOK_HEAD=..) passes through
cd "$(dirname "$0")/../.."
venv/Scripts/python.exe tools/q.py gpu --gb $4 --timeout 500 -- --python core/film.py -- --frames $2 --only $3 --scale ${5:-.5} --spp ${6:-32} --out stills/LOOK --tag $1 --exr > tmp/LOOK/$1.log 2>&1
venv/Scripts/python.exe work/LOOK/sheet.py tmp/LOOK/$1.png $1 $2 >> tmp/LOOK/$1.log 2>&1; echo DONE >> tmp/LOOK/$1.log
