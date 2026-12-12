import io
import json
import unittest
import subprocess

from pathlib import Path
from contextlib import redirect_stdout
from unittest.mock import patch
from automation import validate_fabric


ROOT = Path(__file__).resolve().parents[1]


class FabricScenarioTests(unittest.TestCase):

    def run_scenario(self, scenario):
        path = ROOT / "fixtures" / scenario / "telemetry.json"

        records = json.loads(path.read_text())
        self.assertEqual(len(records), 29)

        position = 0

        def replay(container, *commands):
            nonlocal position

            self.assertLess(position, len(records))

            record = records[position]
            position += 1

            self.assertEqual(record["container"], container)
            self.assertEqual(record["commands"], list(commands))

            return subprocess.CompletedProcess(
                args=[container, *commands],
                returncode=record["returncode"],
                stdout=record["stdout"],
                stderr=record["stderr"]
            )

        output = io.StringIO()

        with patch.object(
            validate_fabric,
            "execute",
            side_effect=replay
        ):
            with redirect_stdout(output):
                status = validate_fabric.main()

        self.assertEqual(position, len(records))

        return status, output.getvalue()

    def test_healthy_fabric(self):
        code, report = self.run_scenario("healthy")

        self.assertEqual(code, 0)
        self.assertIn("Total checks: 36", report)
        self.assertIn("Passed: 36", report)
        self.assertIn("Failed: 0", report)

    def test_spine_failure_detection(self):
        code, report = self.run_scenario("degraded")

        self.assertEqual(code, 1)
        self.assertIn("Total checks: 36", report)
        self.assertIn("Passed: 24", report)
        self.assertIn("Failed: 12", report)

        failures = [
            line for line in report.splitlines()
            if line.startswith("[FAIL]")
        ]

        self.assertEqual(len(failures), 12)

        self.assertEqual(
            sum("EVPN peer" in line for line in failures),
            6
        )

        self.assertEqual(
            sum("ECMP" in line for line in failures),
            6
        )

    def test_recovered_fabric(self):
        code, report = self.run_scenario("recovered")

        self.assertEqual(code, 0)
        self.assertIn("Total checks: 36", report)
        self.assertIn("Passed: 36", report)
        self.assertIn("Failed: 0", report)


if __name__ == "__main__":
    unittest.main()
