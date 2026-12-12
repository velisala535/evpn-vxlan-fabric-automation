#!/usr/bin/env bash
set -euo pipefail

passed=0
failed=0

for tenant in 10 20; do
    other=$((30-tenant))

    for src in 1 2 3; do
        host="evpn-host-${tenant}-${src}"
        alias="192.168.$other.250/24"
        host_pid=$(docker inspect -f '{{.State.Pid}}' "$host")

        nsenter -t "$host_pid" -n ip addr add "$alias" dev eth1

        trap 'nsenter -t "$host_pid" -n ip addr del "$alias" dev eth1' EXIT

        for dst in 1 2 3; do
            target="192.168.$other.$((10+dst))"

            if output=$(docker exec "$host" \
                ping -I "192.168.$other.250" \
                -c 2 -W 1 "$target" 2>&1); then

                echo "[FAIL] $host -> $target reachable"
                failed=$((failed+1))

            elif echo "$output" | grep -q '100% packet loss'; then

                echo "[PASS] $host -> $target isolated"
                passed=$((passed+1))

            else
                echo "[ERROR] $host -> $target inconclusive"
                echo "$output"
                failed=$((failed+1))
            fi
        done

        nsenter -t "$host_pid" -n ip addr del "$alias" dev eth1
        trap - EXIT
    done
done

echo "=== TENANT ISOLATION SUMMARY ==="
echo "Total checks: $((passed+failed))"
echo "Passed: $passed"
echo "Failed: $failed"

if [ "$failed" -eq 0 ]; then
    echo "Overall: PASS"
else
    echo "Overall: FAIL"
    exit 1
fi
