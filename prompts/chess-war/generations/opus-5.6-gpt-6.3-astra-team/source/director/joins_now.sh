# renders the frames around the loop and every gate first (they are final frames, the lanes skip them later):  bash director/joins_now.sh king:1797-1800 board:1-4 ...
R="{{FOLDER}}"; export CW_FINAL_ROOT="$R/final"
for j in "$@"; do w=${j%%:*}; r=${j#*:}
  node "$R/shared/r.mjs" $w --queue chess-a --blend "$R/final/$w.blend" --final --size 1440x1800 --resume --max-min 25 --range $r --outdir "$R/final/frames" 2>&1 | grep -E "FRAME|SUMMARY|rror|exit" | cut -c1-170
done; echo JOINS DONE
