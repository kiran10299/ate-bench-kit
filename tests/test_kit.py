import unittest
from ate_bench_kit.pid import PIDController
from ate_bench_kit import bench_bridge


class TestAteBenchKit(unittest.TestCase):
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


if __name__ == "__main__":
    unittest.main()
