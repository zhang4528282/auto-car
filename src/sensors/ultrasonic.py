"""Ultrasonic distance sensor with optional gpiozero DistanceSensor."""
try:
    from gpiozero import DistanceSensor
except Exception:
    DistanceSensor = None


class Ultrasonic:
    def __init__(self, trigger_pin: int = None, echo_pin: int = None):
        self.trigger_pin = trigger_pin
        self.echo_pin = echo_pin
        if DistanceSensor and trigger_pin and echo_pin:
            try:
                self._sensor = DistanceSensor(echo=echo_pin, trigger=trigger_pin)
            except Exception:
                self._sensor = None
        else:
            self._sensor = None

    def get_distance(self) -> float:
        """Return distance in meters. If hardware not available, return large value."""
        if self._sensor:
            try:
                return float(self._sensor.distance)
            except Exception:
                return 1.0
        # stub
        return 1.0
