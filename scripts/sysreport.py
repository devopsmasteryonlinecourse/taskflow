#!/usr/bin/env python3
"""sysreport.py - collect disk, memory and top-process data and write a JSON report.
 
Usage:  sysreport.py [--output FILE] [--top N]
Output: /var/log/taskflow/sysreport.json by default; progress is logged to the
        screen and to /var/log/taskflow/sysreport.log
Exit:   0 report complete, 1 report written but a section failed,
        2 report could not be written
"""
 
import argparse
import json
import logging
import shutil
import socket
import subprocess  # nosec B404 - runs fixed commands only
import sys
from datetime import datetime, timezone
from pathlib import Path
 
LOG_DIR = Path("/var/log/taskflow")
log = logging.getLogger("sysreport")
 
 
def run(command):
    """Run a command and return its output; raise FileNotFoundError if it is missing."""
    if shutil.which(command[0]) is None:
        raise FileNotFoundError(f"command not found: {command[0]}")
    result = subprocess.run(command, capture_output=True, text=True, check=True)  # nosec B603
    return result.stdout
 
 
def disk_usage(path="/"):
    usage = shutil.disk_usage(path)
    return {
        "path": path,
        "total_gb": round(usage.total / 1024**3, 1),
        "used_gb": round(usage.used / 1024**3, 1),
        "used_percent": round(usage.used / usage.total * 100, 1),
    }
 
 
def memory():
    values = {}
    for line in Path("/proc/meminfo").read_text().splitlines():
        key, value = line.split(":", 1)
        values[key] = int(value.split()[0])  # kB
    total, available = values["MemTotal"], values["MemAvailable"]
    return {
        "total_mb": total // 1024,
        "available_mb": available // 1024,
        "used_percent": round((total - available) / total * 100, 1),
    }
 
 
def top_processes(count):
    output = run(["ps", "-eo", "pid,user,%cpu,%mem,comm", "--sort=-%cpu", "--no-headers"])
    processes = []
    for line in output.splitlines()[:count]:
        pid, user, cpu, mem, command = line.split(None, 4)
        processes.append(
            {"pid": int(pid), "user": user, "cpu_percent": float(cpu),
             "mem_percent": float(mem), "command": command}
        )
    return processes



def setup_logging():
    handlers = [logging.StreamHandler()]
    try:
        handlers.append(logging.FileHandler(LOG_DIR / "sysreport.log"))
    except OSError as exc:
        print(f"Logging to screen only: {exc}", file=sys.stderr)
    logging.basicConfig(
        level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s", handlers=handlers
    )
 
 
def main(argv=None):
    parser = argparse.ArgumentParser(description="Write a JSON system report.")
    parser.add_argument("--output", type=Path, default=LOG_DIR / "sysreport.json")
    parser.add_argument("--top", type=int, default=5, help="number of processes to list")
    args = parser.parse_args(argv)
    setup_logging()
 
    report = {
        "hostname": socket.gethostname(),
        "generated_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
    }
    errors = []
    sections = {
        "disk": disk_usage,
        "memory": memory,
        "top_processes": lambda: top_processes(args.top),
    }
    for name, collect in sections.items():
        log.info("Collecting %s", name)
        try:
            report[name] = collect()
        except (OSError, subprocess.CalledProcessError, KeyError, ValueError) as exc:
            log.error("Could not collect %s: %s", name, exc)
            report[name] = None
            errors.append(f"{name}: {exc}")
    report["errors"] = errors
 
    try:
        args.output.write_text(json.dumps(report, indent=2) + "\n")
    except OSError as exc:
        log.error("Could not write %s: %s", args.output, exc)
        return 2
 
    log.info("Report written to %s with %d error(s)", args.output, len(errors))
    return 1 if errors else 0
 
 
if __name__ == "__main__":
    sys.exit(main())
