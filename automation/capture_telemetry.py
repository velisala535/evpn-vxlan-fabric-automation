import argparse
import json
from pathlib import Path
from unittest.mock import patch
from automation import validate_fabric

parser = argparse.ArgumentParser()
parser.add_argument(
    "scenario",
    choices=["healthy", "degraded", "recovered"]
)
args = parser.parse_args()

directory = Path("fixtures") / args.scenario
directory.mkdir(parents=True, exist_ok=True)

records = []
original_execute = validate_fabric.execute


def capture(container, *commands):
    result = original_execute(container, *commands)

    records.append({
        "container": container,
        "commands": list(commands),
        "returncode": result.returncode,
        "stdout": result.stdout,
        "stderr": result.stderr
    })

    return result


with patch.object(
    validate_fabric, "execute",
    side_effect=capture
):
    status = validate_fabric.main()

output = directory / "telemetry.json"

output.write_text(
    json.dumps(records, indent=2) + "\n"
)

print(f"Captured commands: {len(records)}")
print(f"Fixture saved: {output}")

raise SystemExit(status)
