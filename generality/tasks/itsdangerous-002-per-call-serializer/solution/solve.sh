#!/bin/bash
# Oracle solution: apply the reference patch to the itsdangerous checkout.
set -e
cd /app/itsdangerous-src 2>/dev/null || cd itsdangerous-src 2>/dev/null || { echo "itsdangerous checkout not found"; exit 1; }
patch -p1 < "$(dirname "$0")/reference.patch" 2>/dev/null || git apply "$(dirname "$0")/reference.patch"
