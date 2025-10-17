"""Simple autonomy loop: read ultrasonic and stop if obstacle close"""
from sensors.ultrasonic import Ultrasonic
from control.motor import MotorController
import time


def main():
    us = Ultrasonic()
    motors = MotorController()
    try:
        while True:
            d = us.get_distance()
            print(f"Distance: {d} m")
            if d < 0.3:
                motors.stop()
                print("Obstacle detected: stop")
            else:
                motors.set_speed(0.3, 0.3)
            time.sleep(0.2)
    except KeyboardInterrupt:
        motors.stop()


if __name__ == "__main__":
    main()
