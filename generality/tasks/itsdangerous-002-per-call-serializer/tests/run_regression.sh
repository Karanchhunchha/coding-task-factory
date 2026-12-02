#!/bin/bash
set -e
cd /app/itsdangerous-src 2>/dev/null || cd itsdangerous-src
python -m pytest -q $(cat "$(dirname "$0")/regression_files.txt")
