#!/bin/bash
# everything after the men are built: meta, layout, merge into work/ARMY/stage
export ARMY_STAGE=1
venv/Scripts/python.exe work/ARMY/meta.py && venv/Scripts/python.exe work/ARMY/layout.py > work/ARMY/layout.log 2>&1; grep "corridor\|!!\|^B \|Error\|line \|pass x\|level 0" work/ARMY/layout.log | cut -c1-160
venv/Scripts/python.exe tools/q.py cpu -- --python work/ARMY/merge.py 2>&1 | grep "Error\|error\|line \|level\|late\|soldiers" | grep -v HIP
