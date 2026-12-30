#!/bin/bash
# lanes.sh "job|job|job" ... : every argument is one lane of short jobs, lanes run at the same time (the queue allows 4)
for lane in "$@"; do ( IFS='|'; for j in $lane; do case $j in flags*|sashi*) IFS=' ' read k ids <<< "$j"; bash work/ARMY/run_flags.sh $k $ids;; *) bash work/ARMY/run_sol.sh "$j";; esac; done ) > "work/ARMY/log/$(echo "$lane" | tr -c 'A-Za-z0-9' '_' | cut -c1-24).log" 2>&1 & done; wait
