"""Simple PID controller used for steering/speed control"""
from typing import Optional


class PIDController:
    def __init__(self, kp: float, ki: float = 0.0, kd: float = 0.0):
        self.kp = kp
        self.ki = ki
        self.kd = kd
        self._prev_error: Optional[float] = None
        self._integral = 0.0

    def reset(self):
        self._prev_error = None
        self._integral = 0.0

    def update(self, error: float, dt: float = 0.02) -> float:
        """Compute PID output given error and time step."""
        self._integral += error * dt
        derivative = 0.0
        if self._prev_error is not None:
            derivative = (error - self._prev_error) / dt
        self._prev_error = error
        return self.kp * error + self.ki * self._integral + self.kd * derivative
