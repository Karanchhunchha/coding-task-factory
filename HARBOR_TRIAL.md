# Harbor Trial — Real Container Verification

**Status: PENDING CI RUN — do not quote any result from this file until
the logs exist under `harbor_trial/`.**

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

> **PENDING CI RUN — do not quote until logs exist.**
> No Harbor trial has completed yet. There are no results to report.
> When the CI run finishes, this section will be filled in from the
> actual logs under `harbor_trial/` (harbor_run.log, summary.txt,
> reward.txt) — and only from those logs.

| Task | Harbor version | Image build | Oracle run | Verifier reward | Log |
|---|---|---|---|---|---|
| click-001-truncate-middle | _pending_ | _pending_ | _pending_ | _pending_ | _pending_ |
| click-008-group-default-command | _pending_ | _pending_ | _pending_ | _pending_ | _pending_ |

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
