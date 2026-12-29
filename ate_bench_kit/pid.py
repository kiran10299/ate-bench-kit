"""Discrete PID controller with anti-windup clamping & derivative low-pass filter."""

from __future__ import annotations


class PIDController:
    """Deterministic fixed-timestep PID suitable for ATE servo & thermal loops."""

    def __init__(
        self,
        kp: float = 8.0,
        ki: float = 2.4,
        kd: float = 2.6,
        dt: float = 0.01,
        out_min: float = -100.0,
        out_max: float = 100.0,
        d_tau: float = 0.03,
        anti_windup: bool = True,
    ) -> None:
        self.kp = kp
        self.ki = ki
        self.kd = kd
        self.dt = dt
        self.out_min = out_min
        self.out_max = out_max
        self.d_tau = d_tau
        self.anti_windup = anti_windup
        self.reset()

    def reset(self) -> None:
        self.integral = 0.0
        self.prev_err = 0.0
        self.d_filt = 0.0

    def step(self, setpoint: float, measured: float) -> float:
        err = setpoint - measured
        d_raw = (err - self.prev_err) / self.dt
        if self.d_tau > 0:
            alpha = min(1.0, self.dt / self.d_tau)
            self.d_filt += alpha * (d_raw - self.d_filt)
        else:
            self.d_filt = d_raw
        integ_try = self.integral + err * self.dt
        u_raw = self.kp * err + self.ki * integ_try + self.kd * self.d_filt
        u = max(self.out_min, min(self.out_max, u_raw))
        if not self.anti_windup or u == u_raw:
            self.integral = integ_try
        self.prev_err = err
        return u
