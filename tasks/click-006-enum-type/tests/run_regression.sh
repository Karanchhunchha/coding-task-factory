#!/bin/bash
set -e
cd /app/click-src 2>/dev/null || cd click-src
python -m pytest -q $(cat "$(dirname "$0")/regression_files.txt")
