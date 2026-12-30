# v.sh <blend> <outname> <views> [args]   one GPU turn, log in work/<outname>.log
cd "{{FOLDER}}/seats/TABLE"; b=$1; o=$2; v=$3; shift 3
{{PYTHON}} ../../tools/bl.py script TABLE $b albedo.py -- out="{{FOLDER}}/seats/TABLE/work/$o" views=$v "$@" 2>&1 | grep -E "^VIEW|Error|error|line [0-9]|SAVED|Traceback" | grep -v HIPEW | head -30
