"""Safety utilities: watchdog for link-loss auto stop."""
import time
from typing import Callable


class LinkWatchdog:
    def __init__(
        self,
        timeout_sec: float,
        on_timeout: Callable[[], None],
        epsilon_sec: float = 0.005,
    ):
        self.timeout = float(timeout_sec)
        # timing tolerance to accommodate scheduler jitter across platforms
        self._eps = max(0.0, float(epsilon_sec))
        self._on_timeout = on_timeout
        self._last = time.monotonic()

    def beat(self):
        self._last = time.monotonic()

    def should_timeout(self) -> bool:
        return (time.monotonic() - self._last) >= (self.timeout - self._eps)

    def maybe_fire(self):
        if self.should_timeout():
            try:
                self._on_timeout()
            finally:
                self.beat()  # avoid repeated firing
