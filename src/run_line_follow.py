"""Simple visual line follower using camera and PID-style steering.

This runtime script wires together:
- Camera capture (OpenCV),
- Binary pre-processing + error estimation (pure utils),
- PID-like steering mapping (pure utils),
- SafeMotorController (clamp + slew-rate) over GPIO or stub controller.
"""
import time
from typing import Dict
import argparse

from perception.camera import Camera
from control.motor import MotorController
from control.safe_motor import SafeMotorController
from navigation.line_follow import compute_line_error, steering_from_error

try:
    import cv2  # type: ignore
except Exception:  # pragma: no cover - optional at runtime only
    cv2 = None  # type: ignore


def _create_motors() -> SafeMotorController:
    try:
        from control.gpio_motor import GPIOMotorController
        inner = GPIOMotorController()
        print("Using GPIOMotorController for line follow")
    except Exception:
        inner = MotorController()
        print("Using MotorController (stub) for line follow")
    return SafeMotorController(inner, max_speed=0.8, max_rate_per_sec=3.0)


def main(
    camera_src: int = 0,
    roi_ratio: float = 0.5,
    kp: float = 0.6,
    ki: float = 0.0,
    kd: float = 0.02,
    base_speed: float = 0.4,
    dt: float = 0.1,
):
    if cv2 is None:
        raise RuntimeError("OpenCV not installed; line follow requires opencv-python-headless")

    cam = Camera(src=camera_src)
    motors = _create_motors()
    state: Dict[str, float] = {}

    cam.start()
    try:
        while True:
            ret, frame = cam.read()
            if not ret:
                time.sleep(0.05)
                continue

            gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
            blur = cv2.GaussianBlur(gray, (5, 5), 0)
            _, th = cv2.threshold(
                blur, 0, 255, cv2.THRESH_BINARY_INV + cv2.THRESH_OTSU
            )

            err = compute_line_error(th, roi_ratio=roi_ratio)
            if err is not None:
                left, right, state = steering_from_error(
                    error=err,
                    kp=kp,
                    ki=ki,
                    kd=kd,
                    base_speed=base_speed,
                    dt=dt,
                    state=state,
                )
                motors.set_speed(left, right)
            else:
                motors.stop()

            time.sleep(0.05)
    except KeyboardInterrupt:
        motors.stop()
    finally:
        cam.stop()


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description='Camera-based line following')
    parser.add_argument('--camera', type=int, default=0, help='Camera index (default 0)')
    parser.add_argument('--roi', type=float, default=0.5, help='Bottom ROI ratio (0..1)')
    parser.add_argument('--kp', type=float, default=0.6)
    parser.add_argument('--ki', type=float, default=0.0)
    parser.add_argument('--kd', type=float, default=0.02)
    parser.add_argument('--base', type=float, default=0.4, help='Base speed (0..1)')
    parser.add_argument('--dt', type=float, default=0.1, help='Control period (s)')
    args = parser.parse_args()
    main(
        camera_src=args.camera,
        roi_ratio=args.roi,
        kp=args.kp,
        ki=args.ki,
        kd=args.kd,
        base_speed=args.base,
        dt=args.dt,
    )
