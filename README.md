# Coding Task Factory — Innodata AI Hackathon, Challenge 01

**A reusable, automated factory that turns a real repository into validated,
Harbor-format coding tasks** — each with a spec, a reference implementation,
feature tests that fail before and pass after, regression tests, and a
machine-checked validation report. Built for Karan Chhunchha under the
Coding Project Hunter mandate. Nothing in the results section is asserted
without a run log behind it.

## Problem

Benchmarks and training pipelines for coding agents starve for *realistic,
verifiable* feature-development tasks. Hand-writing them is slow, and
unverified tasks are worse than none: a task whose tests pass on the
unmodified repo, or whose "solution" doesn't actually work, silently
poisons evaluation. The factory's job is to generate tasks **and prove
each one valid** before it ships.

## Base repository

- **pallets/click** — https://github.com/pallets/click
- **Baseline commit: `08b803cf32ceb2ae6a772c62d5da42757a897d44`**
  ("Python 3.11 cleanups (#3921)") — see `BASELINE.txt`, cloned at `base-click/`.

## Architecture

```
factory/src/task_factory/
  miner.py      git history + AST API-surface + test inventory of the target
                repo (discovers whatever package lives under src/)
  catalog.py    task definitions as data: brief, acceptance criteria, and
                deterministic source edits (anchor -> replacement, anchor must
                occur exactly once in the baseline or generation fails loudly)
  validator.py  fail-before / pass-after / regression protocol in a scratch copy
  harbor.py     emits the Harbor task package layout (repo-parameterised)
  cli.py        factory mine | generate | validate
validate_all.py independent harness: re-validates packages FROM DISK
                (fresh clone + git apply of the shipped reference.patch)
tasks/          the 8 generated Harbor packages (pallets/click)
generality/     the same factory run end-to-end on a second repo
                (pallets/itsdangerous): 2 more validated packages
validation/     mining report, harness output/report, factory test output
```

### How generation works

1. **Mine** — `factory mine --repo base-click` extracts the baseline commit,
   recent history, every public class/function per module (AST), and the
   test inventory (output: `validation/mining_report.json`).
2. **Define** — candidate features are gaps in that mined surface (e.g.
   `types.py` has `Choice`/`Tuple` but no delimited-list type). Each task in
   the catalog carries a precise brief, acceptance criteria, and its
   reference implementation expressed as anchored source edits.
3. **Generate the patch, don't write it** — the factory applies the edits
   to a scratch git clone and captures `git diff` as
   `solution/reference.patch`. A patch that doesn't apply cannot be emitted.
4. **Emit Harbor layout** — per the Harbor task docs
   (docs.harborframework.com/tasks/overview): `instruction.md`, `task.toml`,
   `environment/Dockerfile`, `solution/solve.sh` (oracle),
   `tests/test.sh` (verifier writing the numeric reward to
   `/logs/verifier/reward.txt`), plus this project's `REQUIREMENTS.md`,
   regression manifest and `validation/` evidence.

### How validity is proven

Every package passes a three-gate protocol, twice (once at generation,
once by the independent harness working only from the shipped files):

| Gate | Requirement |
|---|---|
| Fail-before | feature tests run on the pristine baseline → **must fail** |
| Pass-after | reference patch applied → feature tests **must pass** |
| Regression | existing repo tests named in the package → **must pass** |

## Real validation numbers (actual runs in this workspace)

Independent harness (`python validate_all.py`, full output in
`validation/harness_output.txt`):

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

Per package (from each package's `validation/validation_report.json`):

| Task | Feature tests (pass-after) | Regression tests passed |
|---|---|---|
| click-001 truncate_middle (`click.utils`) | 6 | 7 |
| click-002 SeparatedList type (`click.types`) | 5 | 743 |
| click-003 Result line views (`click.testing`) | 4 | 65 (+1 skipped) |
| click-004 HelpFormatter.write_table (`click.formatting`) | 4 | 47 |
| click-005 Group command aliases (`click.core`) | 5 | 228 (+1 xfailed) |
| click-006 EnumType (`click.types`) | 6 | 69 |
| click-007 Spinner (`click.termui`) | 7 | 264 (+23 skipped) |
| click-008 Group default command (`click.core`) | 6 | 119 (+1 xfailed) |
| **Total** | **43** | **1,542** |

Factory's own test suite: **32 passed** (`validation/factory_tests_output.txt`)
— including an end-to-end re-validation of all 8 tasks, an
anchor-uniqueness check against the baseline, CLI-robustness regression
tests, and a miner-generality test. (The original five packages' numbers
— 24 feature / 1,090 regression — were independently re-verified before
the catalog grew; see `RETEST_REPORT.md`. They are unchanged.)

## The 8 generated tasks

1. **truncate_middle** — middle-truncate long paths/labels to an exact width.
2. **SeparatedList** — a new `ParamType` turning `a, b,,c` into `['a','b','c']`, usable as an option type.
3. **Result.stdout_lines / stderr_lines / output_lines** — line views on `click.testing.Result`.
4. **HelpFormatter.write_table** — aligned plain-text tables in help output.
5. **Group aliases** — `Group(aliases={'ls': 'list'})` resolves aliases without polluting help/listing.
6. **EnumType** — a `ParamType` converting Python `Enum` member names to members (case-insensitive by default), with info-dict, metavar and shell completion.
7. **Spinner** — a `click.termui` context-manager spinner with deterministic, thread-free step methods for testing.
8. **Group default command** *(hard)* — `Group(default_command='run')` routes no-arg and unknown-first-token invocations to a default subcommand, while `--help`, unknown options and known commands behave exactly as before.

Each lives in `tasks/<task-id>/` with spec, reference patch, feature tests,
regression manifest, and validation evidence.

## Generality: the same factory on a second repository

The pipeline was run end-to-end against **pallets/itsdangerous**
@ `672971d66a2ef9f85151e53283113f33d642dabd` — see `generality/`.
Two tasks were defined from gaps in its mined surface
(`TimedSerializer.loads_with_age`; a per-call serializer override for
`Serializer.dumps/loads`) and both are **VALID in factory validation
and in from-disk re-validation**: 11 feature tests, 402 regression
tests. Getting there generalised two Click-shaped assumptions (the
miner hardcoded `src/click`; the Harbor emitter hardcoded Click
strings) — with Click's mined report and regenerated packages verified
byte-identical afterwards. Combined across both repositories:
**10 validated packages, 54 feature tests, 1,944 regression passes.**

## How to run

```bash
python3 -m venv .venv && .venv/bin/pip install pytest
git clone https://github.com/pallets/click.git base-click   # baseline above

PYTHONPATH=factory/src .venv/bin/python -m task_factory mine     --repo base-click
PYTHONPATH=factory/src .venv/bin/python -m task_factory generate --repo base-click --out tasks
PYTHONPATH=factory/src .venv/bin/python -m task_factory validate --repo base-click
.venv/bin/python validate_all.py                       # independent harness
PYTHONPATH=factory/src .venv/bin/python -m pytest factory/tests -q
```

## Honest boundary

Docker is **not available in this build VM** (`docker: command not found`),
so no Harbor trial / container run was executed and none is claimed.
Packages follow Harbor v0.25.x's documented layout and verifier contract
exactly, and everything up to the container boundary — generation,
patch application, fail-before/pass-after, regressions — is executed and
logged locally with pytest. Running `harbor run` on a Docker host is the
one remaining external step.

## Why this wins

- **Validity is the product.** Most task generators emit plausible text;
  this factory emits *proof* — every package carries its own fail-before /
  pass-after / regression evidence, re-checkable by an independent harness
  that trusts nothing but the shipped files.
- **Real repo, real features.** Tasks are mined from Click's actual API
  surface and land in five different subsystems, not toy scripts.
- **Deterministic and reproducible.** Anchored edits fail loudly if the
  baseline drifts; the baseline commit is pinned in every package.
- **Reusable — proven, not just claimed.** The same pipeline produced
  2 more validated packages from a second repository (itsdangerous)
  with zero changes to the validation machinery; see `generality/`.
  The catalog is data, the rest is machinery.
