#!/bin/bash
# packs worlds/king/king.blend into director/work/king3 (final/king.blend stays untouched) and renders check frames. Run through turn.mjs, queue chess-a.
R="{{FOLDER}}"; cd "$R" || exit 1; B="{{BLENDER}}"; S="$R/director/work/king3"; V="$R/director/work/verify/king3"; mkdir -p "$S" "$V"
FREEZE_DIR="$S" "$B" -b --factory-startup --threads 8 --python director/freeze.py -- king > director/work/freeze_king3.log 2>&1; c=$?
grep -E "FREEZE|PROBLEM|WARN|rror" director/work/freeze_king3.log; [ $c -ne 0 ] && { echo "FREEZE FAILED $c"; exit 1; }
"$B" -b --factory-startup --threads 8 --python-exit-code 1 --python shared/run.py -- --world king --blend "$S/king.blend" --res-pct 100 --size 1440x1800 --outdir "$V" --frames ${1:-1530,1542,1543,1552,1580,1625,1665,1690,1694,1697,1700,1704,1708,1712,1713,1745} --spp 64 --threshold 0.015 2>&1 | tee director/work/one_king3.log | grep -E "^FRAME|SUMMARY|rror|FAILED"
echo "KING3 DONE"
