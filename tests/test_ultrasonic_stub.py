from sensors.ultrasonic import Ultrasonic


def test_ultrasonic_stub():
    us = Ultrasonic()
    d = us.get_distance()
    assert isinstance(d, float)
    assert d >= 0.0
