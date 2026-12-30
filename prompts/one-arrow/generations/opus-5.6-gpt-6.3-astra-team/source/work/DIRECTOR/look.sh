#!/bin/bash
# look.sh out.jpg cols W H SECTION f1 f2 ...  : grade finished farm frames and make a sheet
O=$1; C=$2; W=$3; H=$4; S=$5; shift 5; N=""; I=""; P=""
for f in "$@"; do n=$(printf %04d $f); [ -f render/frames/$S/$n.exr ] || { echo missing $n; continue; }; N="$N,$f"; I="$I render/frames/$S/$n.exr"; P="$P work/DIRECTOR/fin/$n.png"; done
venv/Scripts/python.exe post/grade.py --frames ${N:1} --in $I --out $P --jobs 4 | tail -1
venv/Scripts/python.exe work/DIRECTOR/sheet.py $O $C $W $H $P
