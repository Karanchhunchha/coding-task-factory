# Long-term memory — Innodata re-test harness

## Claims under test (seeded from the build, 2026-12-02 — UNVERIFIED until probed)

- Claimed: 5/5 task packages VALID (independent harness `validate_all.py`).
- Claimed: 24 feature tests pass-after in total (per task: 6 / 5 / 4 / 4 / 5).
- Claimed: 1,090 regression tests pass in total (per task: 7 / 743 / 65 / 47 / 228;
  plus 1 skipped on click-003 and 1 xfailed on click-005).
- Claimed: factory pytest suite 10 passed, 0 failed.
- Claimed: base repo pallets/click at baseline commit
  `08b803cf32ceb2ae6a772c62d5da42757a897d44` (BASELINE.txt + every task.toml).
- Claimed: fail-before exit codes per task: 2 / 2 / 1 / 1 / 1; patch-apply rc 0;
  pass-after rc 0; regression rc 0 for all 5.
- Known admitted boundary (from build README/REPORT): Docker unavailable in
  this VM, so no Harbor container trial was run — packages follow the
  documented Harbor v0.25.x layout only.

## Lessons (evidence-backed, from the 2026-12-02 re-test — see RETEST_REPORT.md)

- **cue**: When a build reports validation numbers from its own harness
  **lesson**: Re-implement the checker independently before trusting them. Here the independent re-implementation (`scripts/retest.py`) reproduced the builder's numbers exactly — 5/5 VALID, feature 24, regression 1,090, factory pytest 10/10, 0 mismatches across 5 packages — which is what makes them submission-grade evidence.
- **cue**: When a verifier/harness might be theatre
  **lesson**: Probe it with corrupted and emptied artifacts on isolated copies. `validate_all.py` caught both (exit 1, patch rc 128, INVALID) in the 2026-12-02 probe — the harness is real.
- **cue**: When a CLI takes a count/index argument
  **lesson**: Probe 0 and negatives explicitly. This factory's `_selected` treats `--count 0` as "all tasks" (falsy bug) and negative counts as end-slices (-1 → 4 tasks) — happy-path tests (factory suite: 10/10) never touched the domain edges. Defect D1, Moderate.
- **cue**: When generation claims reproducibility
  **lesson**: Re-generate and byte-compare against the shipped artifacts. Here two fresh generations of click-001 were byte-identical to each other AND to the shipped package — determinism confirmed, not assumed.
- **cue**: When tasks are machine-generated from one template
  **lesson**: Measure pairwise similarity instead of eyeballing. Max similarity was 0.220 (instructions) / 0.180 (tests) / 0.206 (patches) with 0 anchor collisions — genuinely distinct tasks, proven rather than asserted.
