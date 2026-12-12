#!/usr/bin/env bash
set -euo pipefail

cd "$(dirname "$0")"

echo "=== EVPN-VXLAN FABRIC QUALITY GATE ==="

python -m coverage erase

python -m coverage run --branch \
    --source=automation.validate_fabric \
    -m unittest discover -s tests -v

python -m coverage report -m --fail-under=100

python -m coverage html

python -m coverage json

echo "=== QUALITY GATE: PASS ==="
