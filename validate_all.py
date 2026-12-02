#!/usr/bin/env python3
"""Independent validation harness.

Re-runs every package in tasks/ end-to-end FROM THE PACKAGE FILES ON DISK
(not from the factory catalog):
  structure check -> fresh clone -> feature tests FAIL on base
  -> git apply solution/reference.patch -> feature tests PASS
  -> regression files PASS. Prints a summary table; exit 1 if any fail.
"""
from __future__ import annotations
import json, os, shutil, subprocess, sys, tempfile, tomllib
from pathlib import Path

ROOT = Path(__file__).parent
REQUIRED = ["instruction.md", "REQUIREMENTS.md", "task.toml", "README.md",
            "environment/Dockerfile", "solution/solve.sh", "solution/reference.patch",
            "tests/test.sh", "tests/test_feature.py", "tests/regression_files.txt",
            "validation/validation_report.json"]

def run_pytest(work: Path, targets: list[str]) -> int:
    env = dict(os.environ, PYTHONPATH=str(work / "src"))
    p = subprocess.run([sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider", *targets],
                       cwd=work, env=env, capture_output=True, text=True, timeout=600)
    return p.returncode

def main() -> int:
    rows, all_ok = [], True
    with tempfile.TemporaryDirectory(prefix="harness-") as td:
        for pkg in sorted((ROOT / "tasks").iterdir()):
            if not pkg.is_dir():
                continue
            missing = [r for r in REQUIRED if not (pkg / r).exists()]
            with open(pkg / "task.toml", "rb") as f:
                tomllib.load(f)  # must parse
            work = Path(td) / pkg.name
            subprocess.run(["git", "clone", "-q", str(ROOT / "base-click"), str(work)], check=True)
            shutil.copy(pkg / "tests" / "test_feature.py", work / "tests" / "test_feature_factory.py")
            rc_before = run_pytest(work, ["tests/test_feature_factory.py"])
            ap = subprocess.run(["git", "-C", str(work), "apply", str(pkg / "solution" / "reference.patch")],
                                capture_output=True, text=True)
            rc_after = run_pytest(work, ["tests/test_feature_factory.py"]) if ap.returncode == 0 else 99
            reg_files = (pkg / "tests" / "regression_files.txt").read_text().split()
            rc_reg = run_pytest(work, reg_files) if ap.returncode == 0 else 99
            ok = (not missing and rc_before != 0 and rc_after == 0 and rc_reg == 0)
            all_ok &= ok
            rows.append({"task": pkg.name, "structure_missing": missing,
                         "fail_before_rc": rc_before, "patch_apply_rc": ap.returncode,
                         "pass_after_rc": rc_after, "regression_rc": rc_reg, "valid": ok})
    print(f"{'TASK':38} {'FAIL-BEFORE':>11} {'PATCH':>5} {'PASS-AFTER':>10} {'REGRESSION':>10}  VERDICT")
    for r in rows:
        print(f"{r['task']:38} {r['fail_before_rc']:>11} {r['patch_apply_rc']:>5} "
              f"{r['pass_after_rc']:>10} {r['regression_rc']:>10}  {'VALID' if r['valid'] else 'INVALID'}")
    print(f"\n{sum(r['valid'] for r in rows)}/{len(rows)} packages VALID (independent harness)")
    (ROOT / "validation" / "harness_report.json").write_text(json.dumps(rows, indent=2))
    return 0 if all_ok else 1

if __name__ == "__main__":
    sys.exit(main())
