"""Obstacle avoidance policy utilities.

Pure functions that decide motor commands based on sensor inputs, so they can
be unit-tested without hardware.
"""
from typing import Tuple


def compute_command(
    distance_m: float,
    avoid_threshold_m: float = 0.35,
    emergency_stop_m: float = 0.15,
) -> Tuple[float, float]:
    """Given current distance, return (left, right) motor speeds in [-1, 1].

    - If distance < threshold: turn right in place to avoid.
    - Else: go forward at cruise speed.
    """
    d = float(distance_m)
    avoid_th = float(avoid_threshold_m)
    emer_th = float(emergency_stop_m)
    if d < emer_th:
        return 0.0, 0.0
    if d < avoid_th:
        return 0.4, -0.4
    return 0.5, 0.5
