"""Simple autonomy: move forward and stop/turn when ultrasonic detects obstacle."""
import time
from sensors.ultrasonic import Ultrasonic
from navigation.obstacle import compute_command
from control.safe_motor import SafeMotorController
from control.motor import MotorController


def _create_motor():
    try:
        from control.gpio_motor import GPIOMotorController
        return SafeMotorController(GPIOMotorController(), max_speed=0.8, max_rate_per_sec=3.0)
    except Exception:
        return SafeMotorController(MotorController(), max_speed=0.8, max_rate_per_sec=3.0)


def main():
    us = Ultrasonic()
    motors = _create_motor()
    try:
        while True:
            run_step(us, motors)
            time.sleep(0.1)
    except KeyboardInterrupt:
        motors.stop()


def run_step(us: Ultrasonic, motors: MotorController):
    """Single control step: read distance, compute command, apply to motors."""
    d = us.get_distance()
    left, right = compute_command(d)
    print(f"Distance: {d:.2f} m -> cmd: ({left:.2f}, {right:.2f})")
    motors.set_speed(left, right)


if __name__ == '__main__':
    main()
