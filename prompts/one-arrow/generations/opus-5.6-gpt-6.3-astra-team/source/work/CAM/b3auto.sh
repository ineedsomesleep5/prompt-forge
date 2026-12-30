#!/bin/bash
# waits until ARMY's new layout and .blend are live, measures it, then queues the B3 test (f180-232)
for i in $(seq 1 400); do [ core/army_layout.npz -nt work/CAM/b3auto.sh ] && [ publish/ARMY.blend -nt work/CAM/b3auto.sh ] && break; sleep 8; done
echo "live $(date +%H:%M:%S)"; venv/Scripts/python.exe work/CAM/clear2.py core/army_layout.npz 176 236 2>&1 | cut -c1-240 | tail -14
sleep 5; mkdir -p stills/CAM/b3n; bash work/CAM/go.sh b3n .5 24 180,185,190,198,205,209,212,218,225,232 --only WORLD,ARMY,FIRE,ARROW --grade
date +%H:%M:%S
