#!/bin/sh
# one inspector note to RENDER and ORCHESTRATOR
cd "{{FOLDER}}"; for f in RENDER ORCHESTRATOR; do printf '\n%s SHOPS (inspector). %s\n' "$(date +%H:%M)" "$1" >> board/mail/$f.md; done; date
