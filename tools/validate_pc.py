#!/usr/bin/env python3
"""Run real Godot acceptance benches and keep inspectable logs and measurements."""
import argparse
from datetime import datetime, timezone
import json
import os
from pathlib import Path
import platform
import re
import shutil
import subprocess

ROOT = Path(__file__).resolve().parents[1]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--godot", default=os.environ.get("GODOT_BIN", "godot"))
    parser.add_argument("--settle", type=float, default=60.0)
    args = parser.parse_args()
    executable = shutil.which(args.godot)
    if not executable:
        parser.error("Specify an existing Godot executable with --godot or GODOT_BIN")
    if not 8 <= args.settle <= 120:
        parser.error("--settle must be between 8 and 120 simulated seconds")
    log_dir = ROOT / "captures" / "pc_validation"
    log_dir.mkdir(parents=True, exist_ok=True)
    report = {
        "schema_version": 1,
        "utc": datetime.now(timezone.utc).isoformat(),
        "source_commit": subprocess.check_output(
            ["git", "rev-parse", "HEAD"], cwd=ROOT, text=True).strip(),
        "working_tree_modified": bool(subprocess.check_output(
            ["git", "status", "--porcelain"], cwd=ROOT, text=True).strip()),
        "platform": platform.platform(),
        "godot": subprocess.check_output([executable, "--version"], text=True).strip(),
        "target": {"width": 3840, "height": 2160, "fps": 60, "physics_hz": 120},
        "scope": "Real headless Jolt simulation; NOT a graphics performance measurement.",
        "simulation_clock": "fixed-fps 240; simulated seconds, not wall time",
        "checks": [],
    }
    jobs = [("import", ["--editor", "--quit"], None),
            ("references", ["--script", "res://godot/tests/reference_checks.gd"], None)]
    for hz in (60, 120, 240):
        jobs.append((f"static_{hz}", ["--fixed-fps", "240", "--script",
                     "res://godot/tests/static_bench.gd", "--", f"--hz={hz}",
                     f"--settle={args.settle}"], "STATIC ENGINE BENCH: "))
        jobs.append((f"driving_{hz}", ["--fixed-fps", "240", "--script",
                     "res://godot/tests/driving_bench.gd", "--", f"--hz={hz}"],
                     "DRIVING ENGINE BENCH: "))
    for name, flags, marker in jobs:
        command = [executable, "--headless", "--path", str(ROOT), *flags]
        result = subprocess.run(command, cwd=ROOT, stdout=subprocess.PIPE,
                                stderr=subprocess.STDOUT, encoding="utf-8",
                                errors="replace", timeout=180)
        plain = re.sub(r"\x1b\[[0-9;]*m", "", result.stdout)
        log = log_dir / f"{name}.log"
        log.write_text(plain, encoding="utf-8")
        check = {"name": name, "exit_code": result.returncode,
                 "log": log.relative_to(ROOT).as_posix(), "command": command,
                 "passed": result.returncode == 0 and not re.search(
                     r"SCRIPT ERROR:|(?m:^ERROR:)", plain)}
        if marker:
            rows = [line.split(marker, 1)[1] for line in plain.splitlines() if marker in line]
            check["metrics"] = json.loads(rows[-1]) if rows else None
            check["passed"] = bool(check["passed"] and rows and check["metrics"]["passed"])
        elif name == "references":
            check["passed"] = bool(check["passed"] and
                                   "Godot reference checks: 1014; failures: 0" in plain)
        report["checks"].append(check)
        print(f"{name}: {'PASS' if check['passed'] else 'FAIL'}", flush=True)
    report["passed"] = all(check["passed"] for check in report["checks"])
    destination = ROOT / "reports" / "pc_validation.json"
    destination.write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n",
                           encoding="utf-8")
    print(destination)
    raise SystemExit(0 if report["passed"] else 1)


if __name__ == "__main__":
    main()
