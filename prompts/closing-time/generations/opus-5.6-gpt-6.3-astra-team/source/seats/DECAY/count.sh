cd "{{FOLDER}}"; B="{{PYTHON}} tools/bl.py build DECAY seats/DECAY/test/stage.blend"
$B seats/DECAY/vis.py > seats/DECAY/test/vis.log 2>&1
for i in 0 1 2; do $B seats/DECAY/vis2.py -- $i 3 > seats/DECAY/test/vis2_$i.log 2>&1 & done; wait
grep -h "time is up" seats/DECAY/test/vis2_?.log; {{PYTHON}} seats/DECAY/details_md.py | cut -c1-900 | grep -E "^\| (24|26|28|30)-|under|never"; echo COUNT DONE
