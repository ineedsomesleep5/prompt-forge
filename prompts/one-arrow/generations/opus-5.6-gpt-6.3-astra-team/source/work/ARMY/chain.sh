#!/bin/bash
# waits until every man is newer than log/start, then meta, layout, merge
for k in $(seq 1 120); do n=$(find work/ARMY/data -name 'sol_*.blend' -newer work/ARMY/log/start | wc -l); [ "$n" -ge 68 ] && break; sleep 5; done
echo "new men $n $(date +%H:%M:%S)"; bash work/ARMY/go.sh | grep -v "corridor\|pass"; echo "stage ready $(date +%H:%M:%S)"
