#!/bin/bash
# $1 = flags|sashi  $2 = ids
venv/Scripts/python.exe tools/q.py cpu -- --python work/ARMY/props.py -- $1 $2 2>&1 | grep -v "^Q: \|Blender\|^$" | tail -12
