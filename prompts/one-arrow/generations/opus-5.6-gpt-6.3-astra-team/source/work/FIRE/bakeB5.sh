#!/bin/bash
# everything of B5 that depends on the camera
venv/Scripts/python.exe tools/q.py run --gpu --timeout 600 -- venv/Scripts/python.exe work/FIRE/banner.py ${1:-1.1} --frames 300-524 --w 1920 > tmp/fire_banner.log 2>&1
venv/Scripts/python.exe tools/q.py run --gpu --timeout 300 -- venv/Scripts/python.exe work/FIRE/shaft.py 1 --frames 475-512 --w 1280 > tmp/fire_shaft.log 2>&1
venv/Scripts/python.exe work/FIRE/burst.py > tmp/fire_burst.log 2>&1
for l in banner shaft burst; do tail -n 1 tmp/fire_$l.log | cut -c1-120; done; date
