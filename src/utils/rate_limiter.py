import time
from typing import Callable, Tuple


class SlewRateLimiter:
    """Limit rate of change per second for a value in [-1, 1]."""

    def __init__(self, max_rate_per_sec: float, now_fn: Callable[[], float] | None = None):
        self.max_rate = abs(float(max_rate_per_sec))
        self._now = now_fn or time.monotonic
        self._last_time = self._now()
        self._value = 0.0

    def reset(self, value: float = 0.0):
        self._value = float(value)
        # Nudge last_time slightly into the past to avoid dt==0 on the first update
        now = self._now()
        self._last_time = now - 1e-9

    def update(self, target: float) -> Tuple[float, float]:
        """Move current value toward target limited by max_rate.

        Returns (new_value, dt) for observability.
        """
        now = self._now()
        dt = max(0.0, now - self._last_time)
        self._last_time = now
        if self.max_rate <= 0 or dt == 0:
            self._value = float(target)
            return self._value, dt
        max_delta = self.max_rate * dt
        delta = float(target) - self._value
        if delta > max_delta:
            delta = max_delta
        elif delta < -max_delta:
            delta = -max_delta
        self._value += delta
        return self._value, dt
