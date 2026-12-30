#!/bin/bash
# rt.sh <outname> <frames> [extra args...]  -> tests/<outname>/fNNNN.png + sheet
cd "{{FOLDER}}/seats/SHELL"; O=$1; F=$2; shift 2; D="{{FOLDER}}/seats/SHELL"
{{PYTHON}} ../../tools/bl.py render SHELL "$D/out/${BLEND:-shell.blend}" frames=$F "out=$D/tests/$O" force=1 "pre=$D/${PRE:-pre_real.py}" "$@" 2>&1 | grep -E "^FRAME|rror|DONE|ADDED|Traceback|line " | grep -v HIPEW | head -40
{{PYTHON}} sheet.py tests/$O.jpg $(for f in ${F//,/ }; do printf "tests/$O/f%04d.png " $f; done)
