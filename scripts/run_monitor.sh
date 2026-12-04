#!/bin/bash
# Runs ProcessWatch and saves a CSV report.

# cron starts in the home directory, so move to the project folder first.
cd "$(dirname "$0")/.." || exit 1

PYTHON="venv/bin/python"
if [ ! -x "$PYTHON" ]; then
    PYTHON="python3"
fi

echo "Starting ProcessWatch at $(date)"
"$PYTHON" main.py --report
STATUS=$?

if [ "$STATUS" -eq 0 ]; then
    echo "[OK] Monitoring completed."
else
    echo "[ERROR] Monitoring failed with exit code $STATUS."
fi

exit "$STATUS"
