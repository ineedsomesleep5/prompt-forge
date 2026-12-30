#!/bin/bash
cd "{{FOLDER}}/seats/SHELL"; {{PYTHON}} ../../tools/bl.py build SHELL "{{FOLDER}}/seats/SHELL/shell.py" "$@" 2>&1 | grep -vE "^Info|^$|[0-9]s$|hash|quit|relative"
