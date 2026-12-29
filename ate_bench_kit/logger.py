"""Bench session logger with Hi/Lo limit alarms and CSV/JSON export."""

from __future__ import annotations

import csv
import datetime as dt
import io
import json
import pathlib
from typing import Any


class BenchSessionLogger:
    """Collects ATE bench telemetry samples and computes PASS/FAIL compliance."""

    def __init__(
        self,
        hi_limit_v: float = 24.5,
        lo_limit_v: float = 0.0,
        dut_id: str = "DUT-001",
    ) -> None:
        self.hi_limit_v = float(hi_limit_v)
        self.lo_limit_v = float(lo_limit_v)
        self.dut_id = str(dut_id)
        self.samples: list[dict[str, Any]] = []

    def record(
        self,
        voltage_v: float,
        current_a: float,
        freq_hz: float = 50.0,
        registers: list[int] | None = None,
        ts: str | None = None,
    ) -> dict[str, Any]:
        v = float(voltage_v)
        i = float(current_a)
        f = float(freq_hz)
        alarm = v > self.hi_limit_v or v < self.lo_limit_v
        entry: dict[str, Any] = {
            "ts": ts or dt.datetime.now(dt.timezone.utc).isoformat(),
            "voltage_v": round(v, 5),
            "current_a": round(i, 5),
            "freq_hz": round(f, 4),
            "alarm": alarm,
            "registers": list(registers) if registers is not None else [],
        }
        self.samples.append(entry)
        return entry

    def summary(self) -> dict[str, Any]:
        count = len(self.samples)
        if count == 0:
            return {
                "dut_id": self.dut_id,
                "samples": 0,
                "alarms": 0,
                "verdict": "FAIL",
                "hi_limit_v": self.hi_limit_v,
                "lo_limit_v": self.lo_limit_v,
                "v_min": 0.0,
                "v_avg": 0.0,
                "v_max": 0.0,
                "i_min": 0.0,
                "i_avg": 0.0,
                "i_max": 0.0,
                "f_avg": 0.0,
            }
        vs = [s["voltage_v"] for s in self.samples]
        is_ = [s["current_a"] for s in self.samples]
        fs = [s["freq_hz"] for s in self.samples]
        alarms = sum(1 for s in self.samples if s["alarm"])
        return {
            "dut_id": self.dut_id,
            "samples": count,
            "alarms": alarms,
            "verdict": "PASS" if alarms == 0 else "FAIL",
            "hi_limit_v": self.hi_limit_v,
            "lo_limit_v": self.lo_limit_v,
            "v_min": round(min(vs), 4),
            "v_avg": round(sum(vs) / count, 4),
            "v_max": round(max(vs), 4),
            "i_min": round(min(is_), 4),
            "i_avg": round(sum(is_) / count, 4),
            "i_max": round(max(is_), 4),
            "f_avg": round(sum(fs) / count, 4),
        }

    def to_csv(self) -> str:
        buf = io.StringIO()
        writer = csv.writer(buf)
        writer.writerow(["ts", "voltage_v", "current_a", "freq_hz", "alarm", "reg0", "reg1", "reg2", "reg3"])
        for s in self.samples:
            regs = (s["registers"] + ["", "", "", ""])[:4]
            writer.writerow([s["ts"], s["voltage_v"], s["current_a"], s["freq_hz"], int(s["alarm"]), *regs])
        return buf.getvalue()

    def export_csv(self, path: str | pathlib.Path) -> pathlib.Path:
        out = pathlib.Path(path)
        out.write_bytes(self.to_csv().encode("utf-8"))
        return out

    def export_json(self, path: str | pathlib.Path) -> pathlib.Path:
        out = pathlib.Path(path)
        out.write_text(
            json.dumps({"summary": self.summary(), "samples": self.samples}, indent=2),
            encoding="utf-8",
        )
        return out
