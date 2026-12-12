#!/usr/bin/env bash
set -euo pipefail

LEAF="clab-evpn-fabric-leaf1"

trap 'docker exec "$LEAF" ip link set eth1 up' EXIT

echo "=== BASELINE FORWARDING ==="
docker exec "$LEAF" ip route show 10.255.2.13/32

echo "=== STARTING CONTINUOUS TENANT TRAFFIC ==="

docker exec evpn-host-10-1 \
    ping -I eth1 -i 0.2 -c 200 -W 2 192.168.10.13 \
    > evidence/continuous-tenant-a.txt 2>&1 &
PID_A=$!

docker exec evpn-host-20-1 \
    ping -I eth1 -i 0.2 -c 200 -W 2 192.168.20.13 \
    > evidence/continuous-tenant-b.txt 2>&1 &
PID_B=$!

sleep 5

echo "=== LINK FAILURE ==="
docker exec "$LEAF" ip link set eth1 down

sleep 10

echo "=== DEGRADED FORWARDING ==="
docker exec "$LEAF" ip route show 10.255.2.13/32

echo "=== LINK RESTORATION ==="
docker exec "$LEAF" ip link set eth1 up

wait "$PID_A" || echo "Tenant A ping returned nonzero"
wait "$PID_B" || echo "Tenant B ping returned nonzero"

echo "=== TENANT A RESULTS ==="
tail -4 evidence/continuous-tenant-a.txt

echo "=== TENANT B RESULTS ==="
tail -4 evidence/continuous-tenant-b.txt

echo "=== FINAL FORWARDING PATHS ==="
docker exec "$LEAF" ip route show 10.255.2.13/32

trap - EXIT

echo "=== BENCHMARK COMPLETE ==="
