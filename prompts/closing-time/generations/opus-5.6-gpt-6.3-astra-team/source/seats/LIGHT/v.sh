# v.sh tag "frames" "airframes" [extra var.py args]: one GPU turn, then a graded sheet
cd "{{FOLDER}}"; PY={{PYTHON}}; T=$1; F=$2; A=$3; shift 3
$PY -m py_compile common/power.py common/rig.py common/air_pre.py common/grade.py seats/LIGHT/var.py seats/LIGHT/tune.py || exit 1
rm -f seats/LIGHT/test/$T/*.exr; $PY tools/bl.py script LIGHT seats/LIGHT/test/${BF:-world}.blend seats/LIGHT/var.py -- out=seats/LIGHT/test/$T frames=$F ${A:+air=$A} pct=${P:-50} samples=${S:-64} retune=${RT:-1} "$@" 2>&1 | grep -E "^VAR|^AIR|rror|LIGHT:"
$PY seats/LIGHT/vsheet.py seats/LIGHT/test/$T.jpg ${COLS:-2} seats/LIGHT/test/$T 1920; echo SHEET $T
