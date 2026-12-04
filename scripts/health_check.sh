#!/bin/bash
# Usage: health_check.sh PROCESS_NAME
# Exit codes: 0 = running, 1 = not running, 2 = no process name given

PROCESS_NAME="$1"

if [ -z "$PROCESS_NAME" ]; then
    echo "Usage: $0 PROCESS_NAME"
    exit 2
fi

# Column 15 of vmstat is idle CPU. The second sample shows current usage,
# the first is an average since boot.
CPU_IDLE=$(vmstat 1 2 | tail -1 | awk '{print $15}')
echo "CPU Usage    : $((100 - CPU_IDLE))%"

free -m | awk '/^Mem:/ {printf "Memory Usage : %d MB of %d MB\n", $2 - $7, $2}'

if pgrep -i "$PROCESS_NAME" > /dev/null; then
    echo "[RUNNING] $PROCESS_NAME process detected."
    exit 0
else
    echo "[WARNING] $PROCESS_NAME process is not running."
    exit 1
fi
