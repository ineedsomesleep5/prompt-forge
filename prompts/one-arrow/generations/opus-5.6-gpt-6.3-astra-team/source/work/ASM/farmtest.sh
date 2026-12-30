#!/bin/bash
# Sandbox run of the whole chain: save a tiny section (arrow + light only), approve it, let the farm render 4 frames, check them. Leaves render/ itself alone.
set -e; export FARM_R="$(pwd -W)/work/ASM/farmbox"; rm -rf work/ASM/farmbox; mkdir -p work/ASM/farmbox/scenes
venv/Scripts/python.exe tools/q.py cpu --timeout 60 -- --python core/film.py -- --sec 553-560 --only ARROW,LOOK --save ZTEST | grep -E "SAVED|Error|WARN|Q:"
mv render/scenes/ZTEST.blend work/ASM/farmbox/scenes/R08.blend
echo '{"R08": {"rev": 1, "only": "553-556", "samples": 16, "percent": 25}}' > work/ASM/farmbox/APPROVED.json
echo '{"pause": false, "procs": 1, "order": [], "hold": [], "stop_when_done": true}' > work/ASM/farmbox/farm.json
timeout 80 venv/Scripts/python.exe -u render/farm.py run; venv/Scripts/python.exe render/farm.py check R08; ls -la work/ASM/farmbox/frames/R08; tail -4 work/ASM/farmbox/log/R08_W0.txt
