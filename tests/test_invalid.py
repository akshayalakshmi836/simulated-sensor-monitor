"""Validation Test Case T03: Constraint Violation.

Verifies that simulator.py detects and clearly reports constraint violations
on synthetic test inputs, including:
1. Invalid sensor name (e.g., 'pressure').
2. Invalid numeric reading (e.g., 'invalid_num').
3. Missing required field value (no silent replacement).
"""

from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

import simulator  # noqa: E402


class TestConstraintViolation(unittest.TestCase):
    """T03: Validate detection and reporting of invalid synthetic inputs."""

    def test_invalid_sensor_name(self) -> None:
        """Synthetic record with unknown sensor name should raise SimulationError."""
        with tempfile.TemporaryDirectory() as tmp_dir:
            bad_sensor_csv = Path(tmp_dir) / "synthetic_invalid_sensor.csv"
            bad_sensor_csv.write_text(
                "sample_id,timestamp,sensor,value,threshold,status\n"
                "SYNTH-0001,2026-01-01T08:00:00Z,pressure,45,50,open\n",
                encoding="utf-8",
            )
            output_csv = Path(tmp_dir) / "out.csv"

            with self.assertRaises(simulator.SimulationError) as ctx:
                simulator.run_simulation(
                    input_path=bad_sensor_csv, output_path=output_csv
                )

            self.assertIn("Invalid sensor name", str(ctx.exception))
            self.assertIn("pressure", str(ctx.exception))
            self.assertFalse(output_csv.exists())

    def test_invalid_numeric_reading(self) -> None:
        """Synthetic record with non-numeric value should raise SimulationError."""
        with tempfile.TemporaryDirectory() as tmp_dir:
            bad_num_csv = Path(tmp_dir) / "synthetic_invalid_number.csv"
            bad_num_csv.write_text(
                "sample_id,timestamp,sensor,value,threshold,status\n"
                "SYNTH-0002,2026-01-01T09:00:00Z,voltage,not_a_number,50,open\n",
                encoding="utf-8",
            )
            output_csv = Path(tmp_dir) / "out.csv"

            with self.assertRaises(simulator.SimulationError) as ctx:
                simulator.run_simulation(
                    input_path=bad_num_csv, output_path=output_csv
                )

            self.assertIn("Invalid numeric reading", str(ctx.exception))
            self.assertIn("not_a_number", str(ctx.exception))
            self.assertFalse(output_csv.exists())

    def test_missing_field_value_via_cli(self) -> None:
        """Synthetic record with blank value should fail via CLI without silent replacement."""
        with tempfile.TemporaryDirectory() as tmp_dir:
            blank_val_csv = Path(tmp_dir) / "synthetic_blank_value.csv"
            blank_val_csv.write_text(
                "sample_id,timestamp,sensor,value,threshold,status\n"
                "SYNTH-0003,2026-01-01T10:00:00Z,current,,50,open\n",
                encoding="utf-8",
            )
            output_csv = Path(tmp_dir) / "out.csv"

            proc = subprocess.run(
                [
                    sys.executable,
                    str(PROJECT_ROOT / "simulator.py"),
                    "--input",
                    str(blank_val_csv),
                    "--output",
                    str(output_csv),
                ],
                capture_output=True,
                text=True,
                check=False,
            )

            self.assertEqual(proc.returncode, 1)
            self.assertIn("[ERROR]", proc.stderr)
            self.assertIn("value", proc.stderr.lower())


if __name__ == "__main__":
    unittest.main(verbosity=2)
