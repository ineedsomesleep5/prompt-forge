#!/bin/bash
# grades every new EXR of stills/CAM/rc_exr, then (with "cut") builds stills/CAM/roughcut.mp4
venv/Scripts/python.exe post/grade.py --in-dir stills/CAM/rc_exr --out-dir stills/CAM/rc_png --jobs 4 --missing --set steady=0 2>&1 | tail -1
if [ "$1" == cut ]; then
  rm -f stills/CAM/rc_png/I_*.png; venv/Scripts/python.exe work/CAM/fill.py stills/CAM/rc_png
  if [ -f tmp/stretch_head ]; then for n in $(seq 20 -1 1); do s=$((11 + (n-1)/2)); d=stills/CAM/rc_png; src=$d/F_$(printf %04d $s).png; [ -f $src ] || src=$d/I_$(printf %04d $s).png; rm -f $d/[FI]_$(printf %04d $n).png.t; cp $src tmp/hd_$n.png; done; for n in $(seq 1 20); do rm -f stills/CAM/rc_png/[FI]_$(printf %04d $n).png; mv tmp/hd_$n.png stills/CAM/rc_png/F_$(printf %04d $n).png; done; fi
  venv/Scripts/python.exe post/edit.py --in stills/CAM/rc_png --out stills/CAM/roughcut --preview --holes 2>&1 | tail -4
fi
