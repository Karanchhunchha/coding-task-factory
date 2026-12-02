#!/usr/bin/env bash
# run_harbor_trial.sh — run ONE Coding Task Factory package as a real
# Harbor v0.25.x trial, using the task's own reference solution
# (solution/solve.sh) as the agent (Harbor's built-in "oracle" agent).
#
# This proves, inside a real container built from the package's own
# environment/Dockerfile:
#   1. the image builds,
#   2. the oracle applies the reference patch,
#   3. the verifier (tests/test.sh) runs and writes
#      /logs/verifier/reward.txt,
#   4. the reward is 1 (feature tests pass after the reference solution).
#
# Usage:
#   scripts/run_harbor_trial.sh tasks/click-001-truncate-middle
#   scripts/run_harbor_trial.sh tasks/click-008-group-default-command
#
# Output (logs + collected verifier reward) is written to:
#   harbor_trial/<task-id>/
#
# The shipped task directory is NEVER modified: the trial runs against a
# staged copy whose environment/click-src/ is assembled from the pinned
# baseline commit recorded in the package's task.toml.
#
# Requires: docker, git, and (for the install step) uv or pip.
# Works on a local Docker host and in GitHub Actions (ubuntu-latest).

set -euo pipefail

log() { printf '[harbor-trial] %s\n' "$*"; }
die() { printf '[harbor-trial] ERROR: %s\n' "$*" >&2; exit 1; }

# ---------------------------------------------------------------- args ---
TASK_DIR_ARG="${1:-}"
[ -n "$TASK_DIR_ARG" ] || die "usage: $0 <task-dir> (e.g. tasks/click-001-truncate-middle)"

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REPO_ROOT="$(cd "$SCRIPT_DIR/.." && pwd)"
TASK_DIR="$REPO_ROOT/$TASK_DIR_ARG"
[ -d "$TASK_DIR" ] || die "task dir not found: $TASK_DIR"
[ -f "$TASK_DIR/task.toml" ] || die "no task.toml in $TASK_DIR"
[ -f "$TASK_DIR/environment/Dockerfile" ] || die "no environment/Dockerfile in $TASK_DIR"

TASK_ID="$(basename "$TASK_DIR")"
OUT_DIR="$REPO_ROOT/harbor_trial/$TASK_ID"
mkdir -p "$OUT_DIR"

# ------------------------------------------------- pinned baseline -------
# Read the compulsory repo + baseline commit from the package itself.
BASE_REPO="$(grep -E '^[[:space:]]*base_repo[[:space:]]*=' "$TASK_DIR/task.toml" | head -1 | sed -E 's/.*"([^"]+)".*/\1/')"
BASE_COMMIT="$(grep -E '^[[:space:]]*base_commit[[:space:]]*=' "$TASK_DIR/task.toml" | head -1 | sed -E 's/.*"([^"]+)".*/\1/')"
[ -n "$BASE_REPO" ] || BASE_REPO="https://github.com/pallets/click"
[ -n "$BASE_COMMIT" ] || BASE_COMMIT="08b803cf32ceb2ae6a772c62d5da42757a897d44"
log "task:        $TASK_ID"
log "base repo:   $BASE_REPO"
log "base commit: $BASE_COMMIT"

# ------------------------------------------------------------- docker ----
command -v docker >/dev/null 2>&1 || die "docker not found on PATH — a Docker host is required"
docker info >/dev/null 2>&1 || die "docker daemon not reachable (docker info failed)"
log "docker:      $(docker --version)"

# ------------------------------------------------------------- harbor ----
# Documented install (docs.harborframework.com / hub examples):
#   uv tool install 'harbor[<extra>]==0.25.0'   (Docker needs no extra)
#   pip install harbor                          (alternative)
export PATH="$HOME/.local/bin:$PATH"
if ! command -v harbor >/dev/null 2>&1; then
  log "harbor not found — installing v0.25.x"
  if command -v uv >/dev/null 2>&1; then
    uv tool install 'harbor==0.25.0' || uv tool install 'harbor>=0.25,<0.26'
  else
    python3 -m pip install --user 'harbor==0.25.0' || python3 -m pip install --user 'harbor>=0.25,<0.26'
  fi
fi
command -v harbor >/dev/null 2>&1 || die "harbor install failed"
HARBOR_VERSION="$(harbor --version 2>/dev/null || echo 'unknown')"
log "harbor:      $HARBOR_VERSION"

# ------------------------------------------------------------- staging ---
# Harbor builds the image with the task's environment/ directory as the
# Docker build context. Our Dockerfile does:
#   COPY click-src/ /app/click-src/
# so the baseline checkout must exist at environment/click-src/ *inside
# the build context*. We assemble it in a staged copy; the shipped
# package stays byte-identical.
STAGE_ROOT="$(mktemp -d)"
trap 'rm -rf "$STAGE_ROOT"' EXIT
STAGE_TASK="$STAGE_ROOT/$TASK_ID"
cp -r "$TASK_DIR" "$STAGE_TASK"
rm -rf "$STAGE_TASK/environment/click-src"
mkdir -p "$STAGE_TASK/environment/click-src"

log "cloning baseline into environment/click-src (staged copy)"
# Shallow fetch of the exact pinned commit; fall back to a full clone.
if ! ( cd "$STAGE_TASK/environment/click-src" \
       && git init -q \
       && git remote add origin "$BASE_REPO" \
       && git fetch -q --depth 1 origin "$BASE_COMMIT" \
       && git checkout -q FETCH_HEAD ); then
  log "shallow fetch failed — falling back to full clone"
  rm -rf "$STAGE_TASK/environment/click-src"
  git clone -q "$BASE_REPO" "$STAGE_TASK/environment/click-src"
  ( cd "$STAGE_TASK/environment/click-src" && git checkout -q "$BASE_COMMIT" )
fi
STAGED_HEAD="$(cd "$STAGE_TASK/environment/click-src" && git rev-parse HEAD)"
[ "$STAGED_HEAD" = "$BASE_COMMIT" ] || die "staged checkout is at $STAGED_HEAD, expected $BASE_COMMIT"
log "staged checkout verified at $STAGED_HEAD"
# The checkout's own .git is not needed inside the image.
rm -rf "$STAGE_TASK/environment/click-src/.git"

# ---------------------------------------------------------------- run ----
# Documented oracle trial for a local task directory:
#   harbor run -y -p <task-dir> -a oracle        (-e docker is default)
# The oracle agent executes the task's solution/solve.sh (the reference
# solution); the verifier then writes /logs/verifier/reward.txt.
RUN_WORKDIR="$STAGE_ROOT/run"
mkdir -p "$RUN_WORKDIR"
RUN_LOG="$OUT_DIR/harbor_run.log"
log "running: harbor run -y -p $STAGE_TASK -a oracle -e docker -n 1 -k 1"
set +e
( cd "$RUN_WORKDIR" && harbor run -y -p "$STAGE_TASK" -a oracle -e docker -n 1 -k 1 ) 2>&1 | tee "$RUN_LOG"
HARBOR_RC="${PIPESTATUS[0]}"
set -e
log "harbor exit code: $HARBOR_RC"

# ------------------------------------------------------------ collect ----
# Harbor writes job/trial outputs under the working directory (jobs/ by
# default). Collect the verifier reward and any result files as evidence.
# ALSO collect the full per-trial log tree (agent + verifier logs, test
# output) — run #1 scored reward 0 with no per-test detail in the summary
# outputs, so the trial directory itself is the diagnostic evidence.
if [ -d "$RUN_WORKDIR/jobs" ]; then
  mkdir -p "$OUT_DIR/job_logs"
  ( cd "$RUN_WORKDIR/jobs" && find . -type f \( -name '*.log' -o -name '*.txt' -o -name '*.json' -o -name '*.out' \) -size -2M -print0 \
    | tar --null -T - -cf - ) | ( cd "$OUT_DIR/job_logs" && tar -xf - ) 2>/dev/null || true
  log "collected per-trial logs under $OUT_DIR/job_logs"
  # Surface the most useful diagnostics directly in the step log.
  for f in $(find "$OUT_DIR/job_logs" -type f \( -iname '*verifier*' -o -iname '*test*' -o -iname '*agent*' -o -iname '*oracle*' \) 2>/dev/null | head -8); do
    echo "----- $f (tail) -----"
    tail -n 40 "$f" || true
  done
fi
find "$RUN_WORKDIR" -name 'reward.txt' -exec cp -v {} "$OUT_DIR/" \; 2>/dev/null || true
find "$RUN_WORKDIR" -name 'reward.txt' -path '*verifier*' -exec cat {} \; > "$OUT_DIR/reward_values.txt" 2>/dev/null || true
for extra in result.json results.json config.json; do
  find "$RUN_WORKDIR" -name "$extra" -exec cp -v {} "$OUT_DIR/" \; 2>/dev/null || true
done

REWARD="$(cat "$OUT_DIR/reward_values.txt" 2>/dev/null | head -1 || true)"
{
  echo "task:            $TASK_ID"
  echo "harbor:          $HARBOR_VERSION"
  echo "base_repo:       $BASE_REPO"
  echo "base_commit:     $BASE_COMMIT"
  echo "harbor_exit:     $HARBOR_RC"
  echo "reward:          ${REWARD:-<none found>}"
  echo "run_utc:         $(date -u +%Y-%m-%dT%H:%M:%SZ)"
} | tee "$OUT_DIR/summary.txt"

if [ "$HARBOR_RC" -ne 0 ]; then
  die "harbor run failed with exit code $HARBOR_RC — see $RUN_LOG"
fi
if [ "$REWARD" != "1" ]; then
  die "trial completed but verifier reward is '${REWARD:-none}', expected 1 — see $RUN_LOG"
fi
log "SUCCESS: $TASK_ID oracle trial passed — verifier reward = 1 (evidence in $OUT_DIR)"
