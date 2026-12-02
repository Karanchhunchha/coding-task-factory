"""Mine a repository: git history, API surface (AST), test inventory."""
from __future__ import annotations
import ast, subprocess
from pathlib import Path

def git(repo: Path, *args: str) -> str:
    return subprocess.run(["git", "-C", str(repo), *args],
                          capture_output=True, text=True, check=True).stdout.strip()

def mine(repo: str | Path) -> dict:
    repo = Path(repo)
    info: dict = {"repo": str(repo)}
    try:
        info["baseline_commit"] = git(repo, "rev-parse", "HEAD")
        info["recent_commits"] = git(repo, "log", "--oneline", "-10").splitlines()
    except Exception as e:  # not a git checkout
        info["baseline_commit"] = None
        info["recent_commits"] = []
        info["git_error"] = str(e)
    surface: dict[str, list[str]] = {}
    # Discover the package(s) under src/ instead of assuming one fixed
    # package name: every Python module under src/ is mined, keyed by
    # its repo-relative path. For Click this yields exactly the
    # historical src/click/* keys and symbol lists.
    src_root = repo / "src"
    if src_root.is_dir():
        for py in sorted(src_root.rglob("*.py")):
            if "__pycache__" in py.parts:
                continue
            tree = ast.parse(py.read_text(encoding="utf-8"))
            names = [n.name for n in tree.body
                     if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef))
                     and not n.name.startswith("_")]
            if names:
                surface[str(py.relative_to(repo))] = names
    info["api_surface"] = surface
    info["public_symbol_count"] = sum(len(v) for v in surface.values())
    tests = sorted(str(p.relative_to(repo)) for p in (repo / "tests").rglob("test_*.py"))
    info["test_files"] = tests
    info["test_file_count"] = len(tests)
    return info
