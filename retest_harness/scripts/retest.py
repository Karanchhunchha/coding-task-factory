#!/usr/bin/env python3
"""Independent parameterized re-test of every Innodata task package.

Written by the hostile reviewer — deliberately does NOT reuse the
builder's validate_all.py logic beyond the same public protocol:
fresh clone at baseline -> feature tests must FAIL -> git apply the
shipped reference.patch -> feature tests must PASS -> regression
selection must PASS. Counts are parsed from pytest's own summary and
compared against each package's validation/validation_report.json.

Outputs: retest_harness/evidence/retest_results.json + a printed table.
Exit 0 only if every package passes every check AND every shipped
number matches the fresh run.
"""
from __future__ import annotations

import json
import re
import shutil
import subprocess
import sys
import tempfile
import tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
EVIDENCE = ROOT / "retest_harness" / "evidence"

REQUIRED_FILES = [
    "instruction.md", "REQUIREMENTS.md", "task.toml", "README.md",
    "environment/Dockerfile", "solution/solve.sh", "solution/reference.patch",
    "solution/README.md", "tests/test.sh", "tests/test_feature.py",
    "tests/regression_files.txt", "tests/run_regression.sh",
    "validation/validation_report.json", "validation/run_log.txt",
]


def baseline_commit() -> str:
    for line in (ROOT / "BASELINE.txt").read_text().splitlines():
        if line.startswith("baseline_commit="):
            return line.split("=", 1)[1].strip()
    raise SystemExit("baseline_commit not found in BASELINE.txt")


def run_pytest(work: Path, targets: list[str]) -> tuple[int, dict[str, int], str]:
    env = {"PYTHONPATH": str(work / "src"), "PATH": "/usr/bin:/bin:/usr/local/bin"}
    import os
    env.update({k: v for k, v in os.environ.items() if k not in env})
    env["PYTHONPATH"] = str(work / "src")
    p = subprocess.run(
        [sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider", *targets],
        cwd=work, env=env, capture_output=True, text=True, timeout=900,
    )
    counts: dict[str, int] = {}
    for key in ("passed", "failed", "skipped", "xfailed", "error"):
        m = re.search(rf"(\d+) {key}", p.stdout + p.stderr)
        counts[key] = int(m.group(1)) if m else 0
    # pytest uses "errors" in summary for collection errors
    m = re.search(r"(\d+) errors?\b", p.stdout + p.stderr)
    if m:
        counts["error"] = int(m.group(1))
    return p.returncode, counts, (p.stdout + p.stderr)


def claimed_counts(log_tail: str) -> dict[str, int]:
    out: dict[str, int] = {}
    for key in ("passed", "failed", "skipped", "xfailed"):
        m = re.search(rf"(\d+) {key}", log_tail)
        out[key] = int(m.group(1)) if m else 0
    return out


def main() -> int:
    base = baseline_commit()
    results = []
    all_ok = True
    with tempfile.TemporaryDirectory(prefix="retest-") as td:
        for pkg in sorted((ROOT / "tasks").iterdir()):
            if not pkg.is_dir():
                continue
            row: dict = {"task": pkg.name, "checks": {}}
            # (a) layout completeness
            missing = [r for r in REQUIRED_FILES
                       if not (pkg / r).is_file() or (pkg / r).stat().st_size == 0]
            row["checks"]["layout_missing"] = missing
            # (b) task.toml parses + baseline matches
            try:
                with open(pkg / "task.toml", "rb") as f:
                    toml = tomllib.load(f)
                toml_commit = toml["metadata"]["base_commit"]
            except Exception as e:  # noqa: BLE001
                toml_commit = f"PARSE-ERROR: {e}"
            row["checks"]["toml_base_commit"] = toml_commit
            row["checks"]["toml_matches_baseline"] = toml_commit == base
            # fresh clone at baseline
            work = Path(td) / pkg.name
            subprocess.run(["git", "clone", "-q", str(ROOT / "base-click"), str(work)],
                           check=True)
            head = subprocess.run(["git", "-C", str(work), "rev-parse", "HEAD"],
                                  capture_output=True, text=True).stdout.strip()
            row["checks"]["clone_head"] = head
            row["checks"]["clone_at_baseline"] = head == base
            shutil.copy(pkg / "tests" / "test_feature.py",
                        work / "tests" / "test_feature_factory.py")
            # (d1) feature tests on base — must fail
            rc_before, cnt_before, _ = run_pytest(work, ["tests/test_feature_factory.py"])
            # (c) patch applies cleanly
            ap = subprocess.run(
                ["git", "-C", str(work), "apply", str(pkg / "solution" / "reference.patch")],
                capture_output=True, text=True)
            # (d2) feature tests after patch — must pass
            rc_after, cnt_after, _ = (run_pytest(work, ["tests/test_feature_factory.py"])
                                      if ap.returncode == 0 else (99, {}, ""))
            # (e) regression selection
            reg_files = (pkg / "tests" / "regression_files.txt").read_text().split()
            rc_reg, cnt_reg, _ = (run_pytest(work, reg_files)
                                  if ap.returncode == 0 else (99, {}, ""))
            row["fresh"] = {
                "fail_before_rc": rc_before, "fail_before_counts": cnt_before,
                "patch_apply_rc": ap.returncode,
                "pass_after_rc": rc_after, "feature_passed": cnt_after.get("passed", 0),
                "regression_rc": rc_reg, "regression_counts": cnt_reg,
            }
            # (f) compare against the package's own validation_report.json
            rep = json.loads((pkg / "validation" / "validation_report.json").read_text())
            mismatches = []
            if rep["fail_before"]["exit_code"] != rc_before:
                mismatches.append(
                    f"fail_before rc: claimed {rep['fail_before']['exit_code']} vs fresh {rc_before}")
            if rep["pass_after"]["exit_code"] != rc_after:
                mismatches.append(
                    f"pass_after rc: claimed {rep['pass_after']['exit_code']} vs fresh {rc_after}")
            if rep["regression"]["exit_code"] != rc_reg:
                mismatches.append(
                    f"regression rc: claimed {rep['regression']['exit_code']} vs fresh {rc_reg}")
            claim_feat = claimed_counts(rep["pass_after"]["log_tail"])
            if claim_feat.get("passed", 0) != cnt_after.get("passed", 0):
                mismatches.append(
                    f"feature passed: claimed {claim_feat.get('passed', 0)} vs fresh {cnt_after.get('passed', 0)}")
            claim_reg = claimed_counts(rep["regression"]["log_tail"])
            for key in ("passed", "skipped", "xfailed"):
                if claim_reg.get(key, 0) != cnt_reg.get(key, 0):
                    mismatches.append(
                        f"regression {key}: claimed {claim_reg.get(key, 0)} vs fresh {cnt_reg.get(key, 0)}")
            row["mismatches"] = mismatches
            ok = (not missing and row["checks"]["toml_matches_baseline"]
                  and row["checks"]["clone_at_baseline"] and rc_before != 0
                  and ap.returncode == 0 and rc_after == 0 and rc_reg == 0
                  and not mismatches)
            row["valid"] = ok
            all_ok &= ok
            results.append(row)
    EVIDENCE.mkdir(parents=True, exist_ok=True)
    (EVIDENCE / "retest_results.json").write_text(json.dumps(results, indent=2))
    print(f"{'TASK':38} {'FB':>3} {'PATCH':>5} {'PA':>3} {'FEAT':>4} {'REG':>5} {'MISMATCH':>8}  VERDICT")
    for r in results:
        f = r["fresh"]
        reg = f["regression_counts"].get("passed", 0)
        print(f"{r['task']:38} {f['fail_before_rc']:>3} {f['patch_apply_rc']:>5} "
              f"{f['pass_after_rc']:>3} {f['feature_passed']:>4} {reg:>5} "
              f"{len(r['mismatches']):>8}  {'VALID' if r['valid'] else 'INVALID'}")
        for m in r["mismatches"]:
            print(f"    MISMATCH: {m}")
    tot_f = sum(r["fresh"]["feature_passed"] for r in results)
    tot_r = sum(r["fresh"]["regression_counts"].get("passed", 0) for r in results)
    print(f"\nTOTALS (fresh): feature passed={tot_f}  regression passed={tot_r}  "
          f"packages valid={sum(r['valid'] for r in results)}/{len(results)}")
    return 0 if all_ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
