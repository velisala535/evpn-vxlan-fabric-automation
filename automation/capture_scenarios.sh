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

echo "=== CAPTURING DEGRADED TELEMETRY ==="

rc=0

python3 -m automation.capture_telemetry degraded \
    > evidence/degraded-telemetry.txt 2>&1 || rc=$?

cat evidence/degraded-telemetry.txt

if [ "$rc" -ne 1 ] ||
   ! grep -qx 'Passed: 24' evidence/degraded-telemetry.txt ||
   ! grep -qx 'Failed: 12' evidence/degraded-telemetry.txt ||
   ! grep -qx 'Captured commands: 29' evidence/degraded-telemetry.txt; then
    echo "[FAIL] Unexpected degraded results"
    exit 1
fi

echo "[PASS] Expected degradation captured"

echo "=== RESTORING SPINE1 ==="

restore

sleep 20

echo "=== CAPTURING RECOVERED TELEMETRY ==="

python3 -m automation.capture_telemetry recovered \
    2>&1 | tee evidence/recovered-telemetry.txt

grep -qx 'Passed: 36' evidence/recovered-telemetry.txt
grep -qx 'Captured commands: 29' evidence/recovered-telemetry.txt

trap - EXIT

echo "=== SCENARIO CAPTURE: PASS ==="
