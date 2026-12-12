#!/usr/bin/env bash
set -euo pipefail

for n in 1 2 3; do
    leaf="clab-evpn-fabric-leaf$n"

    leaf_pid=$(docker inspect \
        -f '{{.State.Pid}}' "$leaf")

    for tenant in 10 20; do
        host="evpn-host-${tenant}-${n}"
        port="access${tenant}"
        a="ev${tenant}${n}a"
        b="ev${tenant}${n}b"

        docker run -d \
            --name "$host" \
            --network none \
            alpine:3.22 sleep infinity

        host_pid=$(docker inspect \
            -f '{{.State.Pid}}' "$host")

        ip link add "$a" type veth peer name "$b"

        ip link set "$a" netns "$leaf_pid"
        ip link set "$b" netns "$host_pid"

        nsenter -t "$leaf_pid" -n \
            ip link set "$a" name "$port"

        nsenter -t "$leaf_pid" -n \
            ip link set "$port" master "br$tenant"

        nsenter -t "$leaf_pid" -n \
            ip link set "$port" mtu 1450 up

        nsenter -t "$host_pid" -n \
            ip link set "$b" name eth1

        nsenter -t "$host_pid" -n \
            ip addr add "192.168.$tenant.$((10+n))/24" \
            dev eth1

        nsenter -t "$host_pid" -n \
            ip link set eth1 mtu 1450 up

        echo "[PASS] $host attached to $leaf"
    done
done

echo "=== TENANT HOST DEPLOYMENT COMPLETE ==="
