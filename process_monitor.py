import os
import time

import psutil


def read_process(process):
    """Return the details of one process, or None if it cannot be read."""
    try:
        return {
            "pid": process.pid,
            "name": process.name(),
            "cpu_percent": process.cpu_percent(),
            "memory_percent": process.memory_percent(),
            "status": process.status(),
        }
    except (psutil.NoSuchProcess, psutil.AccessDenied):
        return None


def get_processes():
    running = list(psutil.process_iter())

    # psutil compares CPU time between two calls, so the first reading is
    # always 0. Read once, wait a second, then read the real values.
    for process in running:
        read_process(process)
    time.sleep(1)

    processes = []
    for process in running:
        details = read_process(process)
        if details is not None:
            processes.append(details)
    return processes


def get_top_processes(processes, field, count=5):
    return sorted(processes, key=lambda process: process[field], reverse=True)[:count]


def is_process_running(name):
    for process in psutil.process_iter():
        # Skip ourselves, otherwise checking "python" would always succeed.
        if process.pid == os.getpid():
            continue
        try:
            if name.lower() in process.name().lower():
                return True
        except (psutil.NoSuchProcess, psutil.AccessDenied):
            continue
    return False
