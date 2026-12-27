#!/bin/bash
# puts king version 2 into the film. The old king, its plates and the frames 1499-1542 are kept in director/work/old_king.
R="{{FOLDER}}"; cd "$R" || exit 1; O=director/work/old_king; mkdir -p $O/plates $O/frames
[ -s director/work/king2/king.blend ] || { echo "no packed version 2"; exit 1; }
mv final/king.blend $O/king.blend && mv director/work/king2/king.blend final/king.blend || exit 1
mv final/plates/king/* $O/plates/
for f in $(seq 1471 1542); do p=final/frames/f_$f.png; [ -f $p ] && mv $p $O/frames/; done
echo '[]' > final/hold.json; ls -la final/king.blend; ls final/plates/king | wc -l; ls $O/plates | wc -l; ls $O/frames | wc -l; node director/final_render.mjs --dry
