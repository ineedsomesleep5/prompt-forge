#!/bin/bash
# rebake.sh SET SET .. : one after the other on the gpu queue, then check
PY=venv/Scripts/python.exe
for s in "$@"; do $PY tools/q.py run --gpu --gb 6 --timeout 900 -- $PY work/FIRE/bake.py $s > tmp/fire_bake_$s.log 2>&1; done
for s in "$@"; do $PY work/FIRE/bake.py $s --check 2>&1 | grep CHECK; done; date
