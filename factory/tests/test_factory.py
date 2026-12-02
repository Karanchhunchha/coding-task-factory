"""Tests for the Coding Task Factory itself."""
import json, sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

import pytest
from task_factory import catalog, harbor
from task_factory.miner import mine
from task_factory.validator import validate_task

ROOT = Path(__file__).resolve().parents[2]
BASE = ROOT / "base-click"

def test_catalog_has_eight_unique_tasks():
    ids = [t.task_id for t in catalog.TASKS]
    assert len(ids) == 8 and len(set(ids)) == 8

def test_every_task_has_tests_and_regression():
    for t in catalog.TASKS:
        assert t.feature_tests.count("def test_") >= 4
        assert len(t.regression_files) >= 1
        for rf in t.regression_files:
            assert (BASE / rf).exists(), rf

def test_anchors_are_unique_in_baseline():
    for t in catalog.TASKS:
        for e in t.edits:
            text = (BASE / e.path).read_text(encoding="utf-8")
            assert text.count(e.anchor) == 1, (t.task_id, e.path)

def test_miner_finds_api_surface_and_baseline():
    info = mine(BASE)
    assert info["baseline_commit"] and len(info["baseline_commit"]) == 40
    assert info["public_symbol_count"] > 50
    assert info["test_file_count"] > 20
    assert "src/click/core.py" in info["api_surface"]

def test_miner_discovers_any_src_package(tmp_path):
    # The miner used to hardcode src/click; it must discover whatever
    # package lives under src/ (generality proof uses itsdangerous).
    pkg = tmp_path / "src" / "acme"
    pkg.mkdir(parents=True)
    (pkg / "core.py").write_text(
        "class Widget:\n    pass\n\n\ndef make_widget():\n    return Widget()\n")
    (tmp_path / "tests").mkdir()
    info = mine(tmp_path)
    assert info["api_surface"]["src/acme/core.py"] == ["Widget", "make_widget"]
    assert info["public_symbol_count"] == 2

def test_harbor_emit_layout(tmp_path):
    t = catalog.TASKS[0]
    rep = {"valid": True}
    pkg = harbor.emit(t, tmp_path, "deadbeef", "diff --git a/x b/x\n", rep, "log")
    for rel in ("instruction.md", "task.toml", "environment/Dockerfile",
                "solution/solve.sh", "solution/reference.patch",
                "tests/test.sh", "tests/test_feature.py",
                "validation/validation_report.json"):
        assert (pkg / rel).exists(), rel
    import tomllib
    with open(pkg / "task.toml", "rb") as f:
        meta = tomllib.load(f)
    assert meta["metadata"]["base_commit"] == "deadbeef"
    assert "/logs/verifier/reward.txt" in (pkg / "tests" / "test.sh").read_text()

def test_harbor_emit_custom_repo(tmp_path):
    # The emitter is repo-parameterised (generality proof): a non-Click
    # repo must land in the spec, task.toml, Dockerfile and scripts,
    # while the defaults reproduce the Click packages byte-for-byte
    # (covered by the shipped packages + validate_all).
    t = catalog.TASKS[0]
    pkg = harbor.emit(t, tmp_path, "cafef00d", "diff --git a/x b/x\n",
                      {"valid": True}, "log",
                      repo_label="acme/widgets",
                      repo_url="https://example.com/widgets",
                      repo_tag="widgets", src_dir="widgets-src")
    toml_text = (pkg / "task.toml").read_text()
    assert 'base_repo = "https://example.com/widgets"' in toml_text
    assert 'base_commit = "cafef00d"' in toml_text
    assert '"widgets"' in toml_text
    assert "acme/widgets @ cafef00d" in (pkg / "instruction.md").read_text()
    dockerfile = (pkg / "environment" / "Dockerfile").read_text()
    assert "widgets-src" in dockerfile and "acme/widgets" in dockerfile
    assert "widgets-src" in (pkg / "solution" / "solve.sh").read_text()

# --- CLI robustness regression tests (RETEST_REPORT defects D1-D4) ---
from task_factory import cli
from task_factory.cli import UsageError, _selected

def test_selected_default_is_all_tasks():
    # --count omitted (None) keeps the historical default: every task.
    assert _selected(None, None) == list(catalog.TASKS)

def test_selected_count_slices_from_front():
    assert _selected(2, None) == list(catalog.TASKS)[:2]
    assert _selected(len(catalog.TASKS), None) == list(catalog.TASKS)

@pytest.mark.parametrize("bad", [0, -1, -3, 9, 99])
def test_selected_rejects_out_of_range_count(bad):
    # D1: 0 used to silently mean "all"; negatives sliced from the end.
    with pytest.raises(UsageError):
        _selected(bad, None)

def test_selected_unknown_task_is_usage_error():
    # D2: unknown --task used to crash with a raw KeyError.
    with pytest.raises(UsageError):
        _selected(None, "no-such-task")

def test_cli_count_zero_exits_nonzero(tmp_path, capsys):
    rc = cli.main(["generate", "--repo", str(BASE),
                   "--out", str(tmp_path / "out"), "--count", "0"])
    assert rc != 0
    assert "Traceback" not in capsys.readouterr().err

def test_cli_negative_count_exits_nonzero():
    rc = cli.main(["validate", "--repo", str(BASE), "--count", "-1"])
    assert rc != 0

def test_cli_generate_missing_repo_clean_error(tmp_path, capsys):
    # D2: nonexistent --repo used to crash with FileNotFoundError traceback.
    rc = cli.main(["generate", "--repo", str(tmp_path / "nope"),
                   "--out", str(tmp_path / "out")])
    assert rc != 0
    err = capsys.readouterr().err
    assert "does not exist" in err and "Traceback" not in err

def test_cli_unknown_task_clean_error(capsys):
    rc = cli.main(["validate", "--repo", str(BASE), "--task", "no-such-task"])
    assert rc != 0
    err = capsys.readouterr().err
    assert "unknown task" in err and "Traceback" not in err

def test_cli_mine_missing_repo_exits_nonzero(tmp_path):
    # D3: mine used to exit 0 on a nonexistent repo.
    assert cli.main(["mine", "--repo", str(tmp_path / "nope")]) != 0

def test_cli_mine_non_git_dir_exits_nonzero(tmp_path):
    # D3: mine used to exit 0 on a non-git directory.
    assert cli.main(["mine", "--repo", str(tmp_path)]) != 0

def test_cli_mine_valid_repo_still_ok():
    assert cli.main(["mine", "--repo", str(BASE)]) == 0

def test_cli_validate_count_one_still_works():
    # Valid explicit count must keep working end-to-end after the D1 fix.
    assert cli.main(["validate", "--repo", str(BASE), "--count", "1"]) == 0

def test_validate_task_refuses_scratch_inside_repo(tmp_path):
    # D4: scratch workdir inside the base repo would make copytree recurse
    # into itself; the validator must refuse up front.
    repo = tmp_path / "repo"
    repo.mkdir()
    with pytest.raises(ValueError):
        validate_task(repo, catalog.TASKS[0], repo / "scratch")

@pytest.mark.parametrize("task", catalog.TASKS, ids=[t.task_id for t in catalog.TASKS])
def test_task_validates_end_to_end(task, tmp_path):
    rep = validate_task(BASE, task, tmp_path)
    assert rep["fail_before"]["ok"], rep["fail_before"]["log_tail"]
    assert rep["pass_after"]["ok"], rep["pass_after"]["log_tail"]
    assert rep["regression"]["ok"], rep["regression"]["log_tail"]
    assert rep["valid"] is True
    json.dumps(rep)  # report must be JSON-serialisable
