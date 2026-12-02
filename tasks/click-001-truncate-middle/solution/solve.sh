#!/bin/bash
# Oracle solution: apply the reference patch to the click checkout.
set -e
cd /app/click-src 2>/dev/null || cd click-src 2>/dev/null || { echo "click checkout not found"; exit 1; }
patch -p1 < "$(dirname "$0")/reference.patch" 2>/dev/null || git apply "$(dirname "$0")/reference.patch"
