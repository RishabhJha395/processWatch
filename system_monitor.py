import time

import psutil


def get_system_health():
    memory = psutil.virtual_memory()
    disk = psutil.disk_usage("/")
    # An idle machine can be reported as -0.0, so never go below 0.
    cpu_percent = max(0.0, psutil.cpu_percent(interval=1))

    return {
        "cpu_percent": cpu_percent,
        "memory_percent": memory.percent,
        "total_memory_gb": memory.total / 1024 ** 3,
        "available_memory_gb": memory.available / 1024 ** 3,
        "disk_percent": disk.percent,
        "uptime_seconds": time.time() - psutil.boot_time(),
    }


def format_uptime(seconds):
    minutes = int(seconds // 60)
    hours = minutes // 60
    days = hours // 24
    return f"{days} days, {hours % 24} hours, {minutes % 60} minutes"


def get_alerts(health, config):
    alerts = []

    if health["cpu_percent"] > config["cpu_threshold"]:
        alerts.append(f"CPU usage is high: {health['cpu_percent']}%")
    if health["memory_percent"] > config["memory_threshold"]:
        alerts.append(f"Memory usage is high: {health['memory_percent']}%")
    if health["disk_percent"] > config["disk_threshold"]:
        alerts.append(f"Disk usage is high: {health['disk_percent']}%")

    return alerts
