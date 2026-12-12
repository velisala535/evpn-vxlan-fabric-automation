from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CONFIGS = ROOT / "configs"
CONFIGS.mkdir(exist_ok=True)

devices = {}

for s in range(1, 3):
    devices[f"spine{s}"] = {
        "asn": 65000,
        "loopback": f"10.255.2.{s}",
        "interfaces": [],
        "neighbors": []
    }

for l in range(1, 4):
    devices[f"leaf{l}"] = {
        "asn": 65100 + l,
        "loopback": f"10.255.2.{10+l}",
        "interfaces": [],
        "neighbors": []
    }

links = []

for s in range(1, 3):
    for l in range(1, 4):
        subnet = (s-1)*3+l
        spine = f"spine{s}"
        leaf = f"leaf{l}"

        sip = f"10.200.{subnet}.1"
        lip = f"10.200.{subnet}.2"

        devices[spine]["interfaces"].append(
            (f"eth{l}", sip)
        )
        devices[leaf]["interfaces"].append(
            (f"eth{s}", lip)
        )

        devices[spine]["neighbors"].append(
            (lip, 65100+l)
        )
        devices[leaf]["neighbors"].append(
            (sip, 65000)
        )

        links.append(
            (f"{spine}:eth{l}", f"{leaf}:eth{s}")
        )

for name, d in devices.items():
    lines = [
        "frr defaults traditional",
        f"hostname {name}",
        "service integrated-vtysh-config",
        "!",
        "interface lo",
        f" ip address {d['loopback']}/32",
        "!"
    ]

    for interface, address in d["interfaces"]:
        lines.extend([
            f"interface {interface}",
            f" ip address {address}/30",
            " no shutdown",
            "!"
        ])

    lines.extend([
        "ip prefix-list UNDERLAY seq 10 permit 10.255.2.0/24 ge 32",
        "!",
        "route-map UNDERLAY permit 10",
        " match ip address prefix-list UNDERLAY",
        "!",
        f"router bgp {d['asn']}",
        f" bgp router-id {d['loopback']}"
    ])

    for peer, asn in d["neighbors"]:
        lines.append(
            f" neighbor {peer} remote-as {asn}"
        )

    lines.extend([
        " !",
        " address-family ipv4 unicast",
        f"  network {d['loopback']}/32",
        "  maximum-paths 2"
    ])

    for peer, _ in d["neighbors"]:
        lines.extend([
            f"  neighbor {peer} activate",
            f"  neighbor {peer} route-map UNDERLAY in",
            f"  neighbor {peer} route-map UNDERLAY out"
        ])

    lines.extend([
        " exit-address-family",
        "!",
        "end"
    ])

    (CONFIGS / f"{name}.conf").write_text(
        "\n".join(lines) + "\n"
    )

    print(f"[PASS] Generated {name}.conf")

topology = [
    "name: evpn-fabric",
    "",
    "topology:",
    "  kinds:",
    "    frr:",
    "      image: quay.io/frrouting/frr:containerlab-10.7.1",
    "      daemons:",
    "        - bgpd",
    "  nodes:"
]

for name in devices:
    topology.extend([
        f"    {name}:",
        "      kind: frr",
        f"      startup-config: configs/{name}.conf"
    ])

topology.append("  links:")

for a, b in links:
    topology.append(
        f'    - endpoints: ["{a}", "{b}"]'
    )

(ROOT / "topology.clab.yml").write_text(
    "\n".join(topology) + "\n"
)

print("[PASS] Generated topology.clab.yml")
print(f"Routers: {len(devices)}")
print(f"Fabric links: {len(links)}")
