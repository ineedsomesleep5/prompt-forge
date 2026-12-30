#!/bin/bash
bash work/ASM/savenow.sh R07 R09 R06 & bash work/ASM/savenow.sh R08 R10 & 
sleep 5; while [ ! -s tmp/asm_open_R07.log ] || ! grep -q LIBS tmp/asm_open_R07.log; do sleep 2; done
wait
bash work/ASM/seamrun.sh R07:554,625 R08:625,697 R09:697,759 R10:759,811 R06:554,484
