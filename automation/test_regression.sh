#!/usr/bin/env bash
set -euo pipefail

SPINE="clab-evpn-fabric-spine1"

restore() {
    for port in eth1 eth2 eth3; do
        docker exec "$SPINE" ip link set "$port" up
    done
}

trap restore EXIT

echo "=== ISOLATING SPINE1 ==="

for port in eth1 eth2 eth3; do
    docker exec "$SPINE" ip link set "$port" down
done

sleep 15

echo "=== DEGRADED FABRIC VALIDATION ==="

rc=0

python3 -u automation/validate_fabric.py \
    > evidence/degraded-validation.txt 2>&1 || rc=$?

cat evidence/degraded-validation.txt

echo "Validator exit code: $rc"

if [ "$rc" -eq 1 ] &&
   grep -qx 'Passed: 24' evidence/degraded-validation.txt &&
   grep -qx 'Failed: 12' evidence/degraded-validation.txt &&
   [ "$(grep -c '^\[FAIL\].*EVPN peer' evidence/degraded-validation.txt)" -eq 6 ] &&
   [ "$(grep -c '^\[FAIL\].*ECMP' evidence/degraded-validation.txt)" -eq 6 ]; then

    echo "[PASS] Expected redundancy failures detected"
else
    echo "[FAIL] Unexpected regression results"
    exit 1
fi

echo "=== RESTORING SPINE1 ==="

restore

sleep 20

echo "=== RECOVERY VALIDATION ==="

python3 -u automation/validate_fabric.py \
    2>&1 | tee evidence/recovered-validation.txt

trap - EXIT

echo "=== REGRESSION AND RECOVERY: PASS ==="
