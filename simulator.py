"""Simulated Sensor Monitor Firmware Simulator.

This script simulates embedded sensor monitoring firmware in software.
It reads synthetic sensor records from a CSV file, validates each record,
compares sensor readings against their configured thresholds, and writes
the processed output with a new ``simulated_state`` column.

Note:
    This is a software-based firmware simulation using synthetic data.
    No physical sensors, microcontrollers, or hardware are required.
"""

import argparse
import csv
import math
from pathlib import Path
import sys

# Required fields expected in the input CSV file.
REQUIRED_FIELDS = (
    "sample_id",
    "timestamp",
    "sensor",
    "value",
    "threshold",
    "status",
)

# Output fields: all 6 original fields preserved, plus simulated_state.
OUTPUT_FIELDS = REQUIRED_FIELDS + ("simulated_state",)

# Allowed sensor types based on the supplied practice dataset.
VALID_SENSORS = frozenset({"voltage", "current", "temperature"})

# Default file paths relative to the project root.
PROJECT_ROOT = Path(__file__).resolve().parent
DEFAULT_INPUT_PATH = PROJECT_ROOT / "input" / "practice-data.csv"
DEFAULT_OUTPUT_PATH = PROJECT_ROOT / "output" / "simulation_results.csv"


class SimulationError(Exception):
    """Raised when input data fails firmware validation checks."""


def parse_finite_number(raw_value: str, field_name: str, row_num: int) -> float:
    """Convert a string reading into a finite float or raise SimulationError."""
    text = raw_value.strip()
    if not text:
        raise SimulationError(
            f"Row {row_num}: Missing value for required numeric field '{field_name}'."
        )
    try:
        number = float(text)
    except ValueError as exc:
        raise SimulationError(
            f"Row {row_num}: Invalid numeric reading '{raw_value}' in '{field_name}'."
        ) from exc

    if not math.isfinite(number):
        raise SimulationError(
            f"Row {row_num}: Non-finite numeric reading '{raw_value}' in '{field_name}'."
        )
    return number


def evaluate_threshold(value: float, threshold: float) -> str:
    """Return 'ALERT' if value > threshold, otherwise 'NORMAL'."""
    if value > threshold:
        return "ALERT"
    return "NORMAL"


def process_sensor_record(record: dict[str, str], row_num: int) -> dict[str, str]:
    """Validate a single sensor record and compute its simulated_state.

    Original fields are preserved without modification.
    """
    # Check that every required field is present and non-empty.
    for field in REQUIRED_FIELDS:
        raw = record.get(field)
        if raw is None or not str(raw).strip():
            raise SimulationError(
                f"Row {row_num}: Missing or empty required field '{field}'."
            )

    # Validate sensor type against known simulated sensors.
    sensor_name = record["sensor"].strip().lower()
    if sensor_name not in VALID_SENSORS:
        valid_list = ", ".join(sorted(VALID_SENSORS))
        raise SimulationError(
            f"Row {row_num} ({record['sample_id']}): Invalid sensor name "
            f"'{record['sensor']}'. Expected one of: {valid_list}."
        )

    # Parse numeric sensor reading and threshold.
    reading_value = parse_finite_number(record["value"], "value", row_num)
    threshold_value = parse_finite_number(record["threshold"], "threshold", row_num)

    # Compute simulated firmware state without altering original 'status'.
    simulated_state = evaluate_threshold(reading_value, threshold_value)

    # Build output record preserving all original values as read.
    processed = {field: record[field] for field in REQUIRED_FIELDS}
    processed["simulated_state"] = simulated_state
    return processed


def read_sensor_records(input_path: Path) -> list[dict[str, str]]:
    """Read and validate CSV structure and all sensor records from input_path."""
    if not input_path.exists():
        raise SimulationError(f"Input file not found: {input_path}")

    if input_path.stat().st_size == 0:
        raise SimulationError(f"Input file is empty (0 bytes): {input_path}")

    with input_path.open("r", encoding="utf-8", newline="") as csv_file:
        reader = csv.DictReader(csv_file)

        if reader.fieldnames is None:
            raise SimulationError(f"Input file has no CSV header: {input_path}")

        missing_columns = [
            col for col in REQUIRED_FIELDS if col not in reader.fieldnames
        ]
        if missing_columns:
            raise SimulationError(
                f"Input file is missing required column(s): {', '.join(missing_columns)}"
            )

        raw_rows = list(reader)

    if not raw_rows:
        raise SimulationError(
            f"Input file contains a header but no sensor records: {input_path}"
        )

    processed_records: list[dict[str, str]] = []
    # Data rows start at CSV line 2 (line 1 is the header).
    for row_num, raw_row in enumerate(raw_rows, start=2):
        processed_records.append(process_sensor_record(raw_row, row_num))

    return processed_records


def write_simulation_results(
    records: list[dict[str, str]], output_path: Path
) -> None:
    """Write processed sensor records to output_path as CSV."""
    output_path.parent.mkdir(parents=True, exist_ok=True)
    with output_path.open("w", encoding="utf-8", newline="") as csv_file:
        writer = csv.DictWriter(csv_file, fieldnames=OUTPUT_FIELDS)
        writer.writeheader()
        writer.writerows(records)


def run_simulation(
    input_path: Path = DEFAULT_INPUT_PATH,
    output_path: Path = DEFAULT_OUTPUT_PATH,
) -> list[dict[str, str]]:
    """Run the full simulated sensor read, threshold check, and output write."""
    processed_records = read_sensor_records(input_path)
    write_simulation_results(processed_records, output_path)
    return processed_records


def build_arg_parser() -> argparse.ArgumentParser:
    """Create CLI argument parser for the simulator."""
    parser = argparse.ArgumentParser(
        description="Simulate sensor monitor firmware threshold checks."
    )
    parser.add_argument(
        "--input",
        type=Path,
        default=DEFAULT_INPUT_PATH,
        help=f"Path to input CSV file (default: {DEFAULT_INPUT_PATH})",
    )
    parser.add_argument(
        "--output",
        type=Path,
        default=DEFAULT_OUTPUT_PATH,
        help=f"Path to output CSV file (default: {DEFAULT_OUTPUT_PATH})",
    )
    return parser


def main() -> int:
    """CLI entry point."""
    parser = build_arg_parser()
    args = parser.parse_args()

    try:
        results = run_simulation(input_path=args.input, output_path=args.output)
    except SimulationError as exc:
        print(f"[ERROR] Simulation failed: {exc}", file=sys.stderr)
        return 1

    alert_count = sum(1 for row in results if row["simulated_state"] == "ALERT")
    normal_count = len(results) - alert_count

    print("[OK] Firmware simulation completed successfully.")
    print(f"Input file        : {args.input}")
    print(f"Output file       : {args.output}")
    print(f"Records processed : {len(results)}")
    print(f"NORMAL states     : {normal_count}")
    print(f"ALERT states      : {alert_count}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
