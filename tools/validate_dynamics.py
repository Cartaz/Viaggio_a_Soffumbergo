#!/usr/bin/env python3
"""Measure the shared Godot laboratory exercises and check physical relationships."""
import argparse
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import re
import shutil
import subprocess

ROOT = Path(__file__).resolve().parents[1]
MARKER = "DYNAMICS ENGINE BENCH: "


def criteria(m):
    checks = {"finite": m["finite"], "complete": m["finished"],
              "friction_budget": m["max_grip_usage"] <= 1.00001}
    case = m["exercise"]
    if case == 1:
        checks.update(climb=m["max_rise_m"] > 1.0, accelerate=m["max_speed_m_s"] > 3.0,
                      upright=m["final_up_dot"] > 0.97, brake=m["final_speed_m_s"] < 0.15)
    elif case in (2, 7):
        checks.update(lift=m["first_lift_speed_m_s"] > 0,
                      circle=m["mean_radius_error_m"] < 1.0,
                      two_wheels=m["max_two_wheel_seconds"] >= 0.15)
        if case == 2:
            checks.update(overturn=m["first_tip_speed_m_s"] > m["first_lift_speed_m_s"],
                          tipped=m["final_up_dot"] < 0.35)
        else:
            checks.update(no_overturn=m["first_tip_speed_m_s"] < 0,
                          recovered=m["final_up_dot"] > 0.999,
                          stopped=m["final_speed_m_s"] < 0.02)
    elif case in (3, 4):
        checks.update(initial_speed=7.8 < m["brake_start_speed_m_s"] < 8.2,
                      stopped=m["final_speed_m_s"] < 0.02,
                      distance=m["stopping_distance_m"] > 0,
                      upright=m["final_up_dot"] > 0.999)
    elif case == 5:
        checks.update(recovered=m["final_up_dot"] > 0.999,
                      stopped=m["final_speed_m_s"] < 0.02,
                      two_wheels=m["max_two_wheel_seconds"] > 0.1)
    elif case == 6:
        checks.update(overturn=m["min_up_dot"] < 0.1, tipped=m["final_up_dot"] < 0.35)
    return checks


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--godot", required=True)
    args = p.parse_args()
    engine = shutil.which(args.godot)
    if not engine:
        p.error("Godot executable not found")
    logs = ROOT / "captures" / "dynamics"
    logs.mkdir(parents=True, exist_ok=True)
    inputs = [ROOT / f for f in (
        "godot/scripts/vehicle_lab.gd", "godot/scripts/lab_exercise.gd",
        "godot/scripts/wheel_forces.gd", "godot/tests/dynamics_bench.gd",
        "data/config/vehicle_lab.json", "project.godot", "tools/validate_dynamics.py")]
    report = {"schema_version": 1, "utc": datetime.now(timezone.utc).isoformat(),
              "godot": subprocess.check_output([engine, "--version"], text=True).strip(),
              "scope": "Synthetic rigid-payload lab; not calibrated real Yaris handling.",
              "initial_conditions": {"recovery_tilt_degrees": 20, "overturn_tilt_degrees": 45,
                                     "brake_central_impulse_speed_m_s": 8,
                                     "ramp_degrees": 8, "circle_radius_m": 20},
              "timing": "Fixed render clock; real Jolt physics, not a graphics benchmark.",
              "input_sha256": {f.relative_to(ROOT).as_posix(): hashlib.sha256(f.read_bytes()).hexdigest()
                               for f in inputs}, "runs": [], "comparisons": []}
    jobs = [(hz, 240, case) for hz in (60, 120, 240) for case in range(1, 8)]
    # Same automatic driver, multiple physics/render ratios. At 240 Hz/30 FPS
    # the engine's eight-step budget is exactly filled; do not skip physics ticks.
    jobs += [(hz, fps, case) for hz in (60, 120, 240) for fps in (30, 60, 144)
             for case in (2, 7)]
    for hz, fps, case in jobs:
        name = f"exercise_{case}_{hz}hz_{fps}fps"
        command = [engine, "--headless", "--path", str(ROOT), "--fixed-fps", str(fps),
                   "--script", "res://godot/tests/dynamics_bench.gd", "--",
                   f"--hz={hz}", f"--exercise={case}"]
        try:
            result = subprocess.run(command, cwd=ROOT, stdout=subprocess.PIPE,
                                    stderr=subprocess.STDOUT, encoding="utf-8", errors="replace",
                                    timeout=90)
            output, exit_code = result.stdout, result.returncode
        except subprocess.TimeoutExpired as error:
            output = str(error.stdout or "") + "\nENGINE TIMEOUT"
            exit_code = 124
        log = logs / (name + ".log")
        log.write_text(output, encoding="utf-8")
        records = [line.split(MARKER, 1)[1] for line in output.splitlines() if MARKER in line]
        metrics = json.loads(records[-1]) if records else None
        checks = criteria(metrics) if metrics else {"engine_result_present": False}
        checks["engine_exit"] = exit_code == 0 and not re.search(r"SCRIPT ERROR:|(?m:^ERROR:)", output)
        run = {"name": name, "physics_hz": hz, "render_fps": fps, "exercise": case,
               "command": command, "log": log.relative_to(ROOT).as_posix(),
               "metrics": metrics, "checks": checks, "passed": all(checks.values())}
        report["runs"].append(run)
        failed = [key for key, value in checks.items() if not value]
        print(f"{name}: {'PASS' if run['passed'] else 'FAIL ' + ', '.join(failed)}", flush=True)
    lookup = {(r["physics_hz"], r["render_fps"], r["exercise"]): r["metrics"]
              for r in report["runs"] if r["metrics"]}

    def compare(name, value, limit):
        report["comparisons"].append({"name": name, "value": value, "limit": limit,
                                      "passed": value <= limit})

    for hz in (60, 120, 240):
        dry, wet = lookup.get((hz, 240, 3)), lookup.get((hz, 240, 4))
        if dry and wet:
            # Compare identical initial impulses; lower friction must need more distance.
            compare(f"dry_distance_over_slippery_{hz}",
                    dry["stopping_distance_m"] / wet["stopping_distance_m"], 1 / 1.5)
        for fps in (30, 60, 144):
            for case in (2, 7):
                baseline, other = lookup.get((hz, 240, case)), lookup.get((hz, fps, case))
                if baseline and other:
                    for metric in ("first_lift_speed_m_s", "first_tip_speed_m_s"):
                        if baseline[metric] > 0:
                            compare(f"render_ratio_{hz}_{fps}_{case}_{metric}",
                                    abs(other[metric] - baseline[metric]) / baseline[metric], 0.01)
    for case in (2, 7):
        reference, other = lookup.get((240, 240, case)), lookup.get((120, 240, case))
        if reference and other:
            for metric in ("first_lift_speed_m_s", "first_tip_speed_m_s"):
                if reference[metric] > 0:
                    compare(f"convergence_120_240_{case}_{metric}",
                            abs(reference[metric] - other[metric]) / reference[metric], 0.05)
    report["passed"] = all(r["passed"] for r in report["runs"]) and all(
        c["passed"] for c in report["comparisons"])
    (ROOT / "reports" / "dynamics_validation.json").write_text(
        json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    for c in report["comparisons"]:
        if not c["passed"]:
            print("COMPARISON FAILED:", c, flush=True)
    print(f"Dynamics: {len(report['runs'])} runs, {len(report['comparisons'])} comparisons; "
          f"{'PASS' if report['passed'] else 'FAIL'}", flush=True)
    raise SystemExit(0 if report["passed"] else 1)


if __name__ == "__main__":
    main()
