"""Calibration helper for motor speed mapping."""
import time
from control.gpio_motor import GPIOMotorController


def calibrate():
    motors = GPIOMotorController()
    try:
        for level in [0.2, 0.4, 0.6, 0.8, 1.0]:
            print(f"Setting speed {level}")
            motors.set_speed(level, level)
            time.sleep(2)
        print("Calibration sequence complete. Stopping motors.")
    finally:
        motors.stop()


if __name__ == '__main__':
    calibrate()
