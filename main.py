import argparse
import json
import sys
from pathlib import Path

from process_monitor import get_processes, get_top_processes, is_process_running
from report_generator import save_report
from system_monitor import format_uptime, get_alerts, get_system_health

CONFIG_PATH = Path(__file__).parent / "config" / "config.json"


def load_config():
    try:
        with open(CONFIG_PATH) as config_file:
            return json.load(config_file)
    except (OSError, json.JSONDecodeError) as error:
        print(f"[ERROR] Could not read config.json: {error}")
        sys.exit(1)


def print_heading(title):
    print()
    print("=" * 32)
    print(title.center(32).rstrip())
    print("=" * 32)


def print_health(health):
    print_heading("SYSTEM HEALTH")
    print(f"CPU Usage       : {health['cpu_percent']}%")
    print(f"Memory Usage    : {health['memory_percent']}%")
    print(f"Total Memory    : {health['total_memory_gb']:.1f} GB")
    print(f"Available RAM   : {health['available_memory_gb']:.1f} GB")
    print(f"Disk Usage      : {health['disk_percent']}%")
    print(f"System Uptime   : {format_uptime(health['uptime_seconds'])}")


def print_processes(title, processes):
    print_heading(title)
    print(f"{'PID':<8}{'NAME':<26}{'CPU %':>7}{'MEM %':>7}  STATUS")
    for process in processes:
        print(
            f"{process['pid']:<8}{process['name'][:25]:<26}"
            f"{process['cpu_percent']:>7.1f}{process['memory_percent']:>7.1f}"
            f"  {process['status']}"
        )


def check_process(name):
    if is_process_running(name):
        print(f"[RUNNING] {name} process detected.")
        return True
    print(f"[WARNING] {name} process is not running.")
    return False


def show_overview(config, save_csv):
    health = get_system_health()
    processes = get_processes()

    print_health(health)
    print_processes("TOP 5 BY CPU", get_top_processes(processes, "cpu_percent"))
    print_processes("TOP 5 BY MEMORY", get_top_processes(processes, "memory_percent"))

    print_heading("CHECKS")
    check_process(config["process_name"])
    alerts = get_alerts(health, config)
    for alert in alerts:
        print(f"[WARNING] {alert}")
    if not alerts:
        print("[OK] CPU, memory and disk are within limits.")

    if save_csv:
        print(f"\nReport saved to {save_report(health, processes)}")


def main():
    parser = argparse.ArgumentParser(description="Monitor Linux processes and resources")
    parser.add_argument("--list", action="store_true", help="list all processes")
    parser.add_argument("--check", nargs="?", const="", metavar="NAME",
                        help="check if a process is running (asks if NAME is missing)")
    parser.add_argument("--report", action="store_true",
                        help="show the overview and save it to a CSV report")
    args = parser.parse_args()

    if args.list:
        print_processes("RUNNING PROCESSES", get_processes())
    elif args.check is not None:
        name = args.check or input("Enter process name: ").strip()
        if not name:
            print("[ERROR] No process name given.")
            sys.exit(2)
        if not check_process(name):
            sys.exit(1)
    else:
        show_overview(load_config(), args.report)


if __name__ == "__main__":
    main()
