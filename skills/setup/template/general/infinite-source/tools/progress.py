#!/usr/bin/env python3
"""One-line progress for a long job the lead can't watch, such as a plan-issue breakdown.

  python3 infinite-source/tools/progress.py <job> "<step>"   record the step the job is on now
  python3 infinite-source/tools/progress.py <job>            the latest step, when it started and how long ago
  python3 infinite-source/tools/progress.py                  every job's latest step

A job is a short name such as `plan-42`. Lines go to ~/.infinite-source/<slug>/progress/<job>.log, outside the repo,
so they never need committing. Why: a forked or background agent shows the lead only "running" until it ends, and
its transcript is too big to read; one line per step is enough to tell the owner where it is.
"""
from __future__ import annotations

import datetime as dt
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import project  # noqa: E402


def folder() -> Path:
    return project.runtime_home() / "progress"


def record(job: str, step: str, now: dt.datetime | None = None) -> str:
    now = now or dt.datetime.now(dt.timezone.utc)
    line = f"{now.strftime('%Y-%m-%dT%H:%M:%SZ')} {' '.join(step.split())}"
    folder().mkdir(parents=True, exist_ok=True)
    with open(folder() / f"{job}.log", "a", encoding="utf-8") as f:
        f.write(line + "\n")
    return line


def summary(job: str, lines: list[str], now: dt.datetime | None = None) -> str:
    if not lines:
        return f"{job}: no progress recorded"
    now = now or dt.datetime.now(dt.timezone.utc)

    def at(line):
        return dt.datetime.strptime(line[:20], "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=dt.timezone.utc)

    def ago(t):
        m = int((now - t).total_seconds() // 60)
        return f"{m} min" if m < 120 else f"{m // 60} h {m % 60} min"
    last = lines[-1]
    return (f"{job}: {last[21:]} (step {len(lines)}, {ago(at(last))} ago; started {ago(at(lines[0]))} ago)")


def main(argv: list[str]) -> int:
    if len(argv) >= 2:
        if not re.fullmatch(r"[\w.-]+", argv[0]):
            print("progress: a job name is letters, digits, dots and dashes, such as plan-42")
            return 2
        print(record(argv[0], " ".join(argv[1:])))
        return 0
    jobs = [argv[0]] if argv else sorted(p.stem for p in folder().glob("*.log")) if folder().is_dir() else []
    for job in jobs:
        path = folder() / f"{job}.log"
        lines = path.read_text(encoding="utf-8").splitlines() if path.is_file() else []
        print(summary(job, lines))
    if not jobs:
        print("progress: no jobs recorded")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
