#!/usr/bin/env bash
set -euo pipefail

LEAF="clab-evpn-fabric-leaf1"

check_tenants() {
    for tenant in 10 20; do
        echo "=== VNI $((10000+tenant)) ==="

        docker exec "evpn-host-${tenant}-1" \
            ping -I eth1 -c 5 -W 2 \
            "192.168.$tenant.13"
    done
}

echo "=== HEALTHY FORWARDING PATHS ==="
docker exec "$LEAF" ip route show 10.255.2.13/32

echo "=== BASELINE CONNECTIVITY ==="
check_tenants

trap 'docker exec "$LEAF" ip link set eth1 up' EXIT

echo "=== DISABLING SPINE1 UPLINK ==="
docker exec "$LEAF" ip link set eth1 down

sleep 10

echo "=== SURVIVING FORWARDING PATH ==="
docker exec "$LEAF" ip route show 10.255.2.13/32

echo "=== EVPN SESSION STATUS ==="
docker exec "$LEAF" \
    vtysh -c "show bgp l2vpn evpn summary"

echo "=== DEGRADED OVERLAY CONNECTIVITY ==="
check_tenants

echo "=== RESTORING SPINE1 UPLINK ==="
docker exec "$LEAF" ip link set eth1 up

sleep 20

echo "=== RECOVERED FORWARDING PATHS ==="
docker exec "$LEAF" ip route show 10.255.2.13/32

echo "=== RECOVERED OVERLAY CONNECTIVITY ==="
check_tenants

trap - EXIT

echo "=== OVERLAY FAILOVER TEST COMPLETE ==="
