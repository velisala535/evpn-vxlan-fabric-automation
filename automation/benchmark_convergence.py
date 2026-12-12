import subprocess
import time
import re

LEAF = "clab-evpn-fabric-leaf1"
TARGET = "10.255.2.13/32"

PRIMARY = "10.200.1.1"
SECONDARY = "10.200.4.1"


def execute(*args):
    return subprocess.check_output(
        ["docker", "exec", LEAF, *args],
        text=True,
        timeout=5
    ).strip()


def paths():
    output = execute("ip", "route", "show", TARGET)
    return set(re.findall(r"\bvia (\d+\.\d+\.\d+\.\d+)", output))


def wait_for_paths(expected, start, timeout=90):
    while time.monotonic() - start < timeout:
        if paths() == expected:
            return (time.monotonic() - start) * 1000

        time.sleep(0.05)

    raise TimeoutError("Expected forwarding paths not detected")


print("=== EVPN-VXLAN CONVERGENCE BENCHMARK ===")

expected = {PRIMARY, SECONDARY}

if paths() != expected:
    raise RuntimeError("Baseline ECMP verification failed")

print("[PASS] Two baseline forwarding paths verified")

try:
    start = time.monotonic()
    execute("ip", "link", "set", "eth1", "down")

    withdrawal = wait_for_paths({SECONDARY}, start)

    print(f"[PASS] Failed path withdrawal: {withdrawal:.2f} ms")

    time.sleep(5)

    start = time.monotonic()
    execute("ip", "link", "set", "eth1", "up")

    restoration = wait_for_paths(expected, start)

    print(f"[PASS] ECMP restoration: {restoration:.2f} ms")

finally:
    execute("ip", "link", "set", "eth1", "up")

print("=== FINAL FORWARDING TABLE ===")
print(execute("ip", "route", "show", TARGET))

print("=== BENCHMARK COMPLETE ===")
