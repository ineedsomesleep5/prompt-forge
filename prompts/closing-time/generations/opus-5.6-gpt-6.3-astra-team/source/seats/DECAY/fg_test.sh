# builds two sets side by side in my own test folder: old cut (F..864 | G865..) and new cut (F..867 | G868..), then measures both
cd "{{FOLDER}}"; T=seats/DECAY/test/joins/newcut; mkdir -p $T; P={{PYTHON}}
for n in 0868 0869 0870; do [ -f frames/final/f$n.png ] && cp frames/final/f$n.png $T/; done
for n in 0865 0866 0867; do cp board/render_tests/joins/F_tail/f$n.png $T/; done
echo "OLD CUT"; $P seats/DECAY/join_look.py 865 | cut -c1-150 | head -14; echo "NEW CUT"; $P seats/DECAY/join_look.py 868 $T new | cut -c1-150 | head -20
