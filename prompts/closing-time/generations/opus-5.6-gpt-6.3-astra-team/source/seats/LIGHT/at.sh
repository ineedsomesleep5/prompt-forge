# at.sh HH:MM command...: waits until that time (local, same night), then runs the command. For the "one launch per 10 minutes" rule during the preview
T=$(date -d "$1" +%s); shift; while [ $(date +%s) -lt $T ]; do sleep 2; done; exec "$@"
