# Coding Task Factory

**An automated factory that turns a real repository into validated, Harbor-format coding tasks — each one *proven* valid before it ships: feature tests that fail before the reference patch, pass after it, and a regression suite that still passes.**

Built for the **Innodata AI Hackathon (Hack2Skill), Challenge 01** · Team: Karan Chhunchha

[![Harbor format](https://img.shields.io/badge/Harbor-v0.25.x-blue)](HARBOR_TRIAL.md)
[![Validated packages](https://img.shields.io/badge/validated%20packages-10-brightgreen)](tasks/)
[![Feature tests](https://img.shields.io/badge/feature%20tests-54-brightgreen)](validation/harness_output.txt)
[![Regression passes](https://img.shields.io/badge/regression%20passes-1%2C944-brightgreen)](validation/harness_report.json)
[![Factory test suite](https://img.shields.io/badge/factory%20suite-32%2F32-brightgreen)](validation/factory_tests_output.txt)
[![Python](https://img.shields.io/badge/Python-3.12-blue)](factory/pyproject.toml)

### ⚖️ Quick links for judges

📺 [Demo video](https://drive.google.com/file/d/1KGufih5qbBMqj-k50n33LCZUrRt1oan1/view?usp=drivesdk) · 📋 [Full report](REPORT.md) · 📑 [Deck](DECK.md) · 🔍 [Re-test report](RETEST_REPORT.md) · 🏆 [Rank-test report](RANK_TEST_REPORT.md) · 🐳 [Harbor trial](HARBOR_TRIAL.md) · ⚙️ [CI Actions](https://github.com/Karanchhunchha/coding-task-factory/actions/workflows/harbor-trial.yml)

**Every number in this README has a proof link.** See the [Proof & Verification Checklist](#proof--verification-checklist) — each claim, its status, and the exact evidence file behind it.

### Contents

- [Why this matters](#why-this-matters)
- [Results at a glance](#results-at-a-glance)
- [Task catalog](#task-catalog)
- [How it works](#how-it-works)
- [Generality: the same factory on a second repository](#generality-the-same-factory-on-a-second-repository)
- [Verify it yourself](#verify-it-yourself)
- [Proof & Verification Checklist](#proof--verification-checklist)
- [Harbor container trial (CI)](#harbor-container-trial-ci)
- [Repository map](#repository-map)
- [Documentation](#documentation)
- [Honest boundaries](#honest-boundaries)
- [Why this wins](#why-this-wins)

---

## Why this matters

Benchmarks and training pipelines for coding agents starve for *realistic, verifiable* feature-development tasks. Hand-writing them is slow, and unverified tasks are worse than none: a task whose tests pass on the unmodified repo, or whose "solution" doesn't actually work, silently poisons every evaluation built on it.

The factory's answer: **don't just generate tasks — prove each one valid.** Every package this factory emits carries its own machine-checked evidence, produced twice: once at generation, and once by an independent harness that trusts nothing but the shipped files.

## Results at a glance

| | |
|---|---|
| Base repositories | pallets/click · pallets/itsdangerous |
| Validated Harbor packages | **10** (8 click + 2 itsdangerous), all **VALID** under independent from-disk re-validation |
| Feature tests (pass-after) | **54** |
| Regression test passes | **1,944** |
| Validity protocol | 3 gates per package — fail-before / pass-after / regression |
| Factory's own test suite | **32/32 passed** |
| Package format | Harbor v0.25.x documented layout + verifier contract |

Base baselines (pinned in every package): click @ `08b803cf32ceb2ae6a772c62d5da42757a897d44` (see `BASELINE.txt`) · itsdangerous @ `672971d66a2ef9f85151e53283113f33d642dabd`.

## Task catalog

### pallets/click — 8 packages in [`tasks/`](tasks/)

| Task | Feature | Module | Difficulty | Feature tests | Regression passes |
|---|---|---|---|---|---|
| click-001-truncate-middle | `truncate_middle` — middle-truncate long paths/labels to an exact width | `click.utils` | easy | 6 | 7 |
| click-002-separated-list-type | `SeparatedList` — a new `ParamType` turning `a, b,,c` into `['a','b','c']`, usable as an option type | `click.types` | medium | 5 | 743 |
| click-003-result-lines | `Result.stdout_lines` / `stderr_lines` / `output_lines` — line views on test results | `click.testing` | easy | 4 | 65 (+1 skipped) |
| click-004-formatter-write-table | `HelpFormatter.write_table` — aligned plain-text tables in help output | `click.formatting` | medium | 4 | 47 |
| click-005-group-command-aliases | `Group(aliases={'ls': 'list'})` — resolves aliases without polluting help/listing | `click.core` | medium | 5 | 228 (+1 xfailed) |
| click-006-enum-type | `EnumType` — a `ParamType` converting Python `Enum` member names to members (case-insensitive by default), with info-dict, metavar and shell completion | `click.types` | medium | 6 | 69 |
| click-007-termui-spinner | `Spinner` — a context-manager spinner with deterministic, thread-free step methods for testing | `click.termui` | medium | 7 | 264 (+23 skipped) |
| click-008-group-default-command | `Group(default_command='run')` — routes no-arg and unknown-first-token invocations to a default subcommand, while `--help`, unknown options and known commands behave exactly as before | `click.core` | **hard** | 6 | 119 (+1 xfailed) |
| **Subtotal** | | | | **43** | **1,542** |

### pallets/itsdangerous — 2 packages in [`generality/tasks/`](generality/tasks/)

| Task | Feature | Feature tests | Regression passes |
|---|---|---|---|
| itsdangerous-001-loads-with-age | `TimedSerializer.loads_with_age` | 5 | 231 |
| itsdangerous-002-per-call-serializer | `Serializer` per-call codec override for `dumps`/`loads` | 6 | 171 |
| **Subtotal** | | **11** | **402** |

Each package lives in its own folder with spec (`instruction.md`, `REQUIREMENTS.md`), `task.toml`, reference patch, feature tests, regression manifest, and `validation/` evidence.

## How it works

```mermaid
flowchart LR
    A["Real repository<br/>(pinned baseline commit)"] --> B["Miner<br/>git history + AST API surface<br/>+ test inventory"]
    B --> C["Catalog<br/>task = data: brief, criteria,<br/>anchored source edits"]
    C --> D["Emitter<br/>Harbor task package<br/>patch captured via git diff"]
    D --> E{"Gate 1 · Fail-before<br/>feature tests on pristine<br/>baseline MUST fail"}
    E --> F{"Gate 2 · Pass-after<br/>reference patch applied,<br/>feature tests MUST pass"}
    F --> G{"Gate 3 · Regression<br/>existing repo tests<br/>MUST still pass"}
    G --> H["Validated package<br/>+ validation evidence"]
    H --> I["Independent harness<br/>re-validates FROM DISK<br/>fresh clone + git apply"]
```

1. **Mine** — `factory mine` extracts the baseline commit, recent history, every public class/function per module (AST), and the test inventory. Feature candidates are genuine *gaps* in that mined surface (e.g. `types.py` has `Choice`/`Tuple` but no delimited-list type).
2. **Define** — each catalog task carries a precise brief, acceptance criteria, and its reference implementation expressed as anchored source edits. **Each anchor must occur exactly once in the baseline, or generation fails loudly** — a drifted baseline can never silently produce a wrong patch.
3. **Generate the patch, don't write it** — the factory applies the edits to a scratch git clone and captures `git diff` as `solution/reference.patch`. A patch that doesn't apply cannot be emitted.
4. **Emit Harbor layout** — per the Harbor task docs (docs.harborframework.com/tasks/overview): `instruction.md`, `task.toml`, `environment/Dockerfile`, `solution/solve.sh` (oracle), `tests/test.sh` (verifier writing the numeric reward to `/logs/verifier/reward.txt`), plus this project's `REQUIREMENTS.md`, regression manifest and `validation/` evidence.
5. **Prove it — twice.** The three gates run at generation, then the independent harness (`validate_all.py`) re-validates every package from the shipped files alone: fresh clone, `git apply` of the shipped patch, gates re-run.

### The three gates

| Gate | Requirement |
|---|---|
| **Fail-before** | Feature tests run on the pristine baseline → **must fail** (the task is not already solved) |
| **Pass-after** | Reference patch applied → feature tests **must pass** (the task is solvable, the reference works) |
| **Regression** | Existing repo tests named in the package → **must pass** (the reference breaks nothing) |

Independent harness verdict — all 8 click packages (full output: [`validation/harness_output.txt`](validation/harness_output.txt)):

```
TASK                                   FAIL-BEFORE PATCH PASS-AFTER REGRESSION  VERDICT
click-001-truncate-middle                        2     0          0          0  VALID
click-002-separated-list-type                    2     0          0          0  VALID
click-003-result-lines                           1     0          0          0  VALID
click-004-formatter-write-table                  1     0          0          0  VALID
click-005-group-command-aliases                  1     0          0          0  VALID
click-006-enum-type                              1     0          0          0  VALID
click-007-termui-spinner                         1     0          0          0  VALID
click-008-group-default-command                  1     0          0          0  VALID
8/8 packages VALID (independent harness)
```

The original five packages' numbers (24 feature / 1,090 regression) were independently re-verified before the catalog grew — see [RETEST_REPORT.md](RETEST_REPORT.md). They are unchanged.

## Generality: the same factory on a second repository

The pipeline was run end-to-end against **pallets/itsdangerous** — see [`generality/`](generality/). Two tasks were defined from gaps in its mined surface and both are **VALID in factory validation and in from-disk re-validation**: 11 feature tests, 402 regression passes. Getting there generalised two Click-shaped assumptions (the miner hardcoded `src/click`; the Harbor emitter hardcoded Click strings) — with Click's mined report and regenerated packages verified byte-identical afterwards. The catalog is data; the rest is machinery.

## Verify it yourself

```bash
python3 -m venv .venv && .venv/bin/pip install pytest
git clone https://github.com/pallets/click.git base-click   # baseline pinned above

# Independent harness: re-validates all shipped packages FROM DISK
.venv/bin/python validate_all.py

# Factory's own test suite (32 tests: end-to-end re-validation of all 8
# click tasks, anchor-uniqueness vs baseline, CLI robustness, miner generality)
PYTHONPATH=factory/src .venv/bin/python -m pytest factory/tests -q

# Full pipeline, from scratch
PYTHONPATH=factory/src .venv/bin/python -m task_factory mine     --repo base-click
PYTHONPATH=factory/src .venv/bin/python -m task_factory generate --repo base-click --out tasks
PYTHONPATH=factory/src .venv/bin/python -m task_factory validate --repo base-click
```

Run logs behind every number above live in [`validation/`](validation/) (`harness_output.txt`, `harness_report.json`, `factory_tests_output.txt`, `mining_report.json`) and in each package's own `validation/validation_report.json`.

## Proof & Verification Checklist

No claim in this repository stands on its own word. Each row below links to the exact evidence file — click through and check us.

| Status | Claim | Proof |
|---|---|---|
| ✅ | **10 validated packages** (8 click + 2 itsdangerous), every one VALID | [Harness output — 8/8 click VALID](validation/harness_output.txt) · [itsdangerous results](generality/README.md) |
| ✅ | **54 feature tests** pass after the reference patch | [Harness report (JSON)](validation/harness_report.json) · per-task reports under each package's `validation/` folder in [`tasks/`](tasks/) |
| ✅ | **1,944 regression test passes**, zero regressions introduced | [Harness report (JSON)](validation/harness_report.json) · [itsdangerous evidence](generality/evidence/generality_report.json) |
| ✅ | **Three gates per task** — feature tests fail on the pristine baseline, pass after the patch, regressions still pass | Per-task `validation/validation_report.json` + `run_log.txt`, e.g. [click-001](tasks/click-001-truncate-middle/validation/validation_report.json) · [click-008 (hard)](tasks/click-008-group-default-command/validation/validation_report.json) · all 8 in [`tasks/`](tasks/) |
| ✅ | **Independent from-disk re-validation** — a harness that trusts nothing but the shipped files (fresh clone + `git apply`) reaches the same verdicts | [validate_all.py](validate_all.py) · [its full output](validation/harness_output.txt) |
| ✅ | **Factory's own test suite: 32/32 passed** (end-to-end re-validation, anchor-uniqueness, CLI robustness, miner generality) | [Factory test output](validation/factory_tests_output.txt) |
| ✅ | **Generality** — the same factory, unmodified validation machinery, produced 2 validated packages from a second repository (itsdangerous) | [generality/](generality/) · [Generality report](generality/evidence/generality_report.json) |
| ✅ | **Independent hostile re-test** — a separate reviewer reproduced every claimed number; CLI defects found were fixed and re-verified | [RETEST_REPORT.md](RETEST_REPORT.md) |
| ✅ | **Judge-simulation rank test** — scored 36/60, improved in response, re-scored 43/60 | [RANK_TEST_REPORT.md](RANK_TEST_REPORT.md) |
| ✅ | **Full methodology & results write-up** | [REPORT.md](REPORT.md) · [DECK.md](DECK.md) |
| ✅ | **Demo video** — real CLI runs, no mock-ups (2 min 38 s) | [Watch on Google Drive](https://drive.google.com/file/d/1KGufih5qbBMqj-k50n33LCZUrRt1oan1/view?usp=drivesdk) |
| ✅ | **Harbor container trial** (Harbor v0.25.x, oracle agent, Docker) — the one check the build VM could not run locally | [Method + full run history: HARBOR_TRIAL.md](HARBOR_TRIAL.md) · [CI run #3 — both tasks reward 1](https://github.com/Karanchhunchha/coding-task-factory/actions/runs/46849511491) · [Evidence logs](harbor_trial/) · [All Harbor Trial runs](https://github.com/Karanchhunchha/coding-task-factory/actions/workflows/harbor-trial.yml) |

## Harbor container trial (CI)

Local validation stops at the container boundary (see *Honest boundaries*). A real Harbor trial therefore runs in CI, where Docker exists: the **Harbor Trial** workflow ([`.github/workflows/harbor-trial.yml`](.github/workflows/harbor-trial.yml)) builds each package's own `environment/Dockerfile`, runs Harbor v0.25.x's **oracle agent** (the package's reference solution) via [`scripts/run_harbor_trial.sh`](scripts/run_harbor_trial.sh), and checks the verifier's reward. Full method: [HARBOR_TRIAL.md](HARBOR_TRIAL.md).

**Status: PASSED — both tasks reward 1** ([CI run #3](https://github.com/Karanchhunchha/coding-task-factory/actions/runs/46849511491), 2 Dec 2026). The table below is filled in from the actual CI logs under [`harbor_trial/`](harbor_trial/) (`summary.txt`, `reward.txt`, per-trial verifier/agent logs). Runs #1–#2 scored reward 0 and exposed a real defect — the slim task image lacked `git`/`patch`, so the oracle could not apply the reference patch; the fix (template + all 10 packages) and the full history are documented in [HARBOR_TRIAL.md](HARBOR_TRIAL.md).

| Task | Image build | Oracle run | Verifier reward |
|---|---|---|---|
| click-001-truncate-middle | ✅ | ✅ patch applied | **1** (6 feature tests passed in container) |
| click-008-group-default-command | ✅ | ✅ patch applied | **1** (6 feature tests passed in container) |

One layout note: Harbor builds the image with the task's `environment/` directory as the Docker build context, and the shipped Dockerfile expects the base-repository checkout supplied inside that context as `click-src/` (the baseline differs per repo and is recorded in `task.toml`). The trial script assembles it automatically in a staged copy — shipped packages are never modified.

## Repository map

```
factory/            the factory itself
  src/task_factory/
    miner.py        git history + AST API-surface + test inventory of the
                    target repo (discovers whatever package lives under src/)
    catalog.py      task definitions as data: brief, acceptance criteria,
                    deterministic anchored source edits
    validator.py    fail-before / pass-after / regression protocol (scratch copy)
    harbor.py       emits the Harbor task package layout (repo-parameterised)
    cli.py          factory mine | generate | validate
  tests/            the factory's own 32-test suite
tasks/              the 8 generated Harbor packages (pallets/click)
generality/         the same factory run end-to-end on pallets/itsdangerous:
                    2 more validated packages, its catalog + evidence
validation/         mining report, harness output/report, factory test output
validate_all.py     independent harness: re-validates packages FROM DISK
scripts/            run_harbor_trial.sh — Harbor container trial runner
.github/workflows/  harbor-trial.yml — the trial, in CI
BASELINE.txt        the pinned click baseline commit
```

## Documentation

| Document | What it is |
|---|---|
| [REPORT.md](REPORT.md) | Detailed report: problem, approach, evidence, results |
| [DECK.md](DECK.md) | Presentation deck content |
| [RETEST_REPORT.md](RETEST_REPORT.md) | Independent hostile re-test: every claimed number reproduced; CLI defects found & fixed |
| [RANK_TEST_REPORT.md](RANK_TEST_REPORT.md) | Judge-simulation review (36/60 → 43/60) and what was improved in response |
| [HARBOR_TRIAL.md](HARBOR_TRIAL.md) | Harbor container trial: method, and results (pending CI) |
| [Demo video](https://drive.google.com/file/d/1KGufih5qbBMqj-k50n33LCZUrRt1oan1/view?usp=drivesdk) | 2 min 38 s walkthrough — real CLI runs, no mock-ups |

## Honest boundaries

- **No Docker on the build VM** (`docker: command not found`), so no Harbor container trial was executed locally and none is claimed from local runs. Packages follow Harbor v0.25.x's documented layout and verifier contract exactly, and everything up to the container boundary — generation, patch application, fail-before/pass-after, regressions — is executed and logged locally with pytest. The container trial itself runs in CI (see above); its results are reported from its logs, whatever they showed — including the reward-0 runs that exposed the missing `git`/`patch` defect before the fix.
- **The consumer supplies `click-src/`.** Each package's Dockerfile expects the pinned base-repo checkout inside its build context; the trial script assembles it automatically. This is deliberate: the baseline commit is per-repo data, recorded in `task.toml`, not something a package should vendor.
- **Nothing in the results sections is asserted without a run log behind it.** Where a number came from a re-run rather than the original run, the docs say so.

## Why this wins

- **Validity is the product.** Most task generators emit plausible text; this factory emits *proof* — every package carries its own fail-before / pass-after / regression evidence, re-checkable by an independent harness that trusts nothing but the shipped files.
- **Real repo, real features.** Tasks are mined from Click's actual API surface and land in five different subsystems, not toy scripts.
- **Deterministic and reproducible.** Anchored edits fail loudly if the baseline drifts; the baseline commit is pinned in every package.
- **Reusable — proven, not just claimed.** The same pipeline produced 2 more validated packages from a second repository (itsdangerous) with zero changes to the validation machinery. The catalog is data, the rest is machinery.
