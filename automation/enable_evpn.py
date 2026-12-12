import subprocess

for node in ["spine1", "spine2", "leaf1", "leaf2", "leaf3"]:
    spine = node.startswith("spine")
    n = int(node[-1])
    asn = 65000 if spine else 65100 + n

    if spine:
        peers = [
            f"10.200.{(n-1)*3+l}.2"
            for l in range(1, 4)
        ]
    else:
        peers = [
            f"10.200.{(s-1)*3+n}.1"
            for s in range(1, 3)
        ]

    commands = [
        "configure terminal",
        "route-map EVPN-PERMIT permit 10",
        "exit",
        f"router bgp {asn}",
        "address-family l2vpn evpn"
    ]

    for peer in peers:
        commands.append(f"neighbor {peer} activate")
        commands.append(f"neighbor {peer} route-map EVPN-PERMIT in")
        commands.append(f"neighbor {peer} route-map EVPN-PERMIT out")

        if spine:
            commands.append(
                f"neighbor {peer} attribute-unchanged next-hop"
            )

    if not spine:
        commands.append("advertise-all-vni")

    commands.extend([
        "exit-address-family",
        "exit",
        "end"
    ])

    cmd = [
        "sudo", "docker", "exec",
        f"clab-evpn-fabric-{node}", "vtysh"
    ]

    for command in commands:
        cmd.extend(["-c", command])

    subprocess.run(cmd, check=True)
    print(f"[PASS] EVPN configured on {node}")
