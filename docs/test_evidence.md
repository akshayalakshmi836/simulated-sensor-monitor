# Validation Test Evidence

All commands below were executed on **Python 3.14.11** in `c:\Users\aksha\Music\Simulated_sensor_monitor`.

## 1. Simulator Execution (`python simulator.py`)

**Command:**
```powershell
python simulator.py
```

**Observed Output:**
```text
[OK] Firmware simulation completed successfully.
Input file        : C:\Users\aksha\Music\Simulated_sensor_monitor\input\practice-data.csv
Output file       : C:\Users\aksha\Music\Simulated_sensor_monitor\output\simulation_results.csv
Records processed : 24
NORMAL states     : 11
ALERT states      : 13
```

## 2. Test Case T01 — Normal Input (`tests/test_normal.py`)

**Command:**
```powershell
python tests/test_normal.py
```

**Observed Output:**
```text
test_normal_24_records_processing (__main__.TestNormalInput.test_normal_24_records_processing)
Process practice-data.csv and verify record count, fields, and states. ... ok

----------------------------------------------------------------------
Ran 1 test in 0.012s

OK
```

## 3. Test Case T02 — Empty or Missing Input (`tests/test_empty.py`)

**Command:**
```powershell
python tests/test_empty.py
```

**Observed Output:**
```text
test_header_only_csv_no_records (__main__.TestEmptyOrMissingInput.test_header_only_csv_no_records)
Header-only synthetic CSV should raise SimulationError. ... ok
test_missing_file_via_cli (__main__.TestEmptyOrMissingInput.test_missing_file_via_cli)
Missing input file via CLI should exit with code 1 and report error. ... ok
test_zero_byte_empty_csv (__main__.TestEmptyOrMissingInput.test_zero_byte_empty_csv)
0-byte synthetic CSV should raise SimulationError with clear message. ... ok

----------------------------------------------------------------------
Ran 3 tests in 0.301s

OK
```

## 4. Test Case T03 — Constraint Violation (`tests/test_invalid.py`)

**Command:**
```powershell
python tests/test_invalid.py
```

**Observed Output:**
```text
test_invalid_numeric_reading (__main__.TestConstraintViolation.test_invalid_numeric_reading)
Synthetic record with non-numeric value should raise SimulationError. ... ok
test_invalid_sensor_name (__main__.TestConstraintViolation.test_invalid_sensor_name)
Synthetic record with unknown sensor name should raise SimulationError. ... ok
test_missing_field_value_via_cli (__main__.TestConstraintViolation.test_missing_field_value_via_cli)
Synthetic record with blank value should fail via CLI without silent replacement. ... ok

----------------------------------------------------------------------
Ran 3 tests in 0.316s

OK
```

## Summary

- **Total Tests Executed:** 7 unit tests across 3 test suites (`T01`, `T02`, `T03`)
- **Result:** All 7 tests PASSED (`OK`)
- **Structured Summary CSV:** [validation_results.csv](../output/validation_results.csv)
