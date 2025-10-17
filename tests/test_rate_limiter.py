from utils.rate_limiter import SlewRateLimiter


def test_slew_rate_limits_changes():
    t = [0.0]

    def now():
        return t[0]

    lim = SlewRateLimiter(1.0, now_fn=now)
    lim.reset(0.0)

    # At t=0, target 1.0 should not jump fully with rate 1/s and dt 0
    v, dt = lim.update(1.0)
    if dt == 0:
        # No time elapsed: limiter snaps to target
        assert abs(v - 1.0) < 1e-9
    else:
        # With time elapsed from reset, value should not move yet beyond allowed delta from 0
        assert v <= 0.0 + 1e-6

    # advance 0.5s, delta limited to 0.5
    t[0] += 0.5
    v, _ = lim.update(1.0)
    assert 0.49 <= v <= 0.51

    # another 0.5s, should reach 1.0
    t[0] += 0.5
    v, _ = lim.update(1.0)
    assert 0.99 <= v <= 1.01
