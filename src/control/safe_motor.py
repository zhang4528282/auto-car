from __future__ import annotations

from .motor import MotorController
from utils.rate_limiter import SlewRateLimiter


class SafeMotorController(MotorController):
    """A MotorController wrapper adding max speed clamp and slew rate limiting.

    max_speed: clamp |speed| <= max_speed (0..1)
    max_rate_per_sec: max change per second for each wheel in [-1,1]/s
    """

    def __init__(
        self,
        inner: MotorController,
        max_speed: float = 1.0,
        max_rate_per_sec: float = 2.0,
    ):
        super().__init__()
        self.inner = inner
        self.max_speed = float(max_speed)
        self.left_filter = SlewRateLimiter(max_rate_per_sec)
        self.right_filter = SlewRateLimiter(max_rate_per_sec)
        self.last_left = 0.0
        self.last_right = 0.0

    def set_speed(self, left: float, right: float):
        m = max(0.0, min(1.0, self.max_speed))
        left_t = max(-m, min(m, float(left)))
        right_t = max(-m, min(m, float(right)))
        left_v, _ = self.left_filter.update(left_t)
        right_v, _ = self.right_filter.update(right_t)
        self.last_left, self.last_right = left_v, right_v
        self.inner.set_speed(left_v, right_v)

    def stop(self):
        self.left_filter.reset(0.0)
        self.right_filter.reset(0.0)
        self.last_left = 0.0
        self.last_right = 0.0
        self.inner.stop()
