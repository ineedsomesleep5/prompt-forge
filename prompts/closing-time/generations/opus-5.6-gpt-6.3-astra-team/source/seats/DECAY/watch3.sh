# ends when frames/final f0865-0867 are byte for byte the F test frames, or on a director note
m=$(grep -c "[0-9] DIRECTOR" board/mail/DECAY.md)
while :; do ok=1; for n in 0865 0866 0867; do cmp -s frames/final/f$n.png board/render_tests/joins/F_tail/f$n.png || ok=0; done; [ $ok = 1 ] && { echo SWAPPED; exit; }; [ "$(grep -c "[0-9] DIRECTOR" board/mail/DECAY.md)" -gt $m ] && { echo MAIL; grep "[0-9] DIRECTOR" board/mail/DECAY.md | tail -1 | cut -c1-900; exit; }; sleep 10; done
