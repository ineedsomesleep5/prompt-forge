#!/bin/bash
# rs.sh <outname> <frames of ONE section> [args]: renders CAMERA's lean section with my newest shell swapped in
cd "{{FOLDER}}/seats/SHELL"; O=$1; F=$2; shift 2; D="{{FOLDER}}/seats/SHELL"; f=${F%%,*}; f=${f%%-*}
S=H; for q in A:96 B:276 C:420 D:576 E:744 F:864 G:1104; do [ $f -le ${q#*:} ] && { S=${q%:*}; break; }; done
V=$(ls -t ../../master/v*/sec_$S.json | head -1); V=${V%sec_*}; echo "section $V$S"; {{PYTHON}} ../../tools/bl.py render SHELL "{{FOLDER}}/${V#../../}sec_$S.blend" frames=$F "out=$D/tests/$O" force=1 "pre=${PRE:-$D/pre_swap.py}" "$@" 2>&1 | grep -E "^FRAME|rror|DONE|ADDED|Traceback|line " | grep -v HIPEW | head -40
{{PYTHON}} sheet.py tests/$O.jpg $(for f in ${F//,/ }; do printf "tests/$O/f%04d.png " $f; done)
