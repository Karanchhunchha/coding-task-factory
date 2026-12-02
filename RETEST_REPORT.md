# RETEST REPORT — Innodata "Coding Task Factory" (independent hostile re-test)

- **Reviewer**: independent re-test agent (not the builder), Harness²-style pack in `retest_harness/`
- **Date**: 2026-12-02 · **Base repo**: pallets/click @ `08b803cf32ceb2ae6a772c62d5da42757a897d44`
- **Rule applied**: every number below was run fresh in this session; builder logs were treated as claims, not evidence. Raw outputs: `retest_harness/evidence/`

## Failure hypotheses proposed before probing (Propose)

1. Shipped `validation_report.json` numbers are stale or inflated vs a fresh run.
2. A patch applies only because the harness clones the pre-patched working tree (not the true baseline).
3. Fail-before is a collection error that would also "fail" for the wrong reason after patching.
4. The 5 tasks are near-duplicates (template with renamed symbols).
5. The harness would pass a corrupted/empty patch (verifier theatre).
6. CLI input handling silently does the wrong thing on edge values (count 0, negatives, bad paths).
7. Generation is non-deterministic, so shipped packages can't be reproduced.

Hypotheses 1–5 and 7 were **refuted** by fresh runs. Hypothesis 6 was **confirmed** (defects D1–D4 — CLI robustness only; no shipped package is affected).

## Fresh re-runs (Step 1)

| Check | Claimed | Fresh (this session) | Match |
|---|---|---|---|
| Factory pytest suite | 10 passed, 0 failed | **10 passed in 9.44s** | ✅ exact |
| `validate_all.py` | 5/5 VALID | **5/5 VALID, exit 0**; regenerated `harness_report.json` byte-identical to the shipped one | ✅ exact |
| Independent retest (`retest_harness/scripts/retest.py`, own implementation) | — | **5/5 VALID, 0 mismatches** | ✅ |
| Feature tests pass-after (total) | 24 | **24** | ✅ exact |
| Regression passes (total) | 1,090 | **1,090** | ✅ exact |
| Baseline commit | `08b803cf…7a897d44` | `base-click` HEAD = same; fresh clones land on same commit; every `task.toml` matches `BASELINE.txt` | ✅ exact |

## Per-task × per-check table (fresh vs claimed)

Checks: (a) Harbor layout 14 files present & non-empty · (b) `task.toml` parses, `base_commit` = BASELINE · (c) `reference.patch` applies to a fresh clone at baseline · (d) feature tests fail on base (rc) / pass after patch (count) · (e) regression selection passes (count, incl. skipped/xfailed) · (f) shipped `validation_report.json` matches fresh run

| Task | (a) Layout | (b) TOML | (c) Patch rc | (d) Fail-before rc (claimed) | (d) Feature passed (claimed) | (e) Regression passed (claimed) | (f) Mismatches |
|---|---|---|---|---|---|---|---|
| click-001-truncate-middle | 14/14 ✅ | ✅ | 0 | 2 (2) | 6 (6) | 7 (7) | 0 |
| click-002-separated-list-type | 14/14 ✅ | ✅ | 0 | 2 (2) | 5 (5) | 743 (743) | 0 |
| click-003-result-lines | 14/14 ✅ | ✅ | 0 | 1 (1) | 4 (4) | 65 +1 skipped (65 +1 skipped) | 0 |
| click-004-formatter-write-table | 14/14 ✅ | ✅ | 0 | 1 (1) | 4 (4) | 47 (47) | 0 |
| click-005-group-command-aliases | 14/14 ✅ | ✅ | 0 | 1 (1) | 5 (5) | 228 +1 xfailed (228 +1 xfailed) | 0 |
| **Totals** | **70/70 files** | **5/5** | **5/5 rc 0** | **2/2/1/1/1** | **24 (24)** | **1,090 (1,090)** | **0** |

Note on fail-before quality: click-001/002 fail by collection `ImportError` (feature symbol absent — the correct reason); click-003/004/005 fail with real assertion/`AttributeError`/`TypeError` failures (4, 4, 5 tests). No package "fails" for an unrelated reason, and all pass after the patch.

## Hostile probes (Step 2) — evidence in `retest_harness/evidence/probes_output.txt`, `probes_extra.txt`

| Probe | Result |
|---|---|
| Corrupted `reference.patch` (garbage hunk appended, isolated /tmp copy) | **Caught** — `validate_all.py` exit 1, patch rc 128, package INVALID |
| Emptied `reference.patch` (isolated /tmp copy) | **Caught** — exit 1, package INVALID |
| Task distinctness | **Genuinely distinct** — no hash collisions; max pairwise similarity: instruction.md 0.220, feature tests 0.180, patches 0.206; 5 unique task ids, 9 catalog edits, **0 anchor collisions** across tasks |
| Determinism | **Byte-identical** — generating click-001 twice yields identical instruction/toml/patch/tests; fresh generation is also byte-identical to the shipped package artifacts |
| `mine` on nonexistent path / non-git dir | Exits **0** with `git_error` + null baseline in JSON (see D3) |
| `generate` on nonexistent repo | Unhandled `FileNotFoundError` traceback (see D2) |
| `validate --task no-such-task` | Unhandled `KeyError` traceback (see D2) |
| `--count 0` | Silently selects **all 5 tasks** (see D1) |
| `--count -1` / `-3` | Silently selects 4 / 2 tasks via slice semantics (see D1) |
| `validate --repo /tmp` (repo = ancestor of temp workdir) | Recursive `copytree` blow-up, `shutil.Error: File name too long` (see D4) |

## Defects found

| ID | Severity | Defect | Evidence |
|---|---|---|---|
| D1 | **Moderate** | CLI `--count` is not validated: `tasks[:count] if count else tasks` makes `--count 0` mean "all tasks", and negative counts slice from the end (`-1` → 4 tasks, `-3` → 2). A judge or script asking for 0 tasks would silently generate/validate everything. | `probes_output.txt` P1/P2c |
| D2 | Minor | No clean CLI error handling: nonexistent `--repo` crashes `generate` with a raw `FileNotFoundError` traceback; unknown `--task` crashes with a raw `KeyError` traceback instead of a usage error + non-zero exit message. | `probes_extra.txt` P2d/P2e |
| D3 | Minor | `mine` exits 0 on a nonexistent or non-git repo (failure is only visible inside the JSON as `git_error`/`baseline_commit: null`); `generate` then proceeds with baseline `"unknown"` until it crashes (D2). Exit-code-driven automation would be misled. | `probes_output.txt` P2a/P2b |
| D4 | Low (edge) | `validator.validate_task` copies the repo into a temp dir without excluding the temp location; pointing `--repo` at an ancestor of the system temp dir (e.g. `/tmp`) recurses into its own workdir until path-length failure. Not reachable with a normal repo checkout. | `probes_extra.txt` P2f |
| D5 | Info (pre-admitted) | No Docker in this VM, so no Harbor container trial was executed — by the builder or by me. Packages follow the documented Harbor v0.25.x layout; the Dockerfile expects a `click-src/` build context supplied by the task consumer. The one remaining external verification is a `harbor run` on a Docker host. | BASELINE.txt, README/REPORT limitations |

No defects were found in any shipped task package, patch, test, or reported number. Nothing in the build was modified during this re-test (corruption probes ran on /tmp copies only; `validate_all.py` regenerating its own `validation/harness_report.json` produced a byte-identical file).

## Harness-loop lessons (Compose — also written to `retest_harness/LongTermMEMORY.md`)

- Numbers that survive an independent re-implementation of the checker (not just a re-run of the builder's own harness) are the only numbers worth submitting.
- The builder's harness genuinely catches corrupted and empty patches — verifier theatre was the first hypothesis and it failed.
- CLI edge semantics (`count=0`, negatives) are where "works on the happy path" builds bleed credibility with technical judges; validate argument domains at the boundary.
- Deterministic generation (byte-identical re-generation vs shipped artifacts) is strong submission evidence and cheap to probe.

## Final verdict

**Submission-ready: YES** — for the Coding Task Factory deliverable as scoped (factory + 5 validated Harbor-layout packages + evidence + docs).

- Every claimed number (5/5 VALID, 24 feature, 1,090 regression, factory 10/10, baseline commit, per-task rc's and skipped/xfailed counts) was reproduced exactly by fresh runs, including by an independent re-implementation of the validation protocol.
- Defects D1–D4 are real but confined to CLI argument/error handling; they do not touch any shipped package or number. Fixing D1+D2 before submission is recommended polish (a stricter judge may probe the CLI), not a blocker.
- Remaining external step (unchanged from the build's own disclosure): one `harbor run` pass on a Docker-capable host, and the Hack2Skill submission form itself (not yet configured on the event dashboard).
