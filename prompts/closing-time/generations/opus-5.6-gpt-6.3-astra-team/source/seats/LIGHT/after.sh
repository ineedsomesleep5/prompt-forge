# after.sh logfile marker -- command...: waits until marker is in logfile (at most 25 min), then runs the command. Keeps this seat at one Blender at a time
L=$1; M=$2; shift 3; n=0; while ! grep -q "$M" "$L" 2>/dev/null; do sleep 2; n=$((n+1)); [ $n -gt 750 ] && exit 1; done; exec "$@"
