# EVPN-VXLAN Fabric Automation & Network Assurance

[![Engineering Dashboard](https://img.shields.io/badge/View-Engineering_Dashboard-0284C7?style=for-the-badge&logo=github&logoColor=white)](https://velisala535.github.io/evpn-vxlan-fabric-automation/evpn-dashboard.html)

[![EVPN-VXLAN Fabric CI](https://github.com/velisala535/evpn-vxlan-fabric-automation/actions/workflows/evpn-ci.yml/badge.svg)](https://github.com/velisala535/evpn-vxlan-fabric-automation/actions/workflows/evpn-ci.yml)
![Python](https://img.shields.io/badge/Python-3.14-blue)
![FRR](https://img.shields.io/badge/FRRouting-10.7.1-orange)
![EVPN](https://img.shields.io/badge/MP--BGP-EVPN-blue)
![VXLAN](https://img.shields.io/badge/VXLAN-Multi--Tenant-purple)
![Tests](https://img.shields.io/badge/Software_Tests-15_Passed-brightgreen)
![Coverage](https://img.shields.io/badge/Validator_Coverage-100%25-brightgreen)

## Project Overview

An independent, reproducible virtual data center networking
project implementing a redundant spine-leaf architecture
with an eBGP underlay, MP-BGP EVPN control plane, VXLAN
overlay, multi-tenant segmentation and automated network
assurance.

The project combines infrastructure deployment, network
programmability, failure injection, packet-level analysis,
regression testing and continuous integration.

## Engineering Results

| Metric | Observed Result |
|---|---:|
| Virtual infrastructure | 11 nodes |
| Spine routers | 2 |
| Leaf routers | 3 |
| Tenant endpoints | 6 |
| Spine-leaf connections | 6 |
| VXLAN network identifiers | 2 |
| Healthy fabric validation | 36/36 |
| Tenant connectivity | 12/12 |
| Tenant isolation | 18/18 |
| Degraded fabric validation | 24/36 |
| Expected failures detected | 12 |
| Network recovery | 36/36 |
| Fresh deployment validation | 36/36 |
| Failed path withdrawal | 104.88 ms |
| ECMP path restoration | 117.23 ms |
| Continuous packet delivery | 99.5% |
| Packet loss during benchmark | 0.5% |
| Captured telemetry responses | 87 |
| Offline software tests | 15/15 |
| Validator statement coverage | 100% |
| Validator branch coverage | 100% |
| Automated quality gate | PASS |
| Reproducible deployment | PASS |

## Network Architecture

```mermaid
graph TD
    S1[Spine 1 - AS65000]
    S2[Spine 2 - AS65000]

    L1[Leaf 1 - AS65101]
    L2[Leaf 2 - AS65102]
    L3[Leaf 3 - AS65103]

    S1 --- L1
    S1 --- L2
    S1 --- L3

    S2 --- L1
    S2 --- L2
    S2 --- L3

    L1 --- A1[Tenant A - Host 1]
    L1 --- B1[Tenant B - Host 1]

    L2 --- A2[Tenant A - Host 2]
    L2 --- B2[Tenant B - Host 2]

    L3 --- A3[Tenant A - Host 3]
    L3 --- B3[Tenant B - Host 3]

    classDef tenantA fill:#2563eb,color:#fff
    classDef tenantB fill:#9333ea,color:#fff

    class A1,A2,A3 tenantA
    class B1,B2,B3 tenantB
```

### Tenant Segmentation

| Tenant | VNI | Subnet | Route Target |
|---|---:|---|---|
| Tenant A | 10010 | 192.168.10.0/24 | 65000:10010 |
| Tenant B | 10020 | 192.168.20.0/24 | 65000:10020 |

### VXLAN Tunnel Endpoints

| Device | VTEP Loopback |
|---|---|
| Leaf 1 | 10.255.2.11 |
| Leaf 2 | 10.255.2.12 |
| Leaf 3 | 10.255.2.13 |

## Technical Implementation

### Underlay Networking

- Redundant two-spine, three-leaf Clos topology.
- eBGP-based IPv4 underlay routing.
- Equal-Cost Multipath routing across both spines.
- Loopback reachability and route installation validation.
- BGP prefix filtering and routing policies.

### EVPN Control Plane

- Multiprotocol BGP L2VPN EVPN address family.
- EVPN Type 2 MAC/IP advertisement.
- EVPN Type 3 inclusive multicast Ethernet tag routes.
- Route distinguisher and route target configuration.
- VTEP next-hop preservation.
- Automated EVPN neighbor configuration.

### VXLAN Data Plane

- Layer 2 overlay networking across three leaf routers.
- Two independently segmented VXLAN VNIs.
- Linux bridges and virtual Ethernet interfaces.
- Network namespace-based endpoint provisioning.
- Remote MAC learning and forwarding database inspection.
- VXLAN encapsulation verification using UDP port 4789.
- Tenant interface MTU of 1450 bytes.

## Automated Network Validation

The Python fabric validator evaluates 36 network health
checks across four validation categories.

| Category | Checks |
|---|---:|
| EVPN neighbor state | 12 |
| Underlay ECMP redundancy | 6 |
| Tenant connectivity | 12 |
| Remote MAC forwarding | 6 |
| Total | 36 |

The validator returns exit code 0 for a healthy fabric
and exit code 1 when validation failures are detected.

## Failure Injection and Recovery

Spine isolation intentionally removes redundant forwarding
paths and associated EVPN sessions.

| Scenario | Passed | Failed |
|---|---:|---:|
| Healthy baseline | 36 | 0 |
| Spine isolation | 24 | 12 |
| Network recovery | 36 | 0 |
| Fresh deployment | 36 | 0 |

The degraded result demonstrates successful detection of
network redundancy loss rather than a failed experiment.

## Performance Benchmarking

A controlled link-failure experiment measured forwarding
path withdrawal and ECMP restoration.

- Failed path withdrawal: 104.88 milliseconds.
- ECMP restoration: 117.23 milliseconds.
- Continuous traffic: 400 transmitted packets.
- Successful delivery: 398 packets.
- Packet delivery rate: 99.5%.
- Packet loss: 0.5%.

Packet loss was calculated from actual packet counts
rather than rounded ping output.

## Software Testing

The offline regression suite includes 15 passing tests
covering:

- Healthy, degraded and recovered network scenarios.
- BGP EVPN neighbor parsing.
- ECMP route validation.
- Missing routes and empty telemetry.
- Remote MAC forwarding validation.
- VXLAN flood-entry filtering.
- Command execution behavior.
- CLI success and failure exit codes.

Three captured telemetry scenarios provide 87 recorded
command responses for repeatable offline testing.

The validator contains 62 measured statements and 26
measured branches, with 100% coverage in the test suite.

## Reproducible Deployment

### Prerequisites

- Linux or WSL2 with VXLAN kernel support.
- Docker.
- Containerlab.
- Python 3.
- Bash, iproute2 and network namespace utilities.
- Root privileges for virtual network configuration.
- Access to the required container images.

### Deploy the Fabric

```bash
sudo bash deploy.sh
```

The deployment script creates the underlay, enables EVPN,
configures VXLAN interfaces, attaches tenant endpoints,
runs network validation and verifies tenant isolation.

The script rejects deployment when an existing EVPN
laboratory is detected.

### Execute Live Validation

```bash
sudo python3 automation/validate_fabric.py
```

### Verify Tenant Isolation

```bash
sudo bash automation/test_isolation.sh
```

### Execute Offline Software Tests

```bash
python3 -m unittest discover -s tests -v
```

### Execute the Quality Gate

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements-dev.txt
bash quality_gate.sh
```

### Generate the Engineering Dashboard

After running the quality gate:

```bash
python3 automation/generate_dashboard.py
```

Open [evpn-dashboard.html](evpn-dashboard.html)
in a web browser to inspect the captured results.

## Continuous Integration

The GitHub Actions workflow is configured to:

- Provision a Python test environment.
- Install pinned testing dependencies.
- Execute offline regression tests.
- Enforce 100% validator coverage.
- Generate HTML and JSON coverage reports.
- Upload engineering reports as workflow artifacts.

See `.github/workflows/evpn-ci.yml`.

## Repository Structure

```text
evpn-vxlan-fabric/
├── .github/workflows/
├── automation/
├── configs/
├── docs/
├── evidence/
├── fixtures/
│   ├── healthy/
│   ├── degraded/
│   └── recovered/
├── tests/
├── deploy.sh
├── evpn-dashboard.html
├── quality_gate.sh
├── requirements-dev.txt
├── topology.clab.yml
└── README.md
```

## Engineering Evidence

- [Healthy validation](evidence/healthy-validation.txt)
- [Degraded validation](evidence/degraded-validation.txt)
- [Recovery validation](evidence/recovered-validation.txt)
- [Tenant isolation](evidence/tenant-isolation.txt)
- [Convergence benchmark](evidence/convergence-benchmark.txt)
- [Continuous traffic benchmark](evidence/overlay-benchmark.txt)
- [Packet analysis](evidence/vxlan-packet-analysis.txt)
- [Software test results](evidence/software-test-results.txt)
- [Quality gate results](evidence/quality-gate-results.txt)
- [Fresh deployment validation](evidence/reproducibility-validation.txt)
- [Reproducibility verification](evidence/reproducibility-final.txt)

## Technologies

Python | Bash | Linux | Docker | Containerlab | FRRouting |
BGP | MP-BGP EVPN | VXLAN | ECMP | Network Namespaces |
TCP/IP | Wireshark-compatible PCAP | tcpdump | JSON |
Git | GitHub Actions | unittest | Coverage.py | NetDevOps

## Project Scope and Limitations

This is an independent virtual laboratory, not a
production data center deployment.

The convergence timings represent individual observations
of forwarding-table changes within the laboratory and
are not production SLA measurements.

Tenant isolation results apply to the tested scenarios
and do not constitute a comprehensive security assessment.

The project implements Layer 2 EVPN-VXLAN segmentation.
Production-scale EVPN multihoming and Layer 3 VNI routing
are outside the current scope.

Coverage applies specifically to the Python fabric
validator, not the entire repository.

The CI workflow executes offline tests using captured
telemetry rather than deploying live routers.

The engineering dashboard presents captured evidence,
not real-time network monitoring.

## Author

**Jayanth Velisala**

Network Engineering | Data Center Networking |
Network Automation | Network Reliability | NetDevOps

- GitHub: https://github.com/velisala535
- LinkedIn: https://www.linkedin.com/in/jayanth-velisala
