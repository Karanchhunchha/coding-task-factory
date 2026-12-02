# Generality proof — the factory on a second repository

The Challenge 01 submission (in `../`) runs the Coding Task Factory on
the supplied repository, pallets/click. This directory proves the
factory is not Click-shaped: the **same machinery** — miner, task
definitions as data, patch generation via `git diff`, three-gate
validation, Harbor emission, and an independent from-disk
re-validation — was run end-to-end against a second, unrelated
repository:

- **pallets/itsdangerous** — https://github.com/pallets/itsdangerous
- Baseline commit `672971d66a2ef9f85151e53283113f33d642dabd` (see `BASELINE.txt`, clone in `base-itsdangerous/`)
- Mined with the factory miner: **22 public symbols, 5 test files** (`mining_report.json`)

## What it took (honest log)

Two pieces of the factory turned out to be Click-shaped and were
generalised — with the Click outputs verified unchanged afterwards:

1. `miner.py` hardcoded `src/click`. It now discovers every Python
   module under `src/`; re-mining Click afterwards produces a
   byte-identical mining report (all fields match the shipped
   `../validation/mining_report.json`), and a new factory test
   (`test_miner_discovers_any_src_package`) locks the behaviour in.
2. `harbor.py` hardcoded Click's name/URL/Dockerfile paths. The
   emitter is now repo-parameterised (`repo_label`, `repo_url`,
   `repo_tag`, `src_dir`); with the defaults it reproduces the
   shipped Click packages byte-for-byte (verified by regenerating
   click-001 and diffing all 12 content files).

The itsdangerous test suite needs its own declared test dependency
`freezegun`, installed into the project venv for this run
(`pip install freezegun`); the Click suite needs only pytest.

## Results (actual run of `run_generality.py`, evidence in `evidence/generality_report.json`)

| Task | Feature tests | Regression tests | Factory validation | From-disk re-validation |
|---|---|---|---|---|
| itsdangerous-001-loads-with-age (`TimedSerializer.loads_with_age`) | 5 | 231 | VALID | VALID |
| itsdangerous-002-per-call-serializer (`Serializer` per-call codec override) | 6 | 171 | VALID | VALID |

Both tasks were defined from real gaps in the mined surface:
`TimedSerializer` exposed a token's signing timestamp only as a
datetime (no age), and `Serializer.load_payload` already accepted a
serializer override that `loads`/`dumps` never exposed. The second
task's design went through two iterations during validation — the
per-call override is specified as *"exactly as if the codec had been
passed to the constructor, for that one call"*, which is the library's
own semantics for text/binary token form, and `load()` forwards the
override only when one is given so `TimedSerializer.loads` (whose
signature predates it) is never broken.

## Run it

```bash
.venv/bin/pip install freezegun   # itsdangerous's own test dependency
.venv/bin/python generality/run_generality.py
```

Packages are emitted to `generality/tasks/` in the same Harbor layout
as the Click submission packages.
