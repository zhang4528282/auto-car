import importlib


class _StubWatchdog:
    def beat(self):
        # stub: no-op for tests
        pass


class Dummy:
    """Dummy motor to observe outputs"""
    def __init__(self):
        self.last_left = 0.0
        self.last_right = 0.0

    def set_speed(self, l, r):
        self.last_left, self.last_right = float(l), float(r)

    def stop(self):
        self.last_left = self.last_right = 0.0


def test_status_updates_on_heartbeat_and_move():
    ws = importlib.import_module('comms.web_server')
    m = Dummy()
    wd = _StubWatchdog()

    # Heartbeat updates last_hb and last_cmd
    resp = ws._process_message(m, wd, {"type": "heartbeat"})
    assert resp == {"ok": True}
    assert ws._STATUS["last_cmd"] == "heartbeat"
    assert isinstance(ws._STATUS["last_hb"], float) and ws._STATUS["last_hb"] > 0

    # Move command updates motor and status snapshot
    ws._process_message(m, wd, {"action": "move", "dir": "forward", "speed": 0.6})
    assert abs(m.last_left - 0.6) < 1e-6 and abs(m.last_right - 0.6) < 1e-6
    assert abs(ws._STATUS["left"] - 0.6) < 1e-6 and abs(ws._STATUS["right"] - 0.6) < 1e-6
    assert ws._STATUS["last_cmd"].startswith("ctrl:")
