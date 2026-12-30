#!/bin/bash
# full encode into tmp/edit/F*, with a list of the pictures before and after
ls -l --time-style=full-iso render/graded | awk '{print $5,$6,$7,$9}' > tmp/edit/before.txt
s=$(date +%s); venv/Scripts/python.exe post/edit.py --in render/graded --out tmp/edit/F > tmp/edit/f.log 2>&1; echo "rc $? $(( $(date +%s)-s )) s" >> tmp/edit/f.log
ls -l --time-style=full-iso render/graded | awk '{print $5,$6,$7,$9}' > tmp/edit/after.txt; cmp tmp/edit/before.txt tmp/edit/after.txt && echo "pictures unchanged during the encode" >> tmp/edit/f.log
cat tmp/edit/f.log; ls -la tmp/edit/F*
