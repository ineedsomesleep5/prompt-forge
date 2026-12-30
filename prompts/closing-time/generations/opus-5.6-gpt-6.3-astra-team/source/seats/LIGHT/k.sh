# k.sh tag frames [pct] [samples]: rebuild, render linear key frames, grade them, make a sheet
cd "{{FOLDER}}"; PY={{PYTHON}}; T=$1; F=${2:-1,121,385,793}; P=${3:-50}; S=${4:-48}
[ -z "$NOBUILD" ] && $PY tools/bl.py build LIGHT ${SC:-seats/LIGHT/world.py} 2>&1 | grep -E "LIGHT:|rror|line|GREY|SKIP"
$PY tools/bl.py render LIGHT seats/LIGHT/test/${BF:-world}.blend frames=$F "out=seats/LIGHT/test/$T" pct=$P samples=$S force=1 exr=PIZ $PRE 2>&1 | grep -E "^FRAME|rror:"
[ -n "$AIR" ] && $PY tools/bl.py render LIGHT seats/LIGHT/test/${BF:-world}.blend frames=$AIR "out=seats/LIGHT/test/$T/air" pct=$((P/2)) samples=24 force=1 exr=PIZ pre=common/air_pre.py 2>&1 | grep -E "^FRAME|rror:|AIR"
$PY common/grade.py seats/LIGHT/test/${T}g seats/LIGHT/test/$T/f*.exr
$PY seats/LIGHT/sheet.py seats/LIGHT/test/$T.jpg ${COLS:-2} 960 seats/LIGHT/test/${T}g/f*.png
