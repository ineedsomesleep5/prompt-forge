#!/bin/bash
# mot.sh TAG A-B STEP ONLY [more args] : graded motion strip in the background, log tmp/WORLD/TAG.log
t=$1; r=$2; s=$3; o=$4; shift 4; rm -f tmp/WORLD/$t.log
nohup venv/Scripts/python.exe tools/q.py gpu --timeout 280 -- --python core/film.py -- --range $r --step $s --only $o --grade --out stills/WORLD --tag $t "$@" > tmp/WORLD/$t.log 2>&1 &
