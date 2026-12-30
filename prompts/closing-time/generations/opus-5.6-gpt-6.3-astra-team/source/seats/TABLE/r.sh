# r.sh <blend> <frames> <outname> <view> [pct] [samples] [extra...]
cd "{{FOLDER}}/seats/TABLE"; b=$1; f=$2; o=$3; v=$4; p=${5:-50}; s=${6:-48}; shift 6
{{PYTHON}} ../../tools/bl.py render TABLE $b frames=$f out="{{FOLDER}}/seats/TABLE/work/$o" pct=$p samples=$s pre="{{FOLDER}}/seats/TABLE/rig.py" view=$v force=1 "$@" 2>&1 | grep -E "FRAME|Error|error|line|DONE|DEVICE|wait|Traceback" | head -20
