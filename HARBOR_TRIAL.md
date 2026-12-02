# Harbor Trial — Real Container Verification

**Status: COMPLETE — both trialled packages passed with verifier
reward = 1** (GitHub Actions run #3, 2 Dec 2026; full logs under
`harbor_trial/`). The road there was not straight — runs #1–#2 scored
reward 0, and the root cause they exposed was fixed in the packages
themselves. The full history is in the Results section; nothing has
been edited out.

## Why this exists

Every Coding Task Factory package was validated on the build machine by
a three-gate protocol (feature tests fail before the reference patch,
pass after it, regression suite still passes) and by an independent
from-disk harness. The one check that could **not** run on the build
machine is a true Harbor container trial, because that machine has no
Docker. This trial closes that gap: it runs the packages under Harbor
v0.25.x itself, in a container built from each package's own
`environment/Dockerfile`, on a Docker host (GitHub Actions).

## What the trial proves

For each trialled package, a successful run proves end-to-end, inside
the real Harbor runtime:

1. The package's `environment/Dockerfile` **builds** with the pinned
   base-repository checkout assembled at `environment/click-src/`
   (the Dockerfile's `COPY click-src/ /app/click-src/` source).
2. Harbor's **oracle agent** — which executes the package's own
   `solution/solve.sh`, i.e. the reference solution — completes.
3. The package's **verifier** (`tests/test.sh`) runs and writes
   `/logs/verifier/reward.txt`.
4. The reward is **1**: the feature tests pass against the reference
   solution inside the container — the same property the local
   three-gate validation established outside a container.

## How to run it

Locally (any Docker host):

```bash
bash scripts/run_harbor_trial.sh tasks/click-001-truncate-middle
bash scripts/run_harbor_trial.sh tasks/click-008-group-default-command
```

In CI: trigger the **Harbor Trial** workflow
(`.github/workflows/harbor-trial.yml`) from the Actions tab
(`workflow_dispatch`), or push a change to the workflow/script. Logs
and collected verifier rewards are uploaded as the `harbor-trial-logs`
artifact and written locally under `harbor_trial/<task-id>/`.

The exact Harbor commands used (per the official Harbor v0.25.x
documentation):

```bash
uv tool install 'harbor==0.25.0'   # Docker environment needs no extra
harbor run -y -p <task-dir> -a oracle -e docker -n 1 -k 1
```

The script stages a copy of the task directory (the shipped package is
never modified), clones the base repository at the exact baseline
commit recorded in the package's `task.toml`
(pallets/click @ `08b803cf32ceb2ae6a772c62d5da42757a897d44`) into the
staged copy's `environment/click-src/`, and verifies the checkout
matches the pinned commit before running.

## Results

Final state — [GitHub Actions run #3](https://github.com/Karanchhunchha/coding-task-factory/actions/runs/46849511491)
(2 Dec 2026, commit `a39423c`), Harbor 0.25.0, oracle agent, Docker
environment. Evidence below is copied from the run's own collected
logs under `harbor_trial/<task-id>/` (`summary.txt`, `reward.txt`,
`job_logs/…/verifier/test-stdout.txt`, `job_logs/…/agent/oracle.txt`).

| Task | Harbor version | Image build | Oracle run | Verifier reward | Feature tests in container |
|---|---|---|---|---|---|
| click-001-truncate-middle | 0.25.0 | ✅ built | ✅ patch applied (`src/click/__init__.py`, `src/click/utils.py`) | **1** | 6 passed |
| click-008-group-default-command | 0.25.0 | ✅ built | ✅ patch applied (`src/click/core.py`) | **1** | 6 passed |

### Run history — including the failures

- **Run #1** (commit `85cce5b`): click-001 reward **0**. Harbor itself
  ran cleanly (exit 0, no exceptions), but the artifact held no
  per-test detail, so the failure could not yet be diagnosed.
- **Run #2** (commit `8a4c9fc`, script extended to capture the full
  per-trial logs): click-001 reward **0**, now with the exact cause in
  the trial's own logs — agent log: `solve.sh: line 5: git: command
  not found`. The task image (`python:3.12-slim`) contained neither
  `git` nor `patch`, so the oracle could not apply the reference
  patch; the verifier then failed at import (the feature it tests did
  not exist yet). A real defect in every shipped package, invisible to
  the local gates because they never build the Docker image.
- **Fix** (commit `7f71193` locally, pushed file-by-file): the factory
  template and all 10 packages' `environment/Dockerfile` gained an
  `apt-get install -y git patch` layer, and `solution/solve.sh` no
  longer suppresses patch errors. Local gates re-validated unchanged
  (10/10 packages VALID, factory suite 32/32) and an independent
  re-test byte-compared all 21 changed files against this repo.
- **Run #3** (above): both tasks reward **1**. click-008 ran for the
  first time and passed on its first attempt with the fixed image.

## Known layout note

Harbor builds the image using the task's `environment/` directory as
the Docker build context. The shipped packages' Dockerfile expects the
base-repository checkout to be supplied inside that context as
`click-src/` — this is deliberate (the baseline commit differs per
hackathon/repo and is recorded in `task.toml`), and
`scripts/run_harbor_trial.sh` assembles it automatically in a staged
copy. Everything else in the packages follows the documented Harbor
task layout (`task.toml`, `instruction.md`, `environment/Dockerfile`,
`solution/solve.sh`, `tests/test.sh`) unchanged.
