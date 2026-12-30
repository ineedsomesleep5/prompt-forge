# wait_new.sh <seconds> <HH:MM> <frame...> : returns when one of the frames is newer than the given time today
t=$1; ref=$(date -d "$2" +%s); shift 2; e=$((SECONDS+t)); while [ $SECONDS -lt $e ]; do for n in "$@"; do [ "$(stat -c %Y frames/final/f$n.png 2>/dev/null || echo 0)" -gt $ref ] && { echo "NEW f$n"; break 2; }; done; sleep 3; done
date; tail -n 3 board/mail/DECAY.md | cut -c1-600
