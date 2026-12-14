"""Run a command and record peak RSS (MB) of the process tree.

Usage:
  python mem_watch.py --out peak.json -- <command ...>
"""
import argparse
import json
import subprocess
import sys
import time
from pathlib import Path

import psutil


def tree_rss_mb(proc):
    total = proc.memory_info().rss
    for ch in proc.children(recursive=True):
        try:
            total += ch.memory_info().rss
        except psutil.Error:
            pass
    return total / 1e6


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    ap.add_argument("cmd", nargs=argparse.REMAINDER)
    args = ap.parse_args()
    cmd = args.cmd
    if cmd and cmd[0] == "--":
        cmd = cmd[1:]

    proc = subprocess.Popen(cmd)
    p = psutil.Process(proc.pid)
    peak = 0.0
    samples = 0
    while proc.poll() is None:
        try:
            peak = max(peak, tree_rss_mb(p))
            samples += 1
        except psutil.Error:
            pass
        time.sleep(0.25)
    out = {"cmd": " ".join(cmd), "peak_rss_mb": round(peak, 1),
           "samples": samples, "returncode": proc.returncode}
    Path(args.out).parent.mkdir(parents=True, exist_ok=True)
    with open(args.out, "w") as f:
        json.dump(out, f, indent=2)
    print(json.dumps(out))
    sys.exit(proc.returncode)


if __name__ == "__main__":
    main()
