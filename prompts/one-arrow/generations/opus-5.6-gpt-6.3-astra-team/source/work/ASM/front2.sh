#!/bin/bash
GB=5 bash work/ASM/savenow.sh R10 & GB=9 bash work/ASM/savenow.sh R04 R05 & wait
bash work/ASM/frontchk.sh R04:324,410:28 R05:410,483:24 R10:759,811:11
