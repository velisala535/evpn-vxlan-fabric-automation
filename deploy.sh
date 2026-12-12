#!/usr/bin/env bash
set -euo pipefail

cd "$(dirname "$0")"

if [ "$EUID" -ne 0 ]; then
    echo "Run using: sudo bash deploy.sh"
    exit 1
fi

if docker ps -a --format '{{.Names}}' |
   grep -E '^(clab-evpn-fabric-|evpn-host-)' ; then
    echo "Existing EVPN lab detected."
    echo "Deployment stopped to protect existing lab."
    exit 1
fi

mkdir -p evidence

echo "=== DEPLOYING UNDERLAY ==="
containerlab deploy -t topology.clab.yml

sleep 20

echo "=== CONFIGURING EVPN ==="
python3 automation/enable_evpn.py

echo "=== CONFIGURING VXLAN ==="
python3 automation/configure_vxlan.py

sleep 15

echo "=== DEPLOYING TENANT HOSTS ==="
bash automation/attach_hosts.sh

sleep 15

echo "=== NETWORK VALIDATION ==="
python3 -u automation/validate_fabric.py \
    | tee evidence/reproducibility-validation.txt

echo "=== TENANT ISOLATION ==="
bash automation/test_isolation.sh \
    | tee evidence/reproducibility-isolation.txt

echo "=== REPRODUCIBLE DEPLOYMENT: PASS ==="
