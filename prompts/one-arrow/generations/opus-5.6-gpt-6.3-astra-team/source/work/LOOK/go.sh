#!/bin/bash
# go.sh TAG FRAMES ONLY [scale] [spp]: one small run through the queue, graded sheet tmp/LOOK/TAG.png when done (log tmp/LOOK/TAG.log)
cd "$(dirname "$0")/../.."
venv/Scripts/python.exe tools/q.py gpu --timeout 400 -- --python core/film.py -- --frames $2 --only $3 --scale ${4:-.5} --spp ${5:-32} --out stills/LOOK --tag $1 --exr > tmp/LOOK/$1.log 2>&1
venv/Scripts/python.exe work/LOOK/sheet.py tmp/LOOK/$1.png $1 $2 >> tmp/LOOK/$1.log 2>&1; echo DONE >> tmp/LOOK/$1.log
