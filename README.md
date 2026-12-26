# Simulated Sensor Monitor (`Simulate Firmware`)

## 1. Project Title
**Simulated Firmware – Simulated Sensor Monitor**

## 2. Project Objective
This project implements a software-based firmware simulation for monitoring synthetic sensor readings. It demonstrates reading sensor records, validating inputs, comparing sensor values against configured thresholds, generating simulated firmware states (`NORMAL` or `ALERT`), and validating behavior through automated test cases.

> **Note:** This is a **simulated firmware** project implemented in software using synthetic data. No physical sensors, microcontrollers, or hardware are required.

## 3. Tools and Technologies Used
- **Language:** Python 3 (verified on Python 3.14.11)
- **Libraries:** Python Standard Library only (`csv`, `math`, `argparse`, `pathlib`, `sys`, `unittest`, `tempfile`, `subprocess`, `hashlib`)
- **Data Format:** CSV (`UTF-8`)

## 4. Input Data Description
The simulator uses the supplied synthetic practice dataset at `input/practice-data.csv`, which remains unmodified. It contains **24 records** and **6 fields**:

| Field | Description | Example |
| :--- | :--- | :--- |
| `sample_id` | Synthetic sample identifier (preserved as text) | `SAMPLE-0001` |
| `timestamp` | ISO 8601 date/time string | `2026-01-01T08:00:00Z` |
| `sensor` | Simulated sensor type (`voltage`, `current`, `temperature`) | `voltage` |
| `value` | Fictional numeric sensor reading (no units invented) | `42` |
| `threshold` | Fictional numeric threshold (no units invented) | `60` |
| `status` | Original status field (preserved unchanged) | `open` |

## 5. Firmware Simulation Methodology
1. **Simulated Sensor Read:** `simulator.py` reads `input/practice-data.csv` row by row in read-only mode.
2. **Validation & Error Handling:** Each record is checked for required columns, non-empty values, valid sensor names (`voltage`, `current`, `temperature`), and finite numeric values for `value` and `threshold`. Missing or invalid values are never silently replaced; errors are reported clearly via `SimulationError` and exit code `1`.
3. **Output Generation:** All 6 original fields are preserved unchanged, and a new `simulated_state` column is written to `output/simulation_results.csv`.

For deeper technical details, see [docs/firmware_logic.md](docs/firmware_logic.md).

## 6. Threshold Comparison Logic
For each validated record:
- If `value > threshold` → `simulated_state = ALERT`
- If `value <= threshold` → `simulated_state = NORMAL`

## 7. Project Folder Structure
```text
Simulated_Sensor_Monitor/
│
├── input/
│   └── practice-data.csv
│
├── output/
│   ├── simulation_results.csv
│   └── validation_results.csv
│
├── tests/
│   ├── test_normal.py
│   ├── test_empty.py
│   └── test_invalid.py
│
├── docs/
│   ├── firmware_logic.md
│   └── test_evidence.md
│
├── simulator.py
└── README.md
```

## 8. Instructions to Run the Simulator
Run the simulator from the project root directory:

```powershell
python simulator.py
```

Optional custom input/output paths:
```powershell
python simulator.py --input input/practice-data.csv --output output/simulation_results.csv
```

Run the three validation test suites:
```powershell
python tests/test_normal.py
python tests/test_empty.py
python tests/test_invalid.py
```

## 9. Validation Test Results
All three validation test cases passed when executed against the simulator:

| Test ID | Test Description | Expected Result | Observed Result | Status | Evidence |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **T01** | Normal input (24 records) | Process 24 records; preserve 6 fields; compute `simulated_state` | 24 records processed (11 `NORMAL`, 13 `ALERT`); input unchanged; 1/1 test OK | **PASS** | [test_normal.py](tests/test_normal.py), [simulation_results.csv](output/simulation_results.csv) |
| **T02** | Empty or missing input | Reject 0-byte, header-only, and missing files cleanly | Raised `SimulationError` / CLI exit code `1` with `[ERROR]`; 3/3 tests OK | **PASS** | [test_empty.py](tests/test_empty.py) |
| **T03** | Constraint violation | Reject invalid sensor, non-numeric reading, and blank field | Raised `SimulationError` / CLI exit code `1` reporting exact row/field; 3/3 tests OK | **PASS** | [test_invalid.py](tests/test_invalid.py) |

Full recorded results are stored in [output/validation_results.csv](output/validation_results.csv) and [docs/test_evidence.md](docs/test_evidence.md).

## 10. Assumptions and Limitations
- **Software Simulation Only:** Simulates firmware logic on static CSV records rather than real-time hardware interrupts or ADC peripherals.
- **No Units Invented:** `value` and `threshold` are treated as unitless fictional numeric values, matching the supplied data dictionary.
- **Allowed Sensors:** Valid sensor names are constrained to `voltage`, `current`, and `temperature` as observed in `practice-data.csv`.
- **Stateless Evaluation:** Each record is evaluated independently against its own `threshold` without hysteresis or time-windowed debouncing.
