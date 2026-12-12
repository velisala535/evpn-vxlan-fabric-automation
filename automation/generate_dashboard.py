import json
import re
from pathlib import Path
from html import escape

ROOT = Path(__file__).resolve().parents[1]
EVIDENCE = ROOT / "evidence"


def read(name):
    return (EVIDENCE / name).read_text()


def extract(pattern, text):
    match = re.search(pattern, text)
    if not match:
        raise ValueError(f"Missing evidence: {pattern}")
    return match.group(1)


def summary(text):
    return (
        int(extract(r"Passed:\s*(\d+)", text)),
        int(extract(r"Total checks:\s*(\d+)", text))
    )


convergence = read("convergence-benchmark.txt")

withdrawal = extract(
    r"withdrawal:\s*([\d.]+)", convergence
)

restoration = extract(
    r"restoration:\s*([\d.]+)", convergence
)

packets = re.findall(
    r"(\d+) packets transmitted,\s*(\d+) packets received",
    read("overlay-benchmark.txt")
)

assert len(packets) == 2

sent = sum(int(a) for a, b in packets)
received = sum(int(b) for a, b in packets)

delivery = received / sent * 100
loss = 100 - delivery

coverage = json.loads(
    (ROOT / "coverage.json").read_text()
)["totals"]

software = read("software-test-results.txt")
tests = extract(r"Ran (\d+) tests", software)

assert re.search(r"(?m)^OK\s*$", software)

isolation_pass, isolation_total = summary(
    read("tenant-isolation.txt")
)

replay_counts = {}

for scenario in ("healthy", "degraded", "recovered"):
    records = json.loads(
        (ROOT / "fixtures" / scenario /
         "telemetry.json").read_text()
    )
    replay_counts[scenario] = len(records)

fixtures = sum(replay_counts.values())

fresh_pass, fresh_total = summary(
    read("reproducibility-validation.txt")
)

scenarios = []

for label, filename in [
    ("Healthy baseline", "healthy-validation.txt"),
    ("Spine isolation", "degraded-validation.txt"),
    ("Network recovery", "recovered-validation.txt"),
    ("Fresh deployment", "reproducibility-validation.txt")
]:
    passed, total = summary(read(filename))

    assert total > 0
    assert 0 <= passed <= total

    scenarios.append((label, passed, total))
    print(f"[PASS] Evidence loaded: {label}: {passed}/{total}")

cards = [
    ("Virtual infrastructure", "11 nodes"),
    ("VXLAN segments", "2 VNIs"),
    ("Fabric validation", f"{fresh_pass}/{fresh_total}"),
    ("Tenant isolation", f"{isolation_pass}/{isolation_total}"),
    ("Path withdrawal", f"{withdrawal} ms"),
    ("ECMP restoration", f"{restoration} ms"),
    ("Packet delivery", f"{delivery:.1f}%"),
    ("Packet loss", f"{loss:.1f}%"),
    ("Software tests", f"{tests}/{tests}"),
    ("Validator coverage", f'{coverage["percent_covered"]:.0f}%'),
    ("Captured telemetry", str(fixtures)),
    ("Packet count", f"{received}/{sent}")
]

tiles = "".join(
    f'<div class="tile"><span>{escape(label)}</span>'
    f'<strong>{escape(value)}</strong></div>'
    for label, value in cards
)

bars = ""

for label, passed, total in scenarios:
    percent = passed / total * 100

    bars += f"""
    <div class="scenario">
      <div class="heading">
        <b>{escape(label)}</b>
        <span>{passed}/{total}</span>
      </div>
      <div class="track">
        <div class="passed" style="width:{percent}%"></div>
      </div>
    </div>
    """

page = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>EVPN-VXLAN Fabric Assurance</title>
<style>
* {{ box-sizing: border-box; }}
body {{
    background: #0f172a;
    color: #e2e8f0;
    font-family: Arial, sans-serif;
    margin: 0;
    padding: 32px;
}}
main {{ max-width: 1250px; margin: auto; }}
h1 {{ font-size: 36px; margin-bottom: 8px; }}
h2 {{ margin-top: 32px; }}
p {{ color: #94a3b8; line-height: 1.6; }}
.grid {{
    display: grid;
    grid-template-columns: repeat(auto-fit,minmax(220px,1fr));
    gap: 16px;
}}
.tile, .scenario {{
    background: #1e293b;
    border: 1px solid #334155;
    border-radius: 14px;
    padding: 22px;
}}
.tile span {{ color: #94a3b8; display: block; }}
.tile strong {{
    display: block;
    font-size: 30px;
    color: #4ade80;
    margin-top: 12px;
}}
.scenario {{ margin-bottom: 14px; }}
.heading {{
    display: flex;
    justify-content: space-between;
    margin-bottom: 15px;
}}
.track {{
    background: #ef4444;
    height: 13px;
    border-radius: 20px;
    overflow: hidden;
}}
.passed {{ background: #22c55e; height: 100%; }}
footer {{
    border-top: 1px solid #334155;
    margin-top: 32px;
    padding-top: 20px;
}}
</style>
</head>
<body>
<main>
<p>NETWORK ENGINEERING PORTFOLIO</p>
<h1>EVPN-VXLAN Fabric Assurance</h1>
<p>MP-BGP EVPN | VXLAN | ECMP | Python | NetDevOps</p>

<h2>Engineering performance metrics</h2>
<div class="grid">{tiles}</div>

<h2>Network regression lifecycle</h2>
{bars}

<p>Spine isolation intentionally removes redundancy.
Expected validation failures demonstrate fault detection.</p>

<footer>
<b>Jayanth Velisala</b>
<p>Independent virtual data center engineering project.</p>
<p>Snapshot dashboard generated from captured laboratory evidence.
Infrastructure counts describe the configured topology.
Convergence timings are individual forwarding-table observations,
not production SLA measurements.
Coverage applies only to the Python fabric validator.</p>
</footer>
</main>
</body>
</html>
"""

destination = ROOT / "evpn-dashboard.html"
destination.write_text(page, encoding="utf-8")

print("[PASS] Evidence parsed successfully")
print(f"[PASS] Packet delivery: {delivery:.1f}%")
print(f"[PASS] Packet loss: {loss:.1f}%")
print(f"[PASS] Telemetry responses: {fixtures}")
print(f"[PASS] Dashboard generated: {destination}")
