# Detailed Report — Coding Task Factory
### Innodata AI Hackathon (Hack2Skill), Challenge 01 · Team: Karan Chhunchha

## 1. Problem statement

AI coding agents are only as measurable as the tasks used to evaluate and
train them. The bottleneck is task supply: realistic feature-development
tasks that are (a) grounded in a real codebase, (b) solvable, and
(c) verifiably graded. Hand-authoring does not scale, and naive generation
produces tasks whose tests pass before any work is done, whose reference
solutions are broken, or which silently break existing behaviour. This
project builds a **Coding Task Factory**: an automated pipeline that
generates such tasks from a supplied repository and *proves* each task
valid before accepting it.

## 2. Approach

**Base repository.** pallets/click (Python), baseline commit
`08b803cf32ceb2ae6a772c62d5da42757a897d44`. Click was chosen for its clean
API surface, large existing test suite (regression evidence), and pure
-Python portability.

**Pipeline.**
1. *Mining* (`miner.py`): git history, AST extraction of every public
   symbol per module, and a full test inventory establish what the repo
   already does — feature candidates are genuine gaps in that surface.
2. *Task definition* (`catalog.py`): each task is data — a precise feature
   brief, acceptance criteria, feature tests, a regression file set, and
   the reference implementation expressed as anchored source edits
   (each anchor must occur exactly once in the baseline, or generation
   aborts — baseline drift can never produce a silent bad task).
3. *Patch generation*: edits are applied to a scratch git clone and
   `git diff` is captured as the reference patch. The patch is a product
   of the pipeline, never hand-written.
4. *Harbor packaging* (`harbor.py`): packages follow the Harbor task
   architecture (instruction, task.toml, environment/Dockerfile,
   solution oracle, tests verifier writing a numeric reward to
   `/logs/verifier/reward.txt`), targeting Harbor v0.25.x conventions.
5. *Validation* (`validator.py` + `validate_all.py`): a three-gate
   protocol — feature tests must fail on the pristine baseline, must pass
   with the reference patch, and the named existing tests must still pass.
   An independent harness repeats the whole check using only the shipped
   package files and a fresh clone.

**Generated tasks (8)** — across seven subsystems: `truncate_middle`
(utils), `SeparatedList` param type (types), `Result` line views
(testing), `HelpFormatter.write_table` (formatting), `Group` command
aliases (core), `EnumType` param type (types), `termui.Spinner`
(termui), and a `Group` **default command** (core, hard — it changes
`Group.__init__`/`parse_args`/`resolve_command` while keeping
`--help`, unknown options, known commands and no-default groups
behaviourally unchanged). Difficulty mix: 2 easy, 5 medium, 1 hard.
The three later tasks write their feature tests with imports inside
the test functions, so their fail-before gate fails with real
assertion/TypeError failures rather than collection errors.

**Generality.** The same pipeline was also run against a second
repository, pallets/itsdangerous (see §3 and `generality/`). Two
factory components that were Click-shaped — the miner (hardcoded
`src/click`) and the Harbor emitter (hardcoded Click strings) — were
generalised; Click's mined report and regenerated packages were
verified byte-identical afterwards.

## 3. Evidence (all numbers from runs executed in this workspace)

Click (the submission):

- Generation run: 8/8 tasks VALID (fail-before rc 1–2, pass-after rc 0,
  regression rc 0 for every task).
- Independent harness (`validation/harness_output.txt`): 8/8 packages
  VALID, including `git apply` of each shipped `reference.patch` (rc 0).
- Feature tests passing after the reference: 43 total (6/5/4/4/5/6/7/6).
- Regression tests passing: 1,542 total across packages (7; 743;
  65 + 1 skipped; 47; 228 + 1 xfailed; 69; 264 + 23 skipped;
  119 + 1 xfailed) — the reference implementations break nothing in
  the covered existing suites.
- Factory test suite: 32 passed, covering mining (including a
  package-discovery generality test), catalog integrity, anchor
  uniqueness, Harbor layout/TOML validity, repo-parameterised
  emission, CLI robustness, and end-to-end re-validation of all
  eight tasks.
- Per-package machine-readable evidence:
  `tasks/*/validation/validation_report.json` and `run_log.txt`.
- The original five packages' numbers (24 feature / 1,090 regression,
  factory suite 10 at the time) were reproduced exactly by an
  independent hostile re-test before the catalog grew
  (`RETEST_REPORT.md`); those packages are byte-unchanged since, and
  their harness rows are identical in the 8-package run. The
  re-test's CLI findings were fixed and re-verified
  (`RETEST_FIXES.md`); a later rank-test pass grew the catalog and
  produced the numbers above (`RANK_TEST_REPORT.md`).

itsdangerous (generality proof, `generality/`):

- Mined: 22 public symbols, 5 test files, baseline
  `672971d66a2ef9f85151e53283113f33d642dabd`.
- 2/2 packages VALID in factory validation and in independent
  from-disk re-validation: 11 feature tests (5 + 6), 402 regression
  tests (231 + 171). Evidence: `generality/evidence/generality_report.json`.
- Combined across both repositories: **10 validated packages,
  54 feature tests, 1,944 regression passes.**

## 4. Limitations

- **No Docker in the build environment**, so no live Harbor trial was
  run; packages conform to Harbor's documented layout and verifier
  contract, and all non-container gates were executed locally. A
  `harbor run` pass on a Docker host remains to be done.
- The task catalog is curated from mined gaps (8 tasks for Click,
  2 for itsdangerous); fully automatic *invention* of feature briefs
  (e.g. LLM-proposed) is not claimed — definition is data-driven and
  human-seeded, generation, patching, packaging and validation are
  fully automated.
- Generality is demonstrated on exactly one additional repository
  (a small, pure-Python, src-layout project). Larger codebases, other
  layouts and other languages are untested.
- Two of the eight Click tasks fail the fail-before gate by collection
  ImportError (the feature symbol does not exist yet) rather than by
  assertion failure; the other six fail with real test failures. (The
  three newest tasks were written to fail by assertion/TypeError.)
- Validation uses the repo's own pytest suites; mutation testing of the
  feature tests (to measure their strictness) is future work.

## 5. Future work

- Run the packages under Harbor on a Docker host and publish trial
  results (oracle reward = 1 for all five).
- LLM-assisted candidate mining: propose briefs from issues/CHANGES,
  filtered through the same three-gate protocol (the gates, not the
  proposer, guarantee quality).
- Scale to more repositories (larger, multi-package, other layouts)
  and languages; add difficulty calibration by running real agents
  and recording pass rates.
- Mutation-test feature tests to reject weakly-specified tasks.

## 6. Deliverables in this repository

Factory source + tests, 8 validated Harbor task packages for Click,
2 validated generality packages for itsdangerous (`generality/`),
independent validation harness with saved output, mining reports,
README, this report, a slide outline and the full deck content
(`DECK.md`), plus the re-test and rank-test reports — all under a
clean local git history. Baseline and environment facts are recorded
in `BASELINE.txt` (and `generality/BASELINE.txt`).
