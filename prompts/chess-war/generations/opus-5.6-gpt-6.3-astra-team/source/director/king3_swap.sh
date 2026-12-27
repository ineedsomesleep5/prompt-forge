#!/bin/bash
# puts king version 3 into the film. Version 2 and the frames A-B (default 1543-1712) are kept in director/work/old_king2. The gate plates 1471-1500 stay (same picture in version 3).
R="{{FOLDER}}"; cd "$R" || exit 1; O=director/work/old_king2; A=${1:-1543}; B=${2:-1712}; mkdir -p $O/frames
[ -s director/work/king3/king.blend ] || { echo "no packed version 3"; exit 1; }
[ -e $O/king.blend ] && { echo "already swapped"; exit 1; }
mv final/king.blend $O/king.blend && mv director/work/king3/king.blend final/king.blend || exit 1
for f in $(seq $A $B); do p=final/frames/f_$f.png; [ -f $p ] && mv $p $O/frames/; done
ls -la final/king.blend; ls $O/frames | wc -l; node director/final_render.mjs --dry
