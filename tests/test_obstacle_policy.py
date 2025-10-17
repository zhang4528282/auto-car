from navigation.obstacle import compute_command


def test_compute_command_turns_when_close():
    l, r = compute_command(0.2, avoid_threshold_m=0.35, emergency_stop_m=0.15)
    assert l > 0 and r < 0


def test_compute_command_forward_when_clear():
    l, r = compute_command(1.0, avoid_threshold_m=0.35, emergency_stop_m=0.15)
    assert 0.49 <= l <= 0.51
    assert 0.49 <= r <= 0.51


def test_compute_command_emergency_stop():
    l, r = compute_command(0.1, avoid_threshold_m=0.35, emergency_stop_m=0.15)
    assert abs(l) < 1e-9 and abs(r) < 1e-9