import tempfile
import unittest
from pathlib import Path
from unittest.mock import Mock, patch

import pandas as pd
import psutil

import process_monitor
import report_generator
import system_monitor

SAMPLE_PROCESSES = [
    {"pid": 1, "name": "init", "cpu_percent": 0.0, "memory_percent": 0.1, "status": "sleeping"},
    {"pid": 2, "name": "compiler", "cpu_percent": 95.0, "memory_percent": 2.0, "status": "running"},
    {"pid": 3, "name": "browser", "cpu_percent": 10.0, "memory_percent": 30.0, "status": "sleeping"},
]
SAMPLE_HEALTH = {"cpu_percent": 91, "memory_percent": 50, "disk_percent": 90}


class ProcessWatchTests(unittest.TestCase):
    def test_system_health_has_real_values(self):
        health = system_monitor.get_system_health()
        self.assertGreater(health["total_memory_gb"], 0)
        self.assertTrue(0 <= health["cpu_percent"] <= 100)

    def test_alert_only_when_above_threshold(self):
        config = {"cpu_threshold": 80, "memory_threshold": 85, "disk_threshold": 90}
        alerts = system_monitor.get_alerts(SAMPLE_HEALTH, config)
        self.assertEqual(alerts, ["CPU usage is high: 91%"])

    def test_process_list_is_not_empty(self):
        self.assertGreater(len(process_monitor.get_processes()), 0)

    def test_top_processes(self):
        top_cpu = process_monitor.get_top_processes(SAMPLE_PROCESSES, "cpu_percent")
        top_memory = process_monitor.get_top_processes(SAMPLE_PROCESSES, "memory_percent")
        self.assertEqual(top_cpu[0]["name"], "compiler")
        self.assertEqual(top_memory[0]["name"], "browser")

    def test_existing_and_missing_process(self):
        process = Mock(pid=-1)
        process.name.return_value = "python3"
        with patch("psutil.process_iter", return_value=[process]):
            self.assertTrue(process_monitor.is_process_running("python"))
            self.assertFalse(process_monitor.is_process_running("nginx"))

    def test_unreadable_processes_are_skipped(self):
        for error in (psutil.NoSuchProcess(123), psutil.AccessDenied(123)):
            process = Mock(pid=123)
            process.name.side_effect = error
            self.assertIsNone(process_monitor.read_process(process))
            with patch("psutil.process_iter", return_value=[process]):
                self.assertFalse(process_monitor.is_process_running("python"))

    def test_report_adds_one_row_per_run(self):
        with tempfile.TemporaryDirectory() as folder:
            report_generator.save_report(SAMPLE_HEALTH, SAMPLE_PROCESSES, Path(folder))
            path = report_generator.save_report(SAMPLE_HEALTH, SAMPLE_PROCESSES, Path(folder))
            report = pd.read_csv(path)
        self.assertEqual(len(report), 2)
        self.assertEqual(report["top_cpu_process"][0], "compiler")


if __name__ == "__main__":
    unittest.main()
