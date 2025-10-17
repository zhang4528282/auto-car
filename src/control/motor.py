"""Simple motor controller stub for platform abstraction"""


class MotorController:
    def __init__(self, left_pin: int = None, right_pin: int = None):
        # pins or drivers would be configured here
        self.left_pin = left_pin
        self.right_pin = right_pin
        self.last_left = 0.0
        self.last_right = 0.0

    def set_speed(self, left: float, right: float) -> None:
        """Set motor speeds (-1.0 .. 1.0) for left and right."""
        # In real device, convert to PWM and set GPIO
        self.last_left = left
        self.last_right = right
        print(f"Set speeds: left={left:.2f}, right={right:.2f}")

    def stop(self) -> None:
        self.set_speed(0.0, 0.0)
