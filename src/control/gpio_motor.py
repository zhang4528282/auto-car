"""GPIO-based motor controller using gpiozero (for Raspberry Pi).

This implementation supports a typical TB6612-style H-bridge wiring where
each motor has PWM pin and two direction pins (AIN1/AIN2, BIN1/BIN2).

Example wiring (left motor): PWMA -> left_pwm_pin, AIN1 -> left_dir1_pin,
AIN2 -> left_dir2_pin. Set direction pins HIGH/LOW to choose rotation.
"""
from gpiozero import PWMOutputDevice, DigitalOutputDevice


class GPIOMotorController:
    def __init__(
        self,
        left_pwm_pin: int = 18,
        left_dir1_pin: int = 23,
        left_dir2_pin: int = 24,
        right_pwm_pin: int = 19,
        right_dir1_pin: int = 27,
        right_dir2_pin: int = 22,
    ):
        # PWM pins
        self.left_pwm = PWMOutputDevice(left_pwm_pin)
        self.right_pwm = PWMOutputDevice(right_pwm_pin)
        # direction control pins
        self.left_dir1 = DigitalOutputDevice(left_dir1_pin)
        self.left_dir2 = DigitalOutputDevice(left_dir2_pin)
        self.right_dir1 = DigitalOutputDevice(right_dir1_pin)
        self.right_dir2 = DigitalOutputDevice(right_dir2_pin)

    def _set_motor(
        self,
        pwm: PWMOutputDevice,
        dir1: DigitalOutputDevice,
        dir2: DigitalOutputDevice,
        value: float,
    ):
        # value expected -1.0 .. 1.0
        v = max(-1.0, min(1.0, value))
        if v > 0:
            dir1.on()
            dir2.off()
            pwm.value = v
        elif v < 0:
            dir1.off()
            dir2.on()
            pwm.value = -v
        else:
            dir1.off()
            dir2.off()
            pwm.value = 0

    def set_speed(self, left: float, right: float) -> None:
        self._set_motor(self.left_pwm, self.left_dir1, self.left_dir2, left)
        self._set_motor(self.right_pwm, self.right_dir1, self.right_dir2, right)

    def stop(self) -> None:
        self.left_pwm.value = 0
        self.right_pwm.value = 0
        self.left_dir1.off()
        self.left_dir2.off()
        self.right_dir1.off()
        self.right_dir2.off()
