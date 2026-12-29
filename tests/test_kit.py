import csv
import json
import pathlib
import tempfile
import unittest
from ate_bench_kit import BenchSessionLogger, PIDController, __version__, bench_bridge


class TestAteBenchKit(unittest.TestCase):
    def test_version(self):
        self.assertEqual(__version__, "1.1.0")

    def test_pid_converges_on_servo(self):
        pid = PIDController(kp=8.0, ki=2.4, kd=2.6, dt=0.01, out_min=-100, out_max=100)
        y, dy = 0.0, 0.0
        for _ in range(600):
            u = pid.step(45.0, y)
            acc = (u * 0.14 - 0.22 * dy) / 0.09
            dy += 0.01 * acc
            y += 0.01 * dy
        self.assertLess(abs(45.0 - y), 1.0)

    def test_pid_anti_windup_clamps(self):
        pid = PIDController(kp=10.0, ki=10.0, kd=0.0, dt=0.01, out_min=-50, out_max=50, anti_windup=True)
        for _ in range(100):
            u = pid.step(100.0, 0.0)
            self.assertLessEqual(u, 50.0)
        self.assertEqual(pid.integral, 0.0)

    def test_bridge_sim_scpi_roundtrip(self):
        bench_bridge.STATE["sim"] = True
        self.assertIn("KEYSIGHT", bench_bridge.sim_scpi_reply("*IDN?"))
        self.assertEqual(bench_bridge.sim_scpi_reply("OUTP ON"), "OK")
        v = float(bench_bridge.sim_scpi_reply("MEAS:VOLT:DC?"))
        self.assertGreater(v, 23.0)
        self.assertEqual(bench_bridge.sim_scpi_reply("OUTP OFF"), "OK")

    def test_logger_pass_verdict_and_stats(self):
        log = BenchSessionLogger(hi_limit_v=24.5, lo_limit_v=23.5, dut_id="PSU-42")
        log.record(24.0, 1.2, 50.0, [240, 120])
        log.record(24.2, 1.4, 50.2, [242, 140])
        s = log.summary()
        self.assertEqual(s["verdict"], "PASS")
        self.assertEqual(s["samples"], 2)
        self.assertEqual(s["alarms"], 0)
        self.assertAlmostEqual(s["v_avg"], 24.1, places=4)
        self.assertAlmostEqual(s["i_max"], 1.4, places=4)

    def test_logger_alarm_fail_and_exports(self):
        log = BenchSessionLogger(hi_limit_v=24.5, lo_limit_v=0.0, dut_id="PSU-99")
        log.record(24.0, 1.0, 50.0, [10, 20, 30, 40])
        entry = log.record(25.3, 1.8, 50.1, [50, 60])
        self.assertTrue(entry["alarm"])
        s = log.summary()
        self.assertEqual(s["verdict"], "FAIL")
        self.assertEqual(s["alarms"], 1)
        with tempfile.TemporaryDirectory() as td:
            csv_p = log.export_csv(pathlib.Path(td) / "run.csv")
            json_p = log.export_json(pathlib.Path(td) / "run.json")
            rows = list(csv.DictReader(csv_p.read_text(encoding="utf-8").splitlines()))
            self.assertEqual(len(rows), 2)
            self.assertEqual(rows[1]["alarm"], "1")
            data = json.loads(json_p.read_text(encoding="utf-8"))
            self.assertEqual(data["summary"]["verdict"], "FAIL")
            self.assertEqual(len(data["samples"]), 2)


if __name__ == "__main__":
    unittest.main()
