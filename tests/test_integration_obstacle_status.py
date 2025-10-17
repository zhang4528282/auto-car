import importlib


class StubUS:
    def __init__(self, d):
        self.d = d

    def get_distance(self):
        return self.d


def test_emergency_stop_and_turn():
    # Dynamic imports to avoid static unresolved imports
    motor_mod = importlib.import_module('control.motor')
    safe_mod = importlib.import_module('control.safe_motor')
    run_obs = importlib.import_module('run_obstacle')

    # Emergency stop
    us = StubUS(0.1)
    inner = motor_mod.MotorController()
    motors = safe_mod.SafeMotorController(inner, max_speed=1.0, max_rate_per_sec=0)
    run_obs.run_step(us, motors)
    assert abs(inner.last_left) < 1e-9 and abs(inner.last_right) < 1e-9

    # Avoid turn
    us.d = 0.2
    run_obs.run_step(us, motors)
    assert inner.last_left > 0 and inner.last_right < 0
