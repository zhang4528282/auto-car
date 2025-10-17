from control.safe_motor import SafeMotorController
from control.motor import MotorController


class DummyMotor(MotorController):
    def __init__(self):
        super().__init__()
        self.history = []

    def set_speed(self, left: float, right: float):
        super().set_speed(left, right)
        self.history.append((left, right))


def test_safe_motor_clamp_and_rate_limit():
    inner = DummyMotor()
    safe = SafeMotorController(inner, max_speed=0.5, max_rate_per_sec=10.0)

    # First command above max should be clamped to 0.5 (dt=0 path)
    safe.set_speed(1.0, 1.0)
    l, r = inner.history[-1]
    assert 0.49 <= l <= 0.51 and 0.49 <= r <= 0.51

    # Stop should reset
    safe.stop()
    l2, r2 = inner.history[-1]
    assert abs(l2) < 1e-9 and abs(r2) < 1e-9