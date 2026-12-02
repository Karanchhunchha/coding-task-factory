#!/usr/bin/env python3
"""Hostile probes for the Coding Task Factory — run by the reviewer.

P1  CLI selection semantics: --count 0 / negative / oversized, unknown --task
P2  CLI malformed inputs: nonexistent repo path, non-repo directory
P3  Corrupted reference.patch: does validate_all.py catch it? (on a /tmp copy)
P4  Distinctness: pairwise similarity of instructions / feature tests /
    patches, anchor collisions across tasks in the catalog
P5  Determinism: generate the same task twice, compare shipped artifacts

Prints a structured log; the caller tees it into evidence/.
"""
from __future__ import annotations

import difflib
import hashlib
import json
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
PY = str(ROOT / ".venv" / "bin" / "python")
ENV = {"PYTHONPATH": str(ROOT / "factory" / "src")}


def run(cmd: list[str], **kw) -> subprocess.CompletedProcess:
    import os
    env = dict(os.environ, **ENV)
    return subprocess.run(cmd, capture_output=True, text=True, env=env, timeout=900, **kw)


def h(title: str) -> None:
    print(f"\n{'=' * 70}\n{title}\n{'=' * 70}")


# ---------------------------------------------------------------- P1
h("P1 — CLI selection semantics (_selected via task_factory.cli)")
code = (
    "import json\n"
    "from task_factory.cli import _selected\n"
    "from task_factory import catalog\n"
    "out = {}\n"
    "for c in (None, 0, -1, -3, 3, 99):\n"
    "    try:\n"
    "        out[str(c)] = [t.task_id for t in _selected(c, None)]\n"
    "    except Exception as e:\n"
    "        out[str(c)] = f'{type(e).__name__}: {e}'\n"
    "try:\n"
    "    _selected(None, 'no-such-task')\n"
    "    out['unknown_task'] = 'NO ERROR (returned normally)'\n"
    "except Exception as e:\n"
    "    out['unknown_task'] = f'{type(e).__name__}: {e}'\n"
    "print(json.dumps(out, indent=2))\n"
)
p = run([PY, "-c", code])
print(p.stdout or p.stderr)

# ---------------------------------------------------------------- P2
h("P2a — CLI mine with nonexistent repo path")
p = run([PY, "-m", "task_factory", "mine", "--repo", "/nonexistent/repo-xyz"])
print(f"exit={p.returncode}")
print("stdout tail:", p.stdout.strip()[-300:])
print("stderr tail:", p.stderr.strip()[-600:])

h("P2b — CLI mine with an existing but non-git directory (/tmp)")
p = run([PY, "-m", "task_factory", "mine", "--repo", "/tmp"])
print(f"exit={p.returncode}")
print("stdout tail:", p.stdout.strip()[-300:])
print("stderr tail:", p.stderr.strip()[-600:])

h("P2c — CLI validate --count 0 (does it validate 0 tasks or all?)")
p = run([PY, "-m", "task_factory", "validate", "--repo", str(ROOT / "base-click"),
         "--count", "0", "--task", "click-001-truncate-middle"])
print(f"exit={p.returncode}")
print("stdout:", p.stdout.strip()[-400:])
print("stderr tail:", p.stderr.strip()[-300:])

# ---------------------------------------------------------------- P3
h("P3 — corrupted reference.patch vs validate_all.py (isolated /tmp copy)")
with tempfile.TemporaryDirectory(prefix="fakeproj-") as td:
    fake = Path(td)
    shutil.copy(ROOT / "validate_all.py", fake / "validate_all.py")
    (fake / "validation").mkdir()
    pkg_src = ROOT / "tasks" / "click-001-truncate-middle"
    pkg_dst = fake / "tasks" / "click-001-truncate-middle"
    shutil.copytree(pkg_src, pkg_dst)
    os_link = fake / "base-click"
    os_link.symlink_to(ROOT / "base-click", target_is_directory=True)
    patch = pkg_dst / "solution" / "reference.patch"
    patch.write_text(patch.read_text() + "\n@@ -9999,7 +9999,7 @@ garbage\n-this line does not exist\n")
    p = subprocess.run([PY, str(fake / "validate_all.py")], capture_output=True, text=True,
                       timeout=900)
    print(f"validate_all exit={p.returncode} (expected non-zero if corruption is caught)")
    print(p.stdout.strip()[-500:])
    print("stderr tail:", p.stderr.strip()[-300:])

h("P3b — truncated/empty reference.patch vs validate_all.py (isolated /tmp copy)")
with tempfile.TemporaryDirectory(prefix="fakeproj-") as td:
    fake = Path(td)
    shutil.copy(ROOT / "validate_all.py", fake / "validate_all.py")
    (fake / "validation").mkdir()
    pkg_dst = fake / "tasks" / "click-001-truncate-middle"
    shutil.copytree(ROOT / "tasks" / "click-001-truncate-middle", pkg_dst)
    (fake / "base-click").symlink_to(ROOT / "base-click", target_is_directory=True)
    (pkg_dst / "solution" / "reference.patch").write_text("")
    p = subprocess.run([PY, str(fake / "validate_all.py")], capture_output=True, text=True,
                       timeout=900)
    print(f"validate_all exit={p.returncode} (empty patch: git apply succeeds, "
          f"so pass-after must FAIL for the harness to catch it)")
    print(p.stdout.strip()[-500:])
    print("stderr tail:", p.stderr.strip()[-300:])

# ---------------------------------------------------------------- P4
h("P4 — distinctness of the 5 generated tasks")
pkgs = sorted((ROOT / "tasks").iterdir())
for artifact in ("instruction.md", "tests/test_feature.py", "solution/reference.patch"):
    texts = {p.name: (p / artifact).read_text(errors="replace") for p in pkgs}
    hashes = {n: hashlib.sha256(t.encode()).hexdigest()[:10] for n, t in texts.items()}
    dup_hash = len(set(hashes.values())) != len(hashes)
    worst = 0.0
    names = list(texts)
    for i in range(len(names)):
        for j in range(i + 1, len(names)):
            r = difflib.SequenceMatcher(None, texts[names[i]], texts[names[j]]).ratio()
            worst = max(worst, r)
    print(f"{artifact}: identical-hash collision={dup_hash}, "
          f"max pairwise similarity={worst:.3f}")

code = (
    "from task_factory import catalog\n"
    "seen = {}\n"
    "coll = []\n"
    "for t in catalog.TASKS:\n"
    "    for e in t.edits:\n"
    "        key = (e.path, e.anchor)\n"
    "        if key in seen:\n"
    "            coll.append((t.task_id, seen[key], e.path))\n"
    "        seen[key] = t.task_id\n"
    "print('tasks:', len(catalog.TASKS), 'unique ids:', len({t.task_id for t in catalog.TASKS}))\n"
    "print('total edits:', sum(len(t.edits) for t in catalog.TASKS))\n"
    "print('anchor collisions across tasks:', coll)\n"
)
p = run([PY, "-c", code])
print(p.stdout or p.stderr)

# ---------------------------------------------------------------- P5
h("P5 — determinism: generate click-001 twice, compare artifacts")
with tempfile.TemporaryDirectory(prefix="gen-") as td:
    outs = []
    for i in (1, 2):
        out = Path(td) / f"out{i}"
        p = run([PY, "-m", "task_factory", "generate", "--repo", str(ROOT / "base-click"),
                 "--task", "click-001-truncate-middle", "--out", str(out)])
        print(f"run{i}: exit={p.returncode}  last line: {p.stdout.strip().splitlines()[-1] if p.stdout.strip() else ''}")
        outs.append(out / "click-001-truncate-middle")
    for rel in ("instruction.md", "task.toml", "solution/reference.patch",
                "tests/test_feature.py", "tests/test.sh"):
        a = (outs[0] / rel).read_bytes()
        b = (outs[1] / rel).read_bytes()
        print(f"{rel}: identical={a == b}")
    # also compare freshly generated vs the shipped package
    shipped = ROOT / "tasks" / "click-001-truncate-middle"
    for rel in ("instruction.md", "solution/reference.patch", "tests/test_feature.py"):
        a = (outs[0] / rel).read_bytes()
        b = (shipped / rel).read_bytes()
        print(f"fresh-vs-shipped {rel}: identical={a == b}")

print("\nPROBES DONE")
