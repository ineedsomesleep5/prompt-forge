# b.sh tag frames air: rebuild the world from the newest seat files, then one GPU turn
cd "{{FOLDER}}"; PY={{PYTHON}}; $PY -m py_compile common/power.py common/rig.py || exit 1
$PY tools/bl.py build LIGHT seats/LIGHT/world.py 2>&1 | grep -E "ADD|SKIP|LIGHT:|rror|line |kept|SAVED|LAMPS"; RT=0 bash seats/LIGHT/v.sh "$@"
