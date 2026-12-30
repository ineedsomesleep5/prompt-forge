#!/bin/bash
# rebuild soldiers (ids) or one actor
venv/Scripts/python.exe tools/q.py cpu -- --python work/ARMY/soldier.py -- $1 2>&1 | grep "taken out\|Error\|error\|failed\|\] \|^[A-Z]* [0-9]* faces" | grep -v HIP
