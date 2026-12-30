# save + lock + open a list of sections, two chains at once; result in tmp/asm_saves.txt
for x in "$@"; do bash work/ASM/saveall.sh $x; { date +%T; echo $x; grep -h "SAVED\|HOLES\|NOT SAVED\|Error" tmp/asm_save_$x.log | grep -v HIP | cut -c1-200; grep -h "BAD\|LIBS\|PLAY\|^Q:" tmp/asm_open_$x.log | cut -c1-160; } >> tmp/asm_saves.txt; done
