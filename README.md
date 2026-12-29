# ate-bench-kit

Zero-bloat, MIT-licensed Python toolkit for automated test equipment (ATE) benches, LabVIEW/SCPI integrations, Modbus TCP register polling, and closed-loop PID control.

[![Tests](https://github.com/kiran10299/ate-bench-kit/actions/workflows/ci.yml/badge.svg)](https://github.com/kiran10299/ate-bench-kit/actions)
[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)

## What's Inside
- **`ate_bench_kit/bench_bridge.py`** — Strictly localhost-bound (`127.0.0.1:8765`) HTTP bridge for **Serial/COM SCPI**, **TCP/IP SCPI (`5025`)**, and **Modbus TCP (`502` FC `0x03`)** with built-in `--sim` & `--self-test` modes.
- **`ate_bench_kit/pid.py`** — Discrete PID controller with actuator saturation, anti-windup clamping, and derivative low-pass filtering (matching the live [PID Tuning Lab](https://kiranshivakumar.com/pid-lab.html)).
- **`ate_bench_kit/logger.py`** *(v1.1.0)* — `BenchSessionLogger` for Hi/Lo limit alarm tracking, `PASS`/`FAIL` compliance summary statistics, and CSV/JSON export matching [bench-live.html](https://kiranshivakumar.com/bench-live.html).
- **`templates/pid_labview_formula.txt`** — Copy-ready LabVIEW Formula Node snippet.
- **`templates/pid_iec_st.st`** — Copy-ready IEC-61131-3 Structured Text (Mitsubishi FX5U / TwinCAT).
- **`tests/`** — Automated `unittest` suite exercising HTTP loopback bridge (`--sim`), PID step convergence, and `BenchSessionLogger` pass/fail + CSV/JSON exports.

## BenchSessionLogger Example (v1.1.0)
```python
from ate_bench_kit import BenchSessionLogger

log = BenchSessionLogger(hi_limit_v=24.5, lo_limit_v=0.0, dut_id="PSU-01")
log.record(24.08, 1.41, 50.0, registers=[240, 141, 500, 0])
print(log.summary())  # {'verdict': 'PASS', 'samples': 1, 'alarms': 0, ...}
log.export_csv("bench_run.csv")
log.export_json("bench_run.json")
```

## Quickstart
```bash
# Run built-in simulator bridge on http://127.0.0.1:8765
python -m ate_bench_kit.bench_bridge --sim --port 8765

# Run automated self-test (binds ephemeral port 0 — never collides)
python -m ate_bench_kit.bench_bridge --sim --self-test

# Run full unit test suite
python -m unittest discover -v
```

## Live Browser Frontends
Pairs seamlessly with zero-backend browser workbenches:
- [Live Instrument Bench Console](https://kiranshivakumar.com/bench-live.html)
- [Mini TestStand Sequencer](https://kiranshivakumar.com/seq-lab.html)
- [PID & Control-Loop Tuning Lab](https://kiranshivakumar.com/pid-lab.html)

## Author
**Kiran Shivakumar** — Application Engineer (LabVIEW / ATE / PLC / Robotics) · [kiranshivakumar.com](https://kiranshivakumar.com)
