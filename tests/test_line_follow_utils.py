import numpy as np
from navigation.line_follow import compute_line_error, steering_from_error


def test_compute_line_error_centered():
    # Create a 100x100 mask with a vertical line at center x=50
    mask = np.zeros((100, 100), dtype=np.uint8)
    mask[:, 50] = 255
    err = compute_line_error(mask, roi_ratio=0.5)
    assert err is not None
    assert abs(err) < 1e-6


def test_compute_line_error_left_right():
    mask = np.zeros((60, 80), dtype=np.uint8)
    # left side line
    mask[:, 20] = 255
    err_l = compute_line_error(mask, roi_ratio=0.4)
    assert err_l is not None and err_l < 0
    # right side line
    mask2 = np.zeros((60, 80), dtype=np.uint8)
    mask2[:, 60] = 255
    err_r = compute_line_error(mask2, roi_ratio=0.4)
    assert err_r is not None and err_r > 0


def test_steering_from_error_stateful():
    st = {}
    l1, r1, st = steering_from_error(0.2, kp=0.6, ki=0.1, kd=0.02, state=st)
    l2, r2, st = steering_from_error(0.0, kp=0.6, ki=0.1, kd=0.02, state=st)
    # steering should move toward base symmetry after error returns to 0
    assert abs(l2 - r2) < abs(l1 - r1)
