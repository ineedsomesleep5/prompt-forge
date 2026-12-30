#!/bin/bash
# new cloth: threads -> mesh -> fire -> shaft -> scraps
PY=venv/Scripts/python.exe
$PY tools/q.py run --gpu --gb 3 --timeout 600 -- $PY work/FIRE/cloth.py > tmp/fire_cloth.log 2>&1 || { echo cloth failed; exit 1; }
$PY tools/q.py run --gb 3 --timeout 300 -- $PY work/FIRE/cloth_mesh.py > tmp/fire_mesh.log 2>&1 || { echo mesh failed; exit 1; }
[ "$1" = "cloth" ] && exit 0
$PY work/FIRE/burst.py > tmp/fire_burst.log 2>&1
$PY tools/q.py run --gpu --gb 7 --timeout 700 -- $PY work/FIRE/banner.py ${1:-1.1} --frames 300-524 --w 1920 > tmp/fire_banner.log 2>&1
echo done; date
