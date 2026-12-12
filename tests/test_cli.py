import io
import json
import runpy
import unittest
import subprocess
import warnings

from pathlib import Path
from unittest.mock import patch
from contextlib import redirect_stdout
from automation import validate_fabric

ROOT = Path(__file__).resolve().parents[1]


class FabricCLITests(unittest.TestCase):

    def test_command_execution(self):
        response = subprocess.CompletedProcess(
            args=[], returncode=0,
            stdout="success", stderr=""
        )

        with patch("subprocess.run",
                   return_value=response) as mock:
            result = validate_fabric.execute(
                "test-container", "ip", "route"
            )

        self.assertEqual(result.stdout, "success")

        mock.assert_called_once_with(
            ["docker", "exec", "test-container",
             "ip", "route"],
            capture_output=True,
            text=True,
            timeout=20
        )

    def run_cli(self, scenario, expected):
        path = ROOT / "fixtures" / scenario / "telemetry.json"
        records = json.loads(path.read_text())
        position = 0

        def replay(command, **kwargs):
            nonlocal position
            record = records[position]
            position += 1

            self.assertEqual(command, [
                "docker", "exec", record["container"],
                *record["commands"]
            ])

            return subprocess.CompletedProcess(
                command,
                record["returncode"],
                record["stdout"],
                record["stderr"]
            )

        with patch("subprocess.run", side_effect=replay):
            with redirect_stdout(io.StringIO()):
                with warnings.catch_warnings():
                    warnings.filterwarnings(
                        "ignore",
                        message=".*found in sys.modules.*",
                        category=RuntimeWarning
                    )

                    with self.assertRaises(SystemExit) as ctx:
                        runpy.run_module(
                            "automation.validate_fabric",
                            run_name="__main__"
                        )

        self.assertEqual(ctx.exception.code, expected)
        self.assertEqual(position, 29)

    def test_cli_healthy(self):
        self.run_cli("healthy", 0)

    def test_cli_degraded(self):
        self.run_cli("degraded", 1)
