from datetime import datetime
from pathlib import Path

import pandas as pd

from process_monitor import get_top_processes

REPORTS_DIR = Path(__file__).parent / "reports"


def save_report(health, processes, reports_dir=REPORTS_DIR):
    """Add one row to today's CSV report and return the file path."""
    now = datetime.now()
    row = {
        "timestamp": now.strftime("%Y-%m-%d %H:%M:%S"),
        "cpu_percent": health["cpu_percent"],
        "memory_percent": health["memory_percent"],
        "disk_percent": health["disk_percent"],
        "process_count": len(processes),
        "top_cpu_process": get_top_processes(processes, "cpu_percent")[0]["name"],
        "top_memory_process": get_top_processes(processes, "memory_percent")[0]["name"],
    }

    reports_dir.mkdir(exist_ok=True)
    report_path = reports_dir / f"report_{now.strftime('%Y-%m-%d')}.csv"

    # Only a new file needs the column names.
    is_new_file = not report_path.exists()
    pd.DataFrame([row]).to_csv(report_path, mode="a", header=is_new_file, index=False)
    return report_path
