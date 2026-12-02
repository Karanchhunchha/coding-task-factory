# RANK-TEST REPORT — Innodata Challenge 01 "Coding Task Factory"

- **Role**: strict hackathon judge simulation (expert panel, ₹5,00,000 first prize, strong national field assumed)
- **Date**: 2026-12-02 · **Deadline**: 2026-12-06 · Nothing submitted, pushed, or emailed.
- **Method**: score against a rubric derived from Challenge 01's own requirements → fix the top rank-blocking gaps within local control → re-run the full verification battery fresh → re-score. All numbers below are from runs executed in this workspace.

---

## Phase 1 — Score before fixes

State scored: factory + 5 Click packages (24 feature / 1,090 regression, factory suite 27 after the re-test CLI fixes), README/REPORT/slide outline.

| # | Rubric item | Score | Evidence |
|---|---|---|---|
| 1 | Task realism & difficulty quality | **6/10** | Five genuine gaps in Click's surface across five subsystems, precise briefs with acceptance criteria. But 2 easy / 3 medium / 0 hard; all additive leaf features — no bugfix, refactor, or cross-cutting task; a top team would ship thornier tasks. |
| 2 | Verifiability rigour | **9/10** | Three-gate protocol executed twice (generation + independent from-disk harness), per-package JSON evidence, corruption/empty-patch probes caught, byte-deterministic regeneration, independent re-test reproduced every number. Deductions: 2/5 fail-before are collection ImportErrors; verifier reward ignores the regression gate; no mutation testing. |
| 3 | Automation depth | **5/10** | Mining, patch-via-git-diff, Harbor emission and validation are real, deterministic machinery. But task *invention* (briefs, edits, tests) is hand-authored catalog data — "5 hand-tuned tasks behind a CLI" is half true. No candidate generation from issues/history. |
| 4 | Harbor conformance | **6/10** | Layout, task.toml and verifier contract match the documented v0.25.x architecture. But never executed under Harbor (no Docker in the VM), the Dockerfile needs an externally supplied `click-src/` context, and instruction.md is duplicated as REQUIREMENTS.md. |
| 5 | Scale & generality | **4/10** | 5 tasks, 1 repo, 1 language. Generality ("point it at another repo") asserted in the docs but never demonstrated; `harbor.py` hardcodes Click strings — and, found during this pass, `miner.py` hardcodes `src/click` too. |
| 6 | Presentation | **6/10** | README/REPORT honest and evidence-backed. But the deck is a 12-line outline (no content, no speaker notes), and README's factory-suite figure is stale ("10 passed"; actual 27) — exactly the kind of crack a technical judge finds. |
| | **Overall** | **36/60** | |

**Rank-blocking gaps, by impact:** (G1) scale — only 5 tasks, none hard; (G2) generality undemonstrated and partly untrue in code (miner + emitter hardcoded); (G3) presentation — outline-only deck, one stale number; (G4) no Harbor execution proof — *not fixable locally* (no Docker), mitigation only; (G5) fail-before quality on 2/5 tasks (collection errors).

---

## Phase 2 — Fixes applied (all additive; the original 5 packages are byte-unchanged — `git status` shows 0 modified files under them)

1. **Catalog grew 5 → 8 Click tasks** (attacks G1, G5). Three new tasks, each passing the same three-gate validation at generation:
   - `click-006-enum-type` (medium) — `EnumType` ParamType for Python Enums: 6 feature / 69 regression.
   - `click-007-termui-spinner` (medium) — `termui.Spinner` context manager: 7 feature / 264 regression (+23 skipped).
   - `click-008-group-default-command` (**hard**) — `Group(default_command=...)` touching `__init__`/`parse_args`/`resolve_command`, with negative-space acceptance criteria (`--help`, unknown options, known commands, no-default groups unchanged): 6 feature / 119 regression (+1 xfailed).
   - All three fail the fail-before gate with real assertion/TypeError failures (rc 1), not collection errors — imports are inside the test functions by design.
   - Factory tests updated where the growth legitimately changed them (catalog count 5→8; `--count` out-of-range set now starts above 8).
2. **Generality proven on a second repository** (attacks G2, and G1/G3 by evidence):
   - `miner.py` generalised from hardcoded `src/click` to src-layout package discovery; Click's mining output verified **identical on every field** afterwards; new factory test locks it in.
   - `harbor.py` repo-parameterised (`repo_label/repo_url/repo_tag/src_dir`); regenerating click-001 with defaults produced **byte-identical output on all 12 content files**.
   - Full factory run against **pallets/itsdangerous @ 672971d6**: 2 tasks from real mined gaps (`TimedSerializer.loads_with_age`; per-call serializer override for `Serializer.dumps/loads`), both **VALID in factory validation and in independent from-disk re-validation** — 11 feature / 402 regression. The second task's spec was corrected during validation to the library's own semantics ("override ≡ constructor-passed codec for one call"), and `load()` forwards the override only when given so `TimedSerializer.loads` is never broken. Full log: `generality/README.md`, evidence `generality/evidence/generality_report.json`.
3. **Presentation completed** (attacks G3): `DECK.md` — full 13-slide content with speaker notes (incl. an honest-boundaries slide and a generality slide); `SLIDE_OUTLINE.md` updated to match; README and REPORT rewritten to the final numbers throughout, with the superseded 5-task figures explicitly marked as re-verified history rather than silently replaced.

---

## Phase 3 — Re-score

| # | Rubric item | Before | After | Why it moved |
|---|---|---|---|---|
| 1 | Task realism & difficulty | 6 | **7** | 8 tasks / 7 subsystems, a genuinely hard cross-cutting task with negative-space criteria, 2 more real tasks on repo #2. Still all feature-additions — no bugfix/refactor/perf task. |
| 2 | Verifiability rigour | 9 | **9** | Same protocol, larger totals, 6/8 Click tasks now fail-before by real failures; original numbers independently reproduced pre-growth. Mutation testing and a regression-aware reward remain open. |
| 3 | Automation depth | 5 | **6** | Invention is still human-seeded (honest cap), but the machinery demonstrably transfers across repos end-to-end; the "hand-tuned tasks behind a CLI" critique no longer fits 10 tasks / 2 repos / one pipeline. |
| 4 | Harbor conformance | 6 | **6** | Layout/verifier unchanged and still unexecuted under Harbor — Docker absence is outside local control; not papered over. |
| 5 | Scale & generality | 4 | **7** | 5→10 packages, 1→2 repos, generality proven including from-disk re-validation, with byte-identical Click outputs after generalisation. Cap: second repo is small, pure-Python, same layout family. |
| 6 | Presentation | 6 | **8** | Full deck content + speaker notes; every number in README/REPORT current and cross-referenced. Remaining gap: content deck, not a rendered/designed slide file. |
| | **Overall** | **36/60** | **43/60** | **+7** |

## Final validation totals (fresh consolidated run after all changes)

| Check | Result |
|---|---|
| Factory test suite | **32 passed**, 0 failed |
| Independent harness (`validate_all.py`), Click | **8/8 packages VALID** (original 5 rows identical to before) |
| Click totals | **43 feature tests · 1,542 regression passes** |
| Generality runner (itsdangerous, factory + from-disk) | **2/2 packages VALID** |
| itsdangerous totals | **11 feature tests · 402 regression passes** |
| **Combined** | **10 packages · 54 feature tests · 1,944 regression passes** |
| Original 5 Click packages | **0 files modified** (git-verified) |

## Honest remaining gaps

1. **No `harbor run` trial** — Docker is unavailable in this VM (`docker: command not found`). Packages follow Harbor v0.25.x's documented layout and verifier contract; a trial run on a Docker host (expected oracle reward 1.0 × 10) is the single largest remaining differentiator and the first thing to do on a Docker-capable machine.
2. **Submission channel** — the Hack2Skill submission form for this initiative was not yet configured on the dashboard at last check; the deck template + detailed report are the named artifacts, and `REPORT.md`/`DECK.md` are ready to drop into them.
3. Task invention remains human-seeded; no difficulty calibration from real agent runs; no mutation testing of feature tests.

## Competitiveness statement (no guarantee)

On **verification rigour per task**, this entry is at the top of what can be demonstrated without Docker: a three-gate protocol, an independent from-disk harness, corruption probes, deterministic regeneration, and a cross-repository proof — with every number reproducible from saved evidence. That profile is credibly **finalist-tier** for Challenge 01. What would still beat it: (a) an equally rigorous entry **with** a real `harbor run` log; (b) an entry whose tasks are *invented* automatically at much larger scale (dozens of tasks) and survive equally strict validation; (c) an entry that adds measured agent pass-rates (difficulty calibration) on top of validity. Against a typical field of plausible-but-unverified task dumps, this entry's proof discipline is its edge.
