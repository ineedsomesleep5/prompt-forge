# wait.sh <seconds> <frame> [frame ...] : returns when one of the frames exists, or after <seconds>
t=$1; shift; e=$((SECONDS+t)); while [ $SECONDS -lt $e ]; do for n in "$@"; do [ -f frames/final/f$n.png ] && { sleep 2; break 2; }; done; sleep 4; done
date; ls frames/final | sed 's/f0*//;s/.png//' | sort -n | awk 'NR==1{s=p=$1;next}$1==p+1{p=$1;next}{printf "%s-%s ",s,p;s=p=$1}END{print s"-"p}'
