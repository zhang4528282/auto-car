"""Pure utilities for line following.

These functions avoid optional deps so they can be unit-tested without OpenCV.
"""
from __future__ import annotations

from typing import Optional, Tuple
import numpy as np


def compute_line_error(binary_mask: np.ndarray, roi_ratio: float = 0.5) -> Optional[float]:
    """Compute normalized lateral error from a binary mask (255/1 for line, 0 for bg).

    - Focus on the bottom portion of the frame defined by roi_ratio (e.g., 0.5 = bottom half)
    - Compute the centroid x of the white pixels; return error in [-1, 1] where
      negative means line is left of center, positive means right.
    - Returns None if no pixels found in ROI.
    """
    if binary_mask is None or binary_mask.size == 0:
        return None
    h, w = binary_mask.shape[:2]
    y0 = int(max(0, min(h, h * (1.0 - float(roi_ratio)))))
    roi = binary_mask[y0:h, :]
    # Treat nonzero as line pixels
    _, xs = np.nonzero(roi)
    if xs.size == 0:
        return None
    cx = float(xs.mean())
    center = w / 2.0
    # normalize to [-1, 1] by half-width
    denom = center if center > 0 else 1.0
    err = (cx - center) / denom
    # clamp
    return max(-1.0, min(1.0, err))


def steering_from_error(
    error: float,
    kp: float = 0.6,
    ki: float = 0.0,
    kd: float = 0.02,
    base_speed: float = 0.4,
    dt: float = 0.1,
    state: Optional[dict] = None,
) -> Tuple[float, float, dict]:
    """Map error to differential speeds using a tiny embedded PID state.

    Returns (left, right, state). The provided `state` dict stores integral/prev_error
    to keep the function pure from external time.
    """
    st = state or {}
    integ = float(st.get("i", 0.0)) + error * dt
    prev = st.get("p", None)
    deriv = 0.0 if prev is None else (error - float(prev)) / dt
    steer = kp * error + ki * integ + kd * deriv
    left = base_speed - steer
    right = base_speed + steer
    left = max(-1.0, min(1.0, left))
    right = max(-1.0, min(1.0, right))
    new_state = {"i": integ, "p": error}
    return left, right, new_state
