from control.motor import MotorController
import pytest


def test_motor_stub():
    m = MotorController()
    m.set_speed(0.5, -0.5)
    assert m.last_left == pytest.approx(0.5)
    assert m.last_right == pytest.approx(-0.5)
    m.stop()
    assert m.last_left == pytest.approx(0.0)
    assert m.last_right == pytest.approx(0.0)
