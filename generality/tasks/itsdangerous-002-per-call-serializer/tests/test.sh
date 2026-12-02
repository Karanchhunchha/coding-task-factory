#!/bin/bash
# Harbor verifier: 1 = feature tests pass, 0 = they do not.
set -u
mkdir -p /logs/verifier 2>/dev/null || mkdir -p logs/verifier
OUT=/logs/verifier/reward.txt; [ -d /logs/verifier ] || OUT=logs/verifier/reward.txt
cd "$(dirname "$0")/.." || exit 1
if python -m pytest -q tests/test_feature.py; then echo 1 > "$OUT"; else echo 0 > "$OUT"; fi
cat "$OUT"
