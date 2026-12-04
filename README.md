# ProcessWatch

ProcessWatch is a command-line tool that shows what a Linux machine is doing: how busy the CPU is, how much memory and disk are in use, and which processes are responsible. I built it to practise Python, Bash and the basics of Linux operations.

It only reads information. It never starts, stops or kills a process.

## Features

- Shows CPU, memory, disk usage and uptime
- Lists all processes with PID, CPU, memory and status
- Shows the top 5 processes by CPU and by memory
- Checks whether a given process is running
- Warns when CPU, memory or disk usage crosses a limit
- Saves results to a daily CSV report

Built with Python 3, psutil, Pandas and Bash.

## Project structure

```
ProcessWatch/
├── main.py                 command-line options and terminal output
├── system_monitor.py       CPU, memory, disk, uptime and alerts
├── process_monitor.py      process list, top processes, process check
├── report_generator.py     CSV report
├── test_processwatch.py    unit tests
├── scripts/
│   ├── run_monitor.sh      runs the monitor and saves a report
│   └── health_check.sh     quick check of one process
├── config/config.json      process to check and warning limits
├── reports/                CSV reports are saved here
├── requirements.txt
├── README.md
└── INTERVIEW_PREP.md
```

## Setup on Ubuntu or WSL2

On Windows, install Ubuntu from PowerShell if you don't have it, then open it:

```powershell
wsl --install Ubuntu-24.04
wsl -d Ubuntu-24.04
```

The first launch asks you to create a Linux username and password.

Copy the project into your Linux home folder. From WSL2, the Windows C: drive is at `/mnt/c`:

```bash
cp -r /mnt/c/path/to/ProcessWatch ~/
cd ~/ProcessWatch
```

Install the dependencies in a virtual environment:

```bash
sudo apt update
sudo apt install -y python3-venv procps
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

Run `source venv/bin/activate` again whenever you open a new terminal.

## Running it

| Command | What it does |
|---|---|
| `python3 main.py` | System health, top processes and warnings |
| `python3 main.py --report` | Same, and saves a row to the CSV report |
| `python3 main.py --list` | All processes |
| `python3 main.py --check nginx` | Checks one process (exit code 0 if running, 1 if not) |
| `python3 main.py --check` | Same, but asks for the name |
| `python3 -m unittest` | Runs the tests |

Example output, with one `yes` command running to create CPU load:

```
================================
         SYSTEM HEALTH
================================
CPU Usage       : 6.3%
Memory Usage    : 9.3%
Total Memory    : 7.6 GB
Available RAM   : 6.9 GB
Disk Usage      : 0.2%
System Uptime   : 0 days, 0 hours, 2 minutes

================================
          TOP 5 BY CPU
================================
PID     NAME                        CPU %  MEM %  STATUS
462     yes                         108.8    0.0  running
1       systemd                       0.0    0.2  sleeping
...

================================
             CHECKS
================================
[RUNNING] cron process detected.
[OK] CPU, memory and disk are within limits.
```

## Bash scripts

```bash
bash scripts/run_monitor.sh
bash scripts/health_check.sh cron
```

`run_monitor.sh` runs the monitor with `--report` and returns the same exit code as the Python program.

`health_check.sh` uses only Linux commands, not Python. It returns 0 if the process is running, 1 if it is not, and 2 if no name was given.

## Configuration

Edit `config/config.json`:

```json
{
    "process_name": "cron",
    "cpu_threshold": 80,
    "memory_threshold": 85,
    "disk_threshold": 90
}
```

`process_name` is the process checked on every normal run. The thresholds are percentages, and a warning appears when usage goes above them.

## Scheduling with cron

Open your cron table with `crontab -e` and add this line, with your own username, to run every 5 minutes:

```
*/5 * * * * /bin/bash /home/YOUR_USERNAME/ProcessWatch/scripts/run_monitor.sh >> /home/YOUR_USERNAME/ProcessWatch/monitor.log 2>&1
```

Check it with `crontab -l`. On WSL2, cron only runs while the Ubuntu instance is running.

## Known limitations

- Each run is a snapshot taken over about a second, so short spikes between runs are missed.
- A process using several CPU cores can show more than 100% CPU, as in `top`.
- Names are matched partially, so `ssh` also matches `sshd`. `health_check.sh` only sees the first 15 characters of a name.
- A process being present does not prove it is working properly.
- On an idle machine all processes can be at 0% CPU, so the "top CPU process" means little.
- ProcessWatch appears in its own process list.
- Only the root disk (`/`) is checked. On WSL2, the numbers describe the Linux VM, not Windows.
- Warnings are only printed. Nothing is emailed or sent.
