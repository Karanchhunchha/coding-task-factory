"""End-to-end validation of one task against a base checkout.

Protocol (the validity proof for every package):
  1. copy base repo to a scratch dir
  2. drop in the feature tests, run them  -> MUST fail  (fail-before)
  3. apply the reference edits, re-run    -> MUST pass  (pass-after)
  4. run the task's regression files      -> MUST pass
Returns a report dict; never raises on test failure, only on setup errors.
"""
from __future__ import annotations
import os, shutil, subprocess, sys
from pathlib import Path
from .catalog import TaskDef, apply_edits

IGNORE = shutil.ignore_patterns(".git", "__pycache__", ".venv", "*.pyc")

def _run_pytest(workdir: Path, targets: list[str]) -> tuple[int, str]:
    env = dict(os.environ, PYTHONPATH=str(workdir / "src"))
    p = subprocess.run([sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider", *targets],
                       cwd=workdir, env=env, capture_output=True, text=True, timeout=600)
    return p.returncode, (p.stdout + p.stderr).strip()

def validate_task(base_repo: str | Path, task: TaskDef, scratch_root: str | Path) -> dict:
    base_repo, scratch_root = Path(base_repo), Path(scratch_root)
    work = scratch_root / task.task_id
    # D4 guard: if the scratch workdir sits inside the base repo (e.g. the
    # repo is /tmp and the temp dir is under /tmp), copytree would recurse
    # into its own output. Refuse instead of blowing up.
    base_res, work_res = base_repo.resolve(), work.resolve()
    if work_res == base_res or base_res in work_res.parents:
        raise ValueError(
            f"scratch dir {work} is inside the base repo {base_repo}; "
            "refusing to copy a repository into itself")
    if work.exists():
        shutil.rmtree(work)
    shutil.copytree(base_repo, work, ignore=IGNORE)
    feat_rel = "tests/test_feature_factory.py"
    (work / feat_rel).write_text(task.feature_tests, encoding="utf-8")

    rc_before, log_before = _run_pytest(work, [feat_rel])
    apply_edits(work, task)
    rc_after, log_after = _run_pytest(work, [feat_rel])
    rc_reg, log_reg = _run_pytest(work, list(task.regression_files))

    report = {
        "task_id": task.task_id,
        "fail_before": {"exit_code": rc_before, "expected": "non-zero",
                        "ok": rc_before != 0, "log_tail": log_before[-1500:]},
        "pass_after": {"exit_code": rc_after, "expected": 0,
                       "ok": rc_after == 0, "log_tail": log_after[-1500:]},
        "regression": {"files": list(task.regression_files), "exit_code": rc_reg,
                       "expected": 0, "ok": rc_reg == 0, "log_tail": log_reg[-1500:]},
    }
    report["valid"] = all(report[k]["ok"] for k in ("fail_before", "pass_after", "regression"))
    report["summary_line"] = (
        f"{task.task_id}: fail-before rc={rc_before} | pass-after rc={rc_after} | "
        f"regression rc={rc_reg} | {'VALID' if report['valid'] else 'INVALID'}")
    return report

def reference_patch(base_repo: str | Path, task: TaskDef, scratch_root: str | Path) -> str:
    """Generate the reference patch: apply edits in a git scratch clone, git diff."""
    import subprocess as sp
    base_repo, scratch_root = Path(base_repo), Path(scratch_root)
    work = scratch_root / f"patch-{task.task_id}"
    if work.exists():
        shutil.rmtree(work)
    sp.run(["git", "clone", "-q", str(base_repo), str(work)], check=True)
    apply_edits(work, task)
    return sp.run(["git", "-C", str(work), "diff"], capture_output=True, text=True, check=True).stdout
