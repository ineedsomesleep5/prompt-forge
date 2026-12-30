#!/bin/bash
# fr.sh TAG FRAMES ONLY [more args] : graded stills in the background, log tmp/WORLD/TAG.log
t=$1; f=$2; o=$3; shift 3; rm -f tmp/WORLD/$t.log
nohup venv/Scripts/python.exe tools/q.py gpu --timeout 280 -- --python core/film.py -- --frames $f --only $o --grade --out stills/WORLD --tag $t "$@" > tmp/WORLD/$t.log 2>&1 &
