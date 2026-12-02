"""CLI:  factory mine | generate | validate

Input validation policy (RETEST D1-D4): every user-supplied value is checked
at the boundary. Bad input exits with code 2 and a one-line human-readable
error on stderr -- never a traceback, never silent wrong behaviour.
"""
from __future__ import annotations
import argparse, json, sys, tempfile
from pathlib import Path
from . import catalog, harbor
from .miner import mine
from .validator import reference_patch, validate_task

EXIT_USAGE = 2

class UsageError(Exception):
    """A user-input problem that should be reported without a traceback."""

def _selected(count: int | None, only: str | None):
    """Resolve --task / --count to a task list.

    count=None means "--count was not passed" -> all tasks (the default).
    An explicitly passed count must be a positive integer no larger than
    the number of available tasks; 0 and negatives are usage errors
    (previously 0 silently meant "all" and negatives sliced from the end).
    """
    tasks = list(catalog.TASKS)
    if only:
        try:
            return [catalog.get(only)]
        except KeyError:
            known = ", ".join(t.task_id for t in tasks)
            raise UsageError(f"unknown task id: {only!r} (known tasks: {known})") from None
    if count is None:
        return tasks
    if count < 1 or count > len(tasks):
        raise UsageError(
            f"--count must be between 1 and {len(tasks)} (got {count})")
    return tasks[:count]

def _check_repo(repo: Path) -> dict:
    """Validate --repo up front; return its mining info or raise UsageError."""
    if not repo.exists():
        raise UsageError(f"repository path does not exist: {repo}")
    if not repo.is_dir():
        raise UsageError(f"repository path is not a directory: {repo}")
    info = mine(repo)
    if not info["baseline_commit"]:
        raise UsageError(
            f"not a git repository (or git history unreadable): {repo}")
    return info

def _inside(child: Path, parent: Path) -> bool:
    child, parent = child.resolve(), parent.resolve()
    return child == parent or parent in child.parents

def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(prog="factory", description="Coding Task Factory")
    sub = ap.add_subparsers(dest="cmd", required=True)
    for name in ("mine", "generate", "validate"):
        p = sub.add_parser(name)
        p.add_argument("--repo", required=True, help="path to the base repository checkout")
        if name != "mine":
            p.add_argument("--count", type=int, default=None)
            p.add_argument("--task", default=None)
        if name == "generate":
            p.add_argument("--out", required=True, help="output directory for task packages")
    args = ap.parse_args(argv)
    repo = Path(args.repo)

    try:
        info = _check_repo(repo)
        if args.cmd == "mine":
            print(json.dumps(info, indent=2))
            return 0
        tasks = _selected(getattr(args, "count", None), getattr(args, "task", None))
    except UsageError as e:
        print(f"error: {e}", file=sys.stderr)
        return EXIT_USAGE

    baseline = info["baseline_commit"] or "unknown"
    reports = []
    with tempfile.TemporaryDirectory(prefix="task-factory-") as td:
        # D4 guard: never let the scratch workdir live inside the repo being
        # copied (e.g. --repo /tmp with the temp dir under /tmp) -- the copy
        # would recurse into itself.
        if _inside(Path(td), repo):
            print(f"error: scratch directory {td} is inside the repository "
                  f"{repo}; refusing to validate (copy would recurse)",
                  file=sys.stderr)
            return EXIT_USAGE
        try:
            for t in tasks:
                rep = validate_task(repo, t, Path(td) / "validate")
                reports.append(rep)
                print(rep["summary_line"])
                if args.cmd == "generate":
                    patch = reference_patch(repo, t, Path(td) / "patch")
                    run_log = (f"FAIL-BEFORE\n{rep['fail_before']['log_tail']}\n\n"
                               f"PASS-AFTER\n{rep['pass_after']['log_tail']}\n\n"
                               f"REGRESSION\n{rep['regression']['log_tail']}\n")
                    harbor.emit(t, Path(args.out), baseline, patch, rep, run_log)
        except ValueError as e:
            print(f"error: {e}", file=sys.stderr)
            return EXIT_USAGE
    ok = all(r["valid"] for r in reports)
    print(f"\n{sum(r['valid'] for r in reports)}/{len(reports)} tasks VALID")
    return 0 if ok else 1

if __name__ == "__main__":
    sys.exit(main())
