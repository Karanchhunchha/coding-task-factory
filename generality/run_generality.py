#!/usr/bin/env python3
"""Generality proof runner.

Runs the Coding Task Factory end-to-end against a SECOND repository
(pallets/itsdangerous, pinned baseline in BASELINE.txt):

  mine -> validate (three gates, factory validator) -> generate patch
  -> emit Harbor package (repo-parameterised emitter)
  -> re-validate FROM DISK (fresh clone + git apply of the shipped
     reference.patch, mirroring validate_all.py's protocol)

Writes evidence to generality/evidence/ and prints a summary table.
Exit 1 if anything is not VALID.
"""
from __future__ import annotations
import json, os, re, shutil, subprocess, sys, tempfile, tomllib
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(ROOT / "factory" / "src"))

from task_factory import harbor  # noqa: E402
from task_factory.miner import mine  # noqa: E402
from task_factory.validator import reference_patch, validate_task  # noqa: E402

import itsdangerous_catalog  # noqa: E402

BASE = HERE / "base-itsdangerous"
OUT = HERE / "tasks"
EVIDENCE = HERE / "evidence"
REPO = dict(repo_label="pallets/itsdangerous",
            repo_url="https://github.com/pallets/itsdangerous",
            repo_tag="itsdangerous", src_dir="itsdangerous-src")
REQUIRED = ["instruction.md", "REQUIREMENTS.md", "task.toml", "README.md",
            "environment/Dockerfile", "solution/solve.sh", "solution/reference.patch",
            "tests/test.sh", "tests/test_feature.py", "tests/regression_files.txt",
            "validation/validation_report.json"]


def run_pytest(work: Path, targets: list[str]) -> tuple[int, str]:
    env = dict(os.environ, PYTHONPATH=str(work / "src"))
    p = subprocess.run([sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider",
                        *targets], cwd=work, env=env, capture_output=True,
                       text=True, timeout=600)
    return p.returncode, (p.stdout + p.stderr).strip()


def passed_count(log: str) -> int:
    m = re.findall(r"(\d+) passed", log)
    return int(m[-1]) if m else 0


def main() -> int:
    EVIDENCE.mkdir(exist_ok=True)
    info = mine(BASE)
    (HERE / "mining_report.json").write_text(json.dumps(info, indent=2))
    baseline = info["baseline_commit"]
    print(f"base: pallets/itsdangerous @ {baseline}")
    print(f"mined: {info['public_symbol_count']} public symbols, "
          f"{info['test_file_count']} test files")

    rows = []
    with tempfile.TemporaryDirectory(prefix="generality-") as td:
        td = Path(td)
        for task in itsdangerous_catalog.TASKS:
            # 1) factory three-gate validation
            rep = validate_task(BASE, task, td / "validate")
            print(rep["summary_line"])
            if not rep["valid"]:
                rows.append({"task": task.task_id, "valid": False,
                             "stage": "factory-validation"})
                continue
            # 2) generate patch + emit Harbor package
            patch = reference_patch(BASE, task, td / "patch")
            run_log = (f"FAIL-BEFORE\n{rep['fail_before']['log_tail']}\n\n"
                       f"PASS-AFTER\n{rep['pass_after']['log_tail']}\n\n"
                       f"REGRESSION\n{rep['regression']['log_tail']}\n")
            pkg = harbor.emit(task, OUT, baseline, patch, rep, run_log, **REPO)

            # 3) independent re-validation from the shipped package files
            missing = [r for r in REQUIRED if not (pkg / r).exists()]
            with open(pkg / "task.toml", "rb") as f:
                toml_meta = tomllib.load(f)
            work = td / f"disk-{task.task_id}"
            subprocess.run(["git", "clone", "-q", str(BASE), str(work)], check=True)
            shutil.copy(pkg / "tests" / "test_feature.py",
                        work / "tests" / "test_feature_factory.py")
            rc_before, _ = run_pytest(work, ["tests/test_feature_factory.py"])
            ap = subprocess.run(["git", "-C", str(work), "apply",
                                 str(pkg / "solution" / "reference.patch")],
                                capture_output=True, text=True)
            rc_after, log_after = (run_pytest(work, ["tests/test_feature_factory.py"])
                                   if ap.returncode == 0 else (99, ""))
            reg_files = (pkg / "tests" / "regression_files.txt").read_text().split()
            rc_reg, log_reg = (run_pytest(work, reg_files)
                               if ap.returncode == 0 else (99, ""))
            ok = (not missing and rc_before != 0 and rc_after == 0 and rc_reg == 0
                  and toml_meta["metadata"]["base_commit"] == baseline
                  and toml_meta["metadata"]["base_repo"] == REPO["repo_url"])
            rows.append({
                "task": task.task_id, "valid": ok, "stage": "from-disk",
                "structure_missing": missing,
                "fail_before_rc": rc_before, "patch_apply_rc": ap.returncode,
                "pass_after_rc": rc_after, "regression_rc": rc_reg,
                "feature_passed": passed_count(log_after),
                "regression_passed": passed_count(log_reg),
            })
            print(f"{task.task_id}: from-disk fail-before rc={rc_before} | "
                  f"patch rc={ap.returncode} | pass-after rc={rc_after} "
                  f"({rows[-1]['feature_passed']} feature) | regression rc={rc_reg} "
                  f"({rows[-1]['regression_passed']}) | "
                  f"{'VALID' if ok else 'INVALID'}")

    (EVIDENCE / "generality_report.json").write_text(json.dumps(
        {"baseline": baseline, "mining": {
            "public_symbol_count": info["public_symbol_count"],
            "test_file_count": info["test_file_count"]},
         "rows": rows}, indent=2))
    n_ok = sum(r["valid"] for r in rows)
    print(f"\n{n_ok}/{len(rows)} generality packages VALID "
          f"(factory validation + independent from-disk re-validation)")
    return 0 if n_ok == len(rows) else 1


if __name__ == "__main__":
    sys.exit(main())
