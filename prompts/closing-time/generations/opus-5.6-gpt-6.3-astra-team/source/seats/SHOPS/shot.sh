#!/bin/bash
# shot.sh <tag> <args for view.py...>   snapshot, render through the queue, contact sheet test/<tag>.jpg
cd "{{FOLDER}}"; P={{PYTHON}}; t=$1; shift; rm -f seats/SHOPS/test/${t}_*.png
$P seats/SHOPS/snapshot.py && timeout 400 $P tools/bl.py script SHOPS seats/SHOPS/view.py -- "$@" out=$t > seats/SHOPS/test/$t.log 2>&1
grep -v Deprec seats/SHOPS/test/$t.log | grep -i "append\|light:\|setup\|^frame\|error\|  File" | cut -c1-200 | tail -20
ls -tr seats/SHOPS/test/${t}_*.png >/dev/null 2>&1 && $P seats/SHOPS/sheet.py seats/SHOPS/test/$t.jpg 2 $(ls -tr seats/SHOPS/test/${t}_*.png | sed 's/ /\\ /g' | tr '\n' ' '); date
