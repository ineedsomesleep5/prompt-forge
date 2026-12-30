#!/bin/bash
# wait.sh LOG SECONDS : wait until the log has a "Q: waited" line
for i in $(seq 1 $2); do grep -q "Q: waited" "$1" 2>/dev/null && break; sleep 1; done; grep -vE "does not exist|HIPEW|Deprec|Saved:" "$1" | grep -E "Error|WARN|STILL|VIEW|STATS|BUILD|SNOW|Q:|line [0-9]|FAILED|COST biggest" | cut -c1-330
