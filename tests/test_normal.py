"""Validation Test Case T01: Normal Input.

Verifies that simulator.py processes all 24 records from input/practice-data.csv,
preserves all six original fields unchanged, computes simulated_state accurately
using (value > threshold -> ALERT, value <= threshold -> NORMAL), and leaves the
original input file untouched.
"""

import csv
import hashlib
from pathlib import Path
import sys
import tempfile
import unittest

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

import simulator  # noqa: E402


class TestNormalInput(unittest.TestCase):
    """T01: Validate normal processing of the 24 synthetic practice records."""

    def test_normal_24_records_processing(self) -> None:
        """Process practice-data.csv and verify record count, fields, and states."""
        input_path = PROJECT_ROOT / "input" / "practice-data.csv"
        original_hash = hashlib.sha256(input_path.read_bytes()).hexdigest()

        with tempfile.TemporaryDirectory() as tmp_dir:
            output_path = Path(tmp_dir) / "simulation_results.csv"
            results = simulator.run_simulation(
                input_path=input_path,
                output_path=output_path,
            )

            # Verify all 24 records were processed.
            self.assertEqual(len(results), 24)
            self.assertTrue(output_path.exists())

            # Read back the original input and generated output CSVs.
            with input_path.open("r", encoding="utf-8", newline="") as f_in:
                input_rows = list(csv.DictReader(f_in))

            with output_path.open("r", encoding="utf-8", newline="") as f_out:
                reader = csv.DictReader(f_out)
                self.assertEqual(
                    tuple(reader.fieldnames or ()), simulator.OUTPUT_FIELDS
                )
                output_rows = list(reader)

            self.assertEqual(len(output_rows), 24)

            # Verify each row preserves original fields and computes simulated_state.
            for src_row, out_row in zip(input_rows, output_rows):
                for field in simulator.REQUIRED_FIELDS:
                    self.assertEqual(out_row[field], src_row[field])

                expected_state = (
                    "ALERT"
                    if float(src_row["value"]) > float(src_row["threshold"])
                    else "NORMAL"
                )
                self.assertEqual(out_row["simulated_state"], expected_state)

        # Confirm the original input file was not modified.
        after_hash = hashlib.sha256(input_path.read_bytes()).hexdigest()
        self.assertEqual(original_hash, after_hash)


if __name__ == "__main__":
    unittest.main(verbosity=2)
