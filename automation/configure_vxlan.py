import subprocess


def execute(node, *args):
    subprocess.run(
        ["sudo", "docker", "exec",
         f"clab-evpn-fabric-{node}", *args],
        check=True
    )


for n in range(1, 4):
    node = f"leaf{n}"
    vtep = f"10.255.2.{10+n}"

    for tenant in (10, 20):
        vni = 10000 + tenant
        bridge = f"br{tenant}"
        vxlan = f"vxlan{tenant}"

        execute(node, "ip", "link", "add",
                bridge, "type", "bridge")

        execute(node, "ip", "link", "add",
                vxlan, "type", "vxlan",
                "id", str(vni),
                "local", vtep,
                "dstport", "4789",
                "nolearning")

        execute(node, "ip", "link", "set",
                vxlan, "master", bridge)

        execute(node, "ip", "link", "set",
                vxlan, "type", "bridge_slave",
                "learning", "off")

        execute(node, "ip", "link", "set",
                bridge, "up")

        execute(node, "ip", "link", "set",
                vxlan, "up")

        execute(
            node, "vtysh",
            "-c", "configure terminal",
            "-c", f"router bgp {65100+n}",
            "-c", "address-family l2vpn evpn",
            "-c", f"vni {vni}",
            "-c", f"route-target import 65000:{vni}",
            "-c", f"route-target export 65000:{vni}",
            "-c", "end"
        )

        print(f"[PASS] {node}: VNI {vni}")

print("=== VXLAN CONFIGURATION COMPLETE ===")
