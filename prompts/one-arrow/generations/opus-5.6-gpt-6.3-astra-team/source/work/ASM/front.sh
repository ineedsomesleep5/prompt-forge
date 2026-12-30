#!/bin/bash
GB=9 bash work/ASM/savenow.sh R02 R04 & GB=9 bash work/ASM/savenow.sh R03 R05 & wait
GB=5 bash work/ASM/savenow.sh R06
