"""Write an aggregate snapshot of running macOS app-bundle CPU usage."""
from __future__ import annotations

import argparse
from datetime import datetime, timezone
import os
from pathlib import Path
import platform
import subprocess

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_OUTPUT = ROOT / "reports" / "mac-cpu-usage.md"


def app_cpu_percent(ps_output: str, logical_cpus: int) -> float:
    """Sum current-user app-bundle process CPU percentages, normalized by CPUs."""
    if logical_cpus <= 0:
        raise ValueError("The logical CPU count must be positive")
    total = 0.0
    for line in ps_output.splitlines():
        fields = line.strip().split(None, 1)
        if len(fields) != 2:
            raise ValueError("Unexpected ps output")
        cpu = float(fields[0])
        if ".app/Contents/" in fields[1]:
            total += cpu
    return total / logical_cpus


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=DEFAULT_OUTPUT)
    args = parser.parse_args()
    if platform.system() != "Darwin":
        raise RuntimeError("This snapshot requires macOS and its ps command")
    logical_cpus = os.cpu_count()
    if logical_cpus is None:
        raise RuntimeError("Cannot determine the number of logical CPUs")
    result = subprocess.run(
        ["ps", "-u", str(os.getuid()), "-o", "pcpu=", "-o", "comm="],
        check=True, capture_output=True, text=True, env={**os.environ, "LC_ALL": "C"},
    )
    percent = app_cpu_percent(result.stdout, logical_cpus)
    timestamp = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    report = (
        "# macOS app CPU usage snapshot\n\n"
        f"- **Aggregate app CPU:** {percent:.2f}% of total logical-CPU capacity.\n"
        f"- **Captured:** {timestamp}.\n\n"
        "This is a single `ps` snapshot of processes owned by the current user whose "
        "executable path contains `.app/Contents/`, including matching helpers. "
        "The sum of their per-core CPU percentages is divided by the logical CPU count. "
        "It is an approximate recent CPU-use measure, not usage time, disk space, or a "
        "per-app breakdown. Apps not running and app processes outside those bundle "
        "paths are excluded. No app names or process paths are published.\n\n"
        "Regenerate locally with `python3 src/mac_cpu_snapshot.py`; publish the resulting "
        "file only when you want to share a new aggregate snapshot.\n"
    )
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(report, encoding="utf-8")
    print(f"Aggregate app CPU: {percent:.2f}% of total logical-CPU capacity; wrote {args.output}")


if __name__ == "__main__":
    main()
