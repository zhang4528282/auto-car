"""Motor and chassis control abstractions.

This package exposes a pure-Python `MotorController` stub that always works,
and attempts to import the GPIO-based implementation when available. Tests and
non-RPi environments should be able to import this package without installing
`gpiozero`.
"""

from .motor import MotorController

try:  # optional on non-RPi environments
    from .gpio_motor import GPIOMotorController
except Exception:  # pragma: no cover - absence of gpio libraries is expected in CI
    GPIOMotorController = None  # type: ignore

__all__ = ["MotorController", "GPIOMotorController"]

__all__ = ["MotorController", "GPIOMotorController"]
