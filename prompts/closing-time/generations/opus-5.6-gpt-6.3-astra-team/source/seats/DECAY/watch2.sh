# ends on the first of: complete F/G test set, new f0421-0423, f0475+f0476, a new line from RENDER or DIRECTOR to DECAY. $1 = things already done, e.g. "fg cd"
r=$(date -d "01:29" +%s); d=" $1 "; m=$(grep -c -E "[0-9] DIRECTOR" board/mail/DECAY.md); nw(){ [ "$(stat -c %Y $1 2>/dev/null || echo 0)" -gt $r ]; }
while :; do
[[ $d != *" fg "* ]] && [ -f board/render_tests/joins/F_tail/f0865.png ] && [ -f board/render_tests/joins/F_tail/f0866.png ] && [ -f board/render_tests/joins/F_tail/f0867.png ] && [ -f frames/final/f0868.png ] && { echo READY fg; exit; }
[[ $d != *" cd "* ]] && nw frames/final/f0421.png && nw frames/final/f0423.png && { echo READY cd; exit; }
[[ $d != *" d475 "* ]] && [ -f frames/final/f0475.png ] && [ -f frames/final/f0476.png ] && { echo READY d475; exit; }
[ "$(grep -c -E "[0-9] DIRECTOR" board/mail/DECAY.md)" -gt $m ] && { echo MAIL; tail -n 3 board/mail/DECAY.md | cut -c1-900; exit; }
sleep 10; done
