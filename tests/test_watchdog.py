import time
from utils.safety import LinkWatchdog


def test_watchdog_fires_once_then_suppresses_until_next_gap(monkeypatch):
    calls = []
    wd = LinkWatchdog(0.05, lambda: calls.append('x'))

    # No timeout immediately
    wd.maybe_fire()
    assert calls == []

    # Advance time beyond timeout
    time.sleep(0.06)
    wd.maybe_fire()
    assert calls == ['x']

    # Subsequent maybe_fire within timeout shouldn't add more
    wd.maybe_fire()
    assert calls == ['x']

    # Beat and ensure no immediate firing
    wd.beat()
    wd.maybe_fire()
    assert calls == ['x']