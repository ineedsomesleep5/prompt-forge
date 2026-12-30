# ends when f0421 or f0865 is replaced, or when the director writes to DECAY
r=$(date -d "01:16:30" +%s); m=$(grep -c DIRECTOR board/mail/DECAY.md)
while :; do for n in 0421 0865; do [ "$(stat -c %Y frames/final/f$n.png 2>/dev/null || echo 0)" -gt $r ] && { echo "NEW f$n"; exit; }; done; [ "$(grep -c DIRECTOR board/mail/DECAY.md)" -gt $m ] && { echo "MAIL"; grep DIRECTOR board/mail/DECAY.md | tail -1 | cut -c1-900; exit; }; sleep 10; done
