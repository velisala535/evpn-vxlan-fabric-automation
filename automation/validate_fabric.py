import subprocess
import re

results = []


def execute(container, *args):
    return subprocess.run(
        ["docker", "exec", container, *args],
        capture_output=True,
        text=True,
        timeout=20
    )


def check(name, condition):
    results.append(bool(condition))
    print(f"[{'PASS' if condition else 'FAIL'}] {name}")


def established_peers(output):
    return {
        row[0]
        for line in output.splitlines()
        if len(row := line.split()) >= 11
        and row[0].startswith("10.200.")
        and row[9].isdigit()
    }


def forwarding_paths(output):
    return set(re.findall(
        r"\bvia (\d+\.\d+\.\d+\.\d+)", output
    ))


def remote_vteps(output):
    return {
        match.group(1)
        for line in output.splitlines()
        if "extern_learn" in line
        and (match := re.search(r"\bdst (\S+)", line))
    }


def main():
    results.clear()

    print("=== EVPN CONTROL PLANE ===")

    for node in ["spine1", "spine2",
                 "leaf1", "leaf2", "leaf3"]:

        n = int(node[-1])
        container = f"clab-evpn-fabric-{node}"

        if node.startswith("spine"):
            expected = [
                f"10.200.{(n-1)*3+l}.2"
                for l in range(1, 4)
            ]
        else:
            expected = [
                f"10.200.{(s-1)*3+n}.1"
                for s in range(1, 3)
            ]

        r = execute(
            container, "vtysh", "-c",
            "show bgp l2vpn evpn summary"
        )

        peers = established_peers(r.stdout)

        for peer in expected:
            check(f"{node} EVPN peer {peer}",
                  r.returncode == 0 and peer in peers)

    print("=== UNDERLAY ECMP ===")

    for src in range(1, 4):
        expected = {
            f"10.200.{src}.1",
            f"10.200.{src+3}.1"
        }

        for dst in range(1, 4):
            if src == dst:
                continue

            target = f"10.255.2.{10+dst}/32"

            r = execute(
                f"clab-evpn-fabric-leaf{src}",
                "ip", "route", "show", target
            )

            check(
                f"leaf{src} ECMP {target}",
                r.returncode == 0
                and forwarding_paths(r.stdout) == expected
            )

    print("=== TENANT CONNECTIVITY ===")

    for tenant in (10, 20):
        for src in range(1, 4):
            for dst in range(1, 4):
                if src == dst:
                    continue

                r = execute(
                    f"evpn-host-{tenant}-{src}",
                    "ping", "-I", "eth1",
                    "-c", "3", "-W", "2",
                    f"192.168.{tenant}.{10+dst}"
                )

                check(
                    f"VNI {10000+tenant} host{src} -> host{dst}",
                    r.returncode == 0
                    and bool(re.search(
                        r"3 packets transmitted, 3 packets received",
                        r.stdout
                    ))
                )

    print("=== VXLAN REMOTE MAC FORWARDING ===")

    for src in range(1, 4):
        expected = {
            f"10.255.2.{10+n}"
            for n in range(1, 4) if n != src
        }

        for tenant in (10, 20):
            r = execute(
                f"clab-evpn-fabric-leaf{src}",
                "bridge", "fdb", "show",
                "dev", f"vxlan{tenant}"
            )

            check(
                f"leaf{src} VNI {10000+tenant} remote VTEPs",
                r.returncode == 0
                and remote_vteps(r.stdout) == expected
            )

    passed = sum(results)
    total = len(results)
    failed = total - passed

    print("\n=== FABRIC VALIDATION SUMMARY ===")
    print(f"Total checks: {total}")
    print(f"Passed: {passed}")
    print(f"Failed: {failed}")
    print(f"Success rate: {passed/total*100:.2f}%")
    print(f"Overall: {'PASS' if failed == 0 else 'FAIL'}")

    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
