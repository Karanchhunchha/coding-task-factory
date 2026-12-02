#!/usr/bin/env python3
"""Check that this project's deliverables exist and are non-empty.

Adapted from the Harness² adoption TEMPLATE starter for the Innodata
Coding Task Factory re-test. With no arguments it checks the project's
standard deliverable set; with arguments it checks exactly those paths.

Usage: python check_deliverables.py [<path> ...]
Prints one line per path ("OK <path>" / "MISSING <path>") and exits 0
only if every path exists and is non-empty.
"""

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]  # project root

DEFAULT_DELIVERABLES = [
    "README.md",
    "REPORT.md",
    "SLIDE_OUTLINE.md",
    "BASELINE.txt",
    "validate_all.py",
    "factory/pyproject.toml",
    "factory/tests/test_factory.py",
    "validation/harness_output.txt",
    "validation/harness_report.json",
    "validation/factory_tests_output.txt",
    "validation/mining_report.json",
    "RETEST_REPORT.md",
]


def main(argv: list[str]) -> int:
    paths = argv or [str(ROOT / p) for p in DEFAULT_DELIVERABLES]
    # every task package must also ship its full file set
    if not argv:
        for pkg in sorted((ROOT / "tasks").iterdir()):
            if pkg.is_dir():
                for rel in (
                    "instruction.md", "REQUIREMENTS.md", "task.toml", "README.md",
                    "environment/Dockerfile", "solution/solve.sh",
                    "solution/reference.patch", "solution/README.md",
                    "tests/test.sh", "tests/test_feature.py",
                    "tests/regression_files.txt", "tests/run_regression.sh",
                    "validation/validation_report.json", "validation/run_log.txt",
                ):
                    paths.append(str(pkg / rel))
    missing = 0
    for raw in paths:
        path = Path(raw)
        if path.is_file() and path.stat().st_size > 0:
            print(f"OK {raw}")
        else:
            print(f"MISSING {raw}")
            missing += 1
    return 0 if missing == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
