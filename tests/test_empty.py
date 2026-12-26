"""Validation Test Case T02: Empty or Missing Input.

Verifies that simulator.py safely detects and reports:
1. A 0-byte empty synthetic CSV file.
2. A header-only synthetic CSV file with zero sensor records.
3. A non-existent input file path.
"""

from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

import simulator  # noqa: E402


class TestEmptyOrMissingInput(unittest.TestCase):
    """T02: Validate safe handling of empty and missing synthetic inputs."""

    def test_zero_byte_empty_csv(self) -> None:
        """0-byte synthetic CSV should raise SimulationError with clear message."""
        with tempfile.TemporaryDirectory() as tmp_dir:
            empty_csv = Path(tmp_dir) / "synthetic_empty_0bytes.csv"
            empty_csv.write_text("", encoding="utf-8")
            output_csv = Path(tmp_dir) / "out.csv"

            with self.assertRaises(simulator.SimulationError) as ctx:
                simulator.run_simulation(input_path=empty_csv, output_path=output_csv)

            self.assertIn("empty", str(ctx.exception).lower())
            self.assertFalse(output_csv.exists())

    def test_header_only_csv_no_records(self) -> None:
        """Header-only synthetic CSV should raise SimulationError."""
        with tempfile.TemporaryDirectory() as tmp_dir:
            header_only_csv = Path(tmp_dir) / "synthetic_header_only.csv"
            header_only_csv.write_text(
                "sample_id,timestamp,sensor,value,threshold,status\n",
                encoding="utf-8",
            )
            output_csv = Path(tmp_dir) / "out.csv"

            with self.assertRaises(simulator.SimulationError) as ctx:
                simulator.run_simulation(
                    input_path=header_only_csv, output_path=output_csv
                )

            self.assertIn("no sensor records", str(ctx.exception).lower())
            self.assertFalse(output_csv.exists())

    def test_missing_file_via_cli(self) -> None:
        """Missing input file via CLI should exit with code 1 and report error."""
        with tempfile.TemporaryDirectory() as tmp_dir:
            missing_csv = Path(tmp_dir) / "synthetic_missing_file.csv"
            output_csv = Path(tmp_dir) / "out.csv"

            proc = subprocess.run(
                [
                    sys.executable,
                    str(PROJECT_ROOT / "simulator.py"),
                    "--input",
                    str(missing_csv),
                    "--output",
                    str(output_csv),
                ],
                capture_output=True,
                text=True,
                check=False,
            )

            self.assertEqual(proc.returncode, 1)
            self.assertIn("[ERROR]", proc.stderr)
            self.assertIn("not found", proc.stderr.lower())


if __name__ == "__main__":
    unittest.main(verbosity=2)
