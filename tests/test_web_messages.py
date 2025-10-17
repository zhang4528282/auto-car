from comms.web_server import _handle_command
from control.motor import MotorController
import pytest


def test_move_forward():
    m = MotorController()
    _handle_command(m, {'action': 'move', 'dir': 'forward', 'speed': 0.6})
    assert m.last_left == pytest.approx(0.6)
    assert m.last_right == pytest.approx(0.6)


def test_stop():
    m = MotorController()
    _handle_command(m, {'action': 'stop'})
    assert m.last_left == pytest.approx(0.0) and m.last_right == pytest.approx(0.0)
