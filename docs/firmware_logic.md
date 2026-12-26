# Firmware Simulation Logic (`simulator.py`)

## Overview

`simulator.py` is a software-based simulation of embedded sensor monitoring firmware. It runs entirely in Python 3 using standard libraries and synthetic CSV data, without requiring physical sensors, microcontrollers, or hardware interfaces.

## 1. Simulated Sensor Read

The function `read_sensor_records(input_path)` performs the simulated sensor acquisition stage:

1. Verifies that the input CSV file exists and is non-empty (`st_size > 0`).
2. Reads the CSV header using `csv.DictReader` and checks that all six required fields are present:
   - `sample_id`
   - `timestamp`
   - `sensor`
   - `value`
   - `threshold`
   - `status`
3. Verifies that at least one data row exists after the header.
4. Iterates over each record individually and passes it to `process_sensor_record(record, row_num)`.

## 2. Record Validation & Error Handling

Before evaluating thresholds, `process_sensor_record()` enforces strict validation rules and raises `SimulationError` (and exits with status code `1` in CLI mode) on any violation:

- **Missing/Blank Fields**: Every required field must be present and non-whitespace. Missing values are never silently replaced.
- **Valid Sensor Names**: `sensor` (trimmed and lowercased) must be one of `voltage`, `current`, or `temperature`.
- **Valid Numeric Readings**: `value` and `threshold` are parsed via `parse_finite_number()` into finite `float` values. Non-numeric strings, `NaN`, and `inf` are rejected with the row number and field name.
- **Input Preservation**: `input/practice-data.csv` is opened in read-only mode (`"r"`) and is never modified.

## 3. Threshold Comparison Logic

The function `evaluate_threshold(value, threshold)` implements the firmware state decision:

```text
if value > threshold:
    simulated_state = "ALERT"
else:  # value <= threshold
    simulated_state = "NORMAL"
```

## 4. Output Generation

`write_simulation_results()` writes all processed records to `output/simulation_results.csv` with:
- All six original fields (`sample_id`, `timestamp`, `sensor`, `value`, `threshold`, `status`) preserved unchanged.
- One appended column: `simulated_state` (`NORMAL` or `ALERT`).
