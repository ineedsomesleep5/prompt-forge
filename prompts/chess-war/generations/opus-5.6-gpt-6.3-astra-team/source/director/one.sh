#!/bin/bash
# Pack and check several worlds in ONE queue turn:  node {{GPU_QUEUE}} --name chess-a -- "C:/Program Files/Git/bin/bash.exe" "{{FOLDER}}/director/one.sh" <world>:<pack|check>:<frames|none>:<plates|noplates>[:spp[:size]] ...
# pack = freeze.py worlds/<w>/<w>.blend -> final/<w>.blend first; check = only pictures from final/<w>.blend. Pictures go to director/work/verify/<w>. Does NOT touch ready.txt.
R="{{FOLDER}}"; cd "$R" || exit 1; B="{{BLENDER}}"
declare -A E=([pawn]=121 [knight]=391 [rook]=661 [bishop]=901 [queen]=1171 [king]=1471)
for j in "$@"; do IFS=: read -r W M F P S Z <<< "$j"; V="$R/director/work/verify/$W"; mkdir -p "$V"
  if [ "$M" = pack ]; then "$B" -b --factory-startup --threads 8 --python director/freeze.py -- $W > director/work/freeze_$W.log 2>&1; c=$?
    grep -E "FREEZE|PROBLEM|WARN|rror" director/work/freeze_$W.log; [ $c -ne 0 ] && { echo "FREEZE FAILED $W exit $c"; continue; }; fi
  r() { "$B" -b --factory-startup --threads 8 --python-exit-code 1 --python shared/run.py -- --world $W --blend "$R/final/$W.blend" --res-pct 100 --size ${Z:-1080x1350} --outdir "$V" "$@" 2>&1 | tee -a director/work/one_$W.log | grep -E "^FRAME|SUMMARY|rror|FAILED"; }
  [ "$F" = none ] || r --frames $F --spp ${S:-96} --threshold 0.015
  e=${E[$W]}; [ "$P" = plates ] && r --plates --frames $e,$((e+15)),$((e+29)) --spp 96
  echo "CHECK DONE $W"; done
